# teste pt src/analyze.py pe DataFrame-uri mici, construite de mana
# valorile asteptate sunt calculate de mana in comentarii
#
# rulare: python -m pytest teste/test_analyze.py

import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from src import analyze as an

PASI_PE_EPOCA = 3


def rulare(method="aimd", lr0=0.01, seed=0, val_acc=(0.5, 0.7, 0.9), loss=1.0, dataset="digits",
           model="mlp", test_acc=None, loss_epoci=None, val_loss_epoci=None):
    """O rulare in formatul din PLAN.md: PASI_PE_EPOCA pasi pe epoca, val_* doar pe ultimul pas."""
    randuri, pas = [], 0
    for ep, acc in enumerate(val_acc):
        for i in range(PASI_PE_EPOCA):
            ultimul = i == PASI_PE_EPOCA - 1
            l = loss_epoci[ep][i] if loss_epoci is not None else loss
            r = dict(method=method, dataset=dataset, model=model, seed=seed, lr0=lr0, step=pas, epoch=ep,
                     lr=lr0, train_loss=l,
                     val_loss=(val_loss_epoci[ep] if val_loss_epoci is not None else 1.0) if ultimul else np.nan,
                     val_acc=acc if ultimul else np.nan, congestion=0)
            if test_acc is not None:
                r["test_acc"] = test_acc if (ultimul and ep == len(val_acc) - 1) else np.nan
            randuri.append(r)
            pas += 1
    return pd.DataFrame(randuri)


def df_din(*rulari):
    return pd.concat(rulari, ignore_index=True)


# ---------------------------------------------------------------- incarcare

def test_incarca_tot_ia_metoda_din_coloane_si_pastreaza_coloane_extra(tmp_path):
    d = rulare(method="aimd", test_acc=0.88)
    d["timp_epoca"] = 1.5
    (tmp_path / "sub").mkdir()
    d.to_csv(tmp_path / "sub" / "nume_gresit_cubic_lr9_s7.csv", index=False)   # numele fisierului minte
    pd.DataFrame({"a": [1]}).to_csv(tmp_path / "alt_tabel.csv", index=False)  # fara coloane -> sarit
    df = an.incarca_tot(tmp_path)
    assert set(df.method) == {"aimd"} and set(df.seed) == {0} and set(df.lr0) == {0.01}
    assert "test_acc" in df and "timp_epoca" in df
    assert len(df) == 9


def test_incarca_tot_refuza_dubluri(tmp_path):
    rulare().to_csv(tmp_path / "a.csv", index=False)
    rulare().to_csv(tmp_path / "b.csv", index=False)
    with pytest.raises(ValueError, match="mai multe fisiere"):
        an.incarca_tot(tmp_path)


# ---------------------------------------------------------------- acuratete finala + tabel

def test_tabel_final_medie_std():
    # 2 seed-uri cu acuratete finala 0.8 si 0.9 -> medie 0.85, std (ddof=1) = sqrt(0.005) = 0.0707107
    df = df_din(rulare(seed=0, val_acc=(0.5, 0.8)), rulare(seed=1, val_acc=(0.5, 0.9)))
    t = an.tabel_final(an.rulari(df))
    assert t.loc[0, "acc_medie"] == pytest.approx(0.85)
    assert t.loc[0, "acc_std"] == pytest.approx(math.sqrt(0.005))
    assert t.loc[0, "n_div"] == 0


def test_metrica_finala_foloseste_test_acc_daca_exista():
    df = rulare(val_acc=(0.5, 0.9), test_acc=0.77)
    assert an.metrica_finala(df)[0] == "test_acc"
    assert an.rulari(df).loc[0, "acc_finala"] == pytest.approx(0.77)
    assert an.metrica_finala(rulare())[0] == "val_acc"


# ---------------------------------------------------------------- divergenta
# definitia (Alin, 5 dec 2026): loss nefinit oriunde SAU val_acc finala <= sansa + marja; fara criteriu pe loss

def test_lr0_mic_cu_loss_mare_dar_finit_nu_e_divergent():
    # constant, lr0=1e-4: train_loss 2.29 la fiecare pas (>= 0.95*ln(10) = 2.187, vechiul criteriu l-ar fi prins),
    # val_acc finala 0.45 > 0.1 + 0.1 = 0.2 -> NU e divergent; loss-ul ramane doar informativ
    r = an.rulari(rulare(method="constant", lr0=1e-4, val_acc=(0.2, 0.35, 0.45), loss=2.29))
    assert not r.loc[0, "divergenta"] and r.loc[0, "criterii"] == "-"
    assert r.loc[0, "acc"] == pytest.approx(0.45)
    assert r.loc[0, "loss_ultima_epoca"] == pytest.approx(2.29)
    t = an.tabel_final(r)
    assert t.loc[0, "train_loss_final_medie"] == pytest.approx(2.29) and t.loc[0, "n_div"] == 0


def test_rulare_cu_nan_in_loss_e_divergenta_chiar_daca_acc_e_mare():
    r = an.rulari(rulare(val_acc=(0.5, 0.9), loss_epoci=[[1, np.nan, 1], [1, 1, 1]]))
    assert r.loc[0, "divergenta"] and r.loc[0, "criterii"] == "nefinit"
    assert r.loc[0, "acc"] == pytest.approx(0.1)            # inlocuita cu sansa
    assert r.loc[0, "acc_finala"] == pytest.approx(0.9)     # valoarea bruta ramane


def test_inf_in_val_loss_e_divergent():
    r = an.rulari(rulare(val_acc=(0.5, 0.9), val_loss_epoci=[np.inf, 1.0]))
    assert r.loc[0, "criterii"] == "nefinit"


def test_acc_la_sansa_plus_005_e_divergenta():
    # digits: sansa 0.1, marja 0.10 -> prag 0.2; 0.15 <= 0.2 -> [acc]; loss mic, finit
    r = an.rulari(rulare(val_acc=(0.5, 0.15), loss=0.3))
    assert r.loc[0, "divergenta"] and r.loc[0, "criterii"] == "acc"
    assert r.loc[0, "acc"] == pytest.approx(0.1)


def test_pragul_de_acc_e_inclusiv_si_marja_e_parametru():
    assert an.rulari(rulare(val_acc=(0.5, 0.2)))["divergenta"].iloc[0]       # 0.2 <= 0.2
    assert not an.rulari(rulare(val_acc=(0.5, 0.21)))["divergenta"].iloc[0]  # 0.21 > 0.2
    # 72/360 scris din float32 = 0.20000000298023224 -> tot la prag (toleranta 1e-6) -> divergent
    assert an.rulari(rulare(val_acc=(0.5, 0.20000000298023224)))["divergenta"].iloc[0]
    # 0.200002 = 0.2 + 2e-6 > 0.2 + 1e-6 -> nu e divergent
    assert not an.rulari(rulare(val_acc=(0.5, 0.200002)))["divergenta"].iloc[0]
    # marja 0.05 -> prag 0.15; 0.16 > 0.15 -> nu e divergenta
    assert not an.rulari(rulare(val_acc=(0.5, 0.16)), marja=0.05)["divergenta"].iloc[0]


def test_nr_clase_din_dataset_si_suprascris():
    # tweet: 3 clase -> sansa 1/3, prag 0.4333; 0.40 -> divergent
    assert an.rulari(rulare(dataset="tweet", val_acc=(0.5, 0.40)))["divergenta"].iloc[0]
    with pytest.raises(ValueError, match="--nr-clase cifar100=K"):
        an.rulari(rulare(dataset="cifar100", val_acc=(0.5, 0.15)))
    # suprascris: 100 de clase -> sansa 0.01, prag 0.11; 0.15 > 0.11 -> nu e divergent
    r = an.rulari(rulare(dataset="cifar100", val_acc=(0.5, 0.15)), extra_clase={"cifar100": 100})
    assert not r.loc[0, "divergenta"] and r.loc[0, "sansa"] == pytest.approx(0.01)


def scrie_csv(d, cale, explicit=None):
    """Scrie rularea ca CSV: NaN -> celula GOALA (ca pandas.to_csv); explicit = {(index_rand, coloana): text}
    pune text scris explicit (ex. 'nan', 'inf'), cum scrie csv.DictWriter un float('nan')."""
    d = d.astype(object)
    for (i, c), v in (explicit or {}).items():
        d.loc[i, c] = v
    d.to_csv(cale, index=False)
    return cale


def test_val_acc_scrisa_explicit_nan_e_divergenta_cu_criteriu_separat(tmp_path):
    d = rulare(val_acc=(0.5, 0.9))
    scrie_csv(d, tmp_path / "a.csv", {(d.index[-1], "val_acc"): "nan"})
    r = an.rulari(an.incarca_tot(tmp_path))
    assert r.loc[0, "divergenta"] and r.loc[0, "criterii"] == "acc_lipsa" and not r.loc[0, "incompleta"]


def test_val_acc_goala_la_final_inseamna_epoca_incompleta_nu_divergenta():
    # ultima epoca fara validare (val_acc si val_loss lipsa, train_loss finit) -> evaluata la epoca 0
    # (0.5 > 0.2), incompleta, nu divergenta
    r = an.rulari(rulare(val_acc=(0.5, np.nan), val_loss_epoci=[1.0, np.nan]))
    assert not r.loc[0, "divergenta"] and r.loc[0, "incompleta"]
    assert r.loc[0, "nr_epoci"] == 1 and r.loc[0, "acc"] == pytest.approx(0.5)


def test_rulare_taiata_la_mijlocul_epocii_e_incompleta_evaluata_la_ultima_epoca_completa(tmp_path):
    # S1: s0 are epocile 0, 1 complete (val_acc 0.9 la epoca 1) si epoca 2 taiata inainte de validare
    # (ultimul rand lipseste, deci epoca 2 are 2 randuri fara val_*); s1 e completa (3 epoci)
    # asteptat s0: nr_epoci 2, n_epoci_fara_val 1, incompleta, val_acc_finala 0.9, NU divergenta, acc 0.9
    taiata = rulare(seed=0, val_acc=(0.5, 0.9, 0.95)).iloc[:-1]
    scrie_csv(taiata, tmp_path / "s0.csv")
    scrie_csv(rulare(seed=1, val_acc=(0.5, 0.9, 0.95)), tmp_path / "s1.csv")
    for r in (an.rulari(an.incarca_tot(tmp_path)),
              an.rulari(df_din(taiata, rulare(seed=1, val_acc=(0.5, 0.9, 0.95))))):   # si in memorie
        r = r.set_index("seed")
        assert r.loc[0, "nr_epoci"] == 2 and r.loc[0, "n_epoci_fara_val"] == 1
        assert r.loc[0, "incompleta"] and not r.loc[0, "divergenta"] and r.loc[0, "criterii"] == "-"
        assert r.loc[0, "val_acc_finala"] == pytest.approx(0.9) and r.loc[0, "acc"] == pytest.approx(0.9)
        assert r.loc[0, "ultima_epoca_completa"] == 1
        assert not r.loc[1, "incompleta"]
        t = an.tabel_final(r.reset_index())
        assert t.loc[0, "n_rulari"] == 2 and t.loc[0, "n_incomplete"] == 1 and t.loc[0, "n_div"] == 0
        assert t.loc[0, "acc_medie"] == pytest.approx((0.9 + 0.95) / 2)


def test_rand_de_evaluare_fara_train_loss_e_eroare_de_format(tmp_path):
    # conventia lui Alin: train_loss nu e niciodata gol -> un rand separat de evaluare fara train_loss
    # nu mai e ghicit, e eroare de format (cu fisier, rand, coloana)
    d = rulare(val_acc=(0.5, 0.9))
    ev = d.iloc[[-1]].copy()
    ev["train_loss"] = np.nan
    ev["step"] = d.step.max() + 1
    d.loc[d.index[-1], ["val_loss", "val_acc"]] = np.nan
    scrie_csv(pd.concat([d, ev], ignore_index=True), tmp_path / "a.csv")
    with pytest.raises(an.EroareValidare, match=r"a\.csv: rand 8 \(step=6\), coloana train_loss: celula goala"):
        an.incarca_tot(tmp_path)


def test_nan_si_inf_scrise_explicit_sunt_nefinite(tmp_path):
    d = rulare(val_acc=(0.5, 0.9))
    scrie_csv(d, tmp_path / "a.csv", {(1, "train_loss"): "nan"})
    r = an.rulari(an.incarca_tot(tmp_path))
    assert r.loc[0, "divergenta"] and r.loc[0, "criterii"] == "nefinit" and r.loc[0, "acc"] == pytest.approx(0.1)
    (tmp_path / "a.csv").unlink()
    scrie_csv(d, tmp_path / "b.csv", {(2, "val_loss"): "inf"})            # rand 2 = finalul epocii 0
    assert an.rulari(an.incarca_tot(tmp_path)).loc[0, "criterii"] == "nefinit"


def test_divergenta_se_decide_pe_val_acc_nu_pe_test_acc():
    # val_acc finala 0.9 (nu e divergent), test_acc 0.15: se raporteaza 0.15, dar rularea nu e divergenta
    r = an.rulari(rulare(val_acc=(0.5, 0.9), test_acc=0.15))
    assert not r.loc[0, "divergenta"] and r.loc[0, "acc"] == pytest.approx(0.15)


def test_divergente_numara_pe_metoda_si_criteriu(tmp_path):
    # mimd s0: acc 0.1 -> [acc]; mimd s1: val_acc scrisa explicit 'nan' -> [acc_lipsa] (nu la n_acc)
    # mimd s2: inf in loss si acc 0.1 -> [nefinit+acc]; mimd s3: taiata (ultima validare lipseste),
    # evaluata la epoca 0 (0.5) -> incompleta, nu divergenta; aimd: buna
    s1 = rulare(method="mimd", seed=1, val_acc=(0.5, 0.9))
    s3 = rulare(method="mimd", seed=3, val_acc=(0.5, 0.9))
    s3.loc[s3.index[-1], ["val_loss", "val_acc"]] = np.nan
    scrie_csv(rulare(method="mimd", seed=0, val_acc=(0.5, 0.1)), tmp_path / "m0.csv")
    scrie_csv(s1, tmp_path / "m1.csv", {(s1.index[-1], "val_acc"): "nan"})
    scrie_csv(rulare(method="mimd", seed=2, val_acc=(0.5, 0.1)), tmp_path / "m2.csv", {(4, "train_loss"): "inf"})
    scrie_csv(s3, tmp_path / "m3.csv")
    scrie_csv(rulare(method="aimd", val_acc=(0.5, 0.9)), tmp_path / "a.csv")   # 2 epoci, ca restul
    t = an.divergente(an.rulari(an.incarca_tot(tmp_path))).set_index("method")
    assert t.loc["mimd", "n_rulari"] == 4 and t.loc["mimd", "n_div"] == 3
    assert t.loc["mimd", "n_acc"] == 2 and t.loc["mimd", "n_acc_lipsa"] == 1 and t.loc["mimd", "n_nefinit"] == 1
    assert t.loc["mimd", "n_incomplete"] == 1
    assert t.loc["aimd", "n_div"] == 0
    assert "n_loss" not in t.columns


def test_rulare_incompleta_e_numarata_nu_scoasa():
    # aimd s1 are 2 epoci, restul 3 -> incompleta, dar ramane in tabel (n_rulari = 2)
    df = df_din(rulare(seed=0, val_acc=(0.5, 0.7, 0.9)), rulare(seed=1, val_acc=(0.5, 0.7)))
    r = an.rulari(df)
    assert list(r.incompleta) == [False, True]
    assert an.divergente(r).loc[0, "n_incomplete"] == 1
    t = an.tabel_final(r)
    assert t.loc[0, "n_rulari"] == 2 and t.loc[0, "n_incomplete"] == 1
    assert t.loc[0, "acc_medie"] == pytest.approx(0.8)    # (0.9 + 0.7) / 2


# ---------------------------------------------------------------- time-to-accuracy

def test_epoca_stabila():
    # tinta 0.72: atinge la epoca 2, scade la 3, revine la 4 si ramane -> 4 (prima atingere 2)
    assert an.epoca_stabila([0, 1, 2, 3, 4], [0.5, 0.75, 0.6, 0.8, 0.9], 0.72) == (4, 2)
    # egal cu tinta conteaza ca atins; NaN conteaza ca sub tinta
    assert an.epoca_stabila([0, 1, 2], [0.8, np.nan, 0.72], 0.72) == (3, 1)
    # sub tinta la final -> neatins (NaN), chiar daca a atins-o mai devreme
    e, prima = an.epoca_stabila([0, 1, 2], [0.8, 0.9, 0.7], 0.72)
    assert np.isnan(e) and prima == 1
    e, prima = an.epoca_stabila([0, 1], [0.1, 0.2], 0.72)
    assert np.isnan(e) and np.isnan(prima)


def test_tinta_foloseste_val_acc_medie_pe_seed_niciodata_test_acc():
    # baseline constant: lr0=0.01 -> val_acc finale 0.8 si 0.6 (medie 0.7); lr0=0.1 -> 0.75 (medie 0.75)
    # aimd 0.95 nu e baseline. test_acc = 0.99 peste tot (ignorat). tinta = 0.9 * 0.75 = 0.675
    df = df_din(rulare(method="constant", lr0=0.01, seed=0, val_acc=(0.3, 0.8), test_acc=0.99),
                rulare(method="constant", lr0=0.01, seed=1, val_acc=(0.3, 0.6), test_acc=0.99),
                rulare(method="constant", lr0=0.1, seed=0, val_acc=(0.3, 0.75), test_acc=0.99),
                rulare(method="aimd", lr0=0.1, seed=0, val_acc=(0.3, 0.95), test_acc=0.99))
    ti = an.tinta_tta(an.rulari(df), prag=0.9)[("digits", "mlp")]
    assert ti["tinta"] == pytest.approx(0.675)
    assert ti["baseline"] == "constant" and ti["lr0"] == 0.1 and ti["acc_baseline"] == pytest.approx(0.75)


def test_time_to_accuracy_cu_revenire_si_neatins():
    # tinta = 0.9 * 0.8 (constant, singurul baseline) = 0.72
    # aimd s0: 0.5, 0.75, 0.6, 0.8, 0.9 -> stabil de la epoca 4 (nu 2: scade sub tinta la 3)
    # aimd s1: 0.6, 0.8, 0.8, 0.8, 0.7 -> sub tinta la final -> neatins (NaN), numarat
    # constant: 0.3, 0.4, 0.5, 0.6, 0.8 -> 5
    df = df_din(rulare(method="constant", val_acc=(0.3, 0.4, 0.5, 0.6, 0.8)),
                rulare(method="aimd", seed=0, val_acc=(0.5, 0.75, 0.6, 0.8, 0.9)),
                rulare(method="aimd", seed=1, val_acc=(0.6, 0.8, 0.8, 0.8, 0.7)))
    per_rulare, per_config, per_metoda, tinte = an.time_to_accuracy(df, an.rulari(df), prag=0.9)
    assert tinte[("digits", "mlp")]["tinta"] == pytest.approx(0.72)
    pr = per_rulare.set_index(["method", "seed"])
    assert pr.loc[("aimd", 0), "epoca"] == 4 and pr.loc[("aimd", 0), "epoca_prima_atingere"] == 2
    assert np.isnan(pr.loc[("aimd", 1), "epoca"]) and not pr.loc[("aimd", 1), "atins"]
    assert pr.loc[("constant", 0), "epoca"] == 5
    assert len(per_rulare) == 3                                   # nicio rulare scoasa
    pm = per_metoda.set_index("method")
    assert pm.loc["aimd", "n_rulari"] == 2 and pm.loc["aimd", "n_atins"] == 1 and pm.loc["aimd", "n_neatins"] == 1
    assert pm.loc["aimd", "epoca_medie_atinse"] == 4
    pc = per_config.set_index("method")
    assert pc.loc["aimd", "n_neatins"] == 1


def test_time_to_accuracy_fara_baseline_nu_crapa():
    df = rulare(method="aimd")
    per_rulare, per_config, per_metoda, tinte = an.time_to_accuracy(df, an.rulari(df))
    assert tinte == {} and per_rulare.empty


# ---------------------------------------------------------------- arie

def test_aria_sub_curba(tmp_path):
    # (0.5 + 0.7 + 0.9) / 3 = 0.7; a doua rulare are val_acc scris 'nan' la epoca 1 (epoca COMPLETA,
    # val nefinit) -> sansa 0.1: (0.5 + 0.1 + 0.9) / 3 = 0.5. Medie 0.6.
    # (o epoca din mijloc fara validare e eroare de format, deci NaN-ul vine din CSV, scris explicit)
    scrie_csv(rulare(seed=0), tmp_path / "s0.csv")
    scrie_csv(rulare(seed=1, val_acc=(0.5, 0.7, 0.9)), tmp_path / "s1.csv", {(5, "val_acc"): "nan"})
    t = an.aria_sub_curba(an.incarca_tot(tmp_path))
    assert t.loc[0, "arie_medie"] == pytest.approx(0.6)
    assert t.loc[0, "arie_std"] == pytest.approx(np.std([0.7, 0.5], ddof=1))


# ---------------------------------------------------------------- robustete

def test_robustete_lr0():
    # aimd: lr0=0.01 -> seed-uri 0.8, 0.9 (medie 0.85); lr0=1 -> divergent (0.15 -> sansa 0.1) si 0.5
    # medii per lr0: 0.85 si 0.30 -> medie pe grila 0.575, minim 0.30 la lr0=1
    df = df_din(rulare(lr0=0.01, seed=0, val_acc=(0.5, 0.8)), rulare(lr0=0.01, seed=1, val_acc=(0.5, 0.9)),
                rulare(lr0=1.0, seed=0, val_acc=(0.5, 0.15)), rulare(lr0=1.0, seed=1, val_acc=(0.5, 0.5)))
    t = an.robustete_lr0(an.rulari(df))
    assert t.loc[0, "acc_medie_grila"] == pytest.approx(0.575)
    assert t.loc[0, "acc_minima"] == pytest.approx(0.30)
    assert t.loc[0, "lr0_cel_mai_slab"] == 1.0
    assert t.loc[0, "n_div"] == 1


# ---------------------------------------------------------------- teste statistice

def test_holm():
    # p sortate: 0.01*3 = 0.03; 0.03*2 = 0.06; 0.04*1 = 0.04 -> monoton: 0.06
    assert np.allclose(an.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])
    # familie fixa (S4): NaN se numara ca p = 1 -> m = 2: 0.02 * 2 = 0.04; NaN ramane NaN
    out = an.holm([0.02, np.nan])
    assert out[0] == pytest.approx(0.04) and np.isnan(out[1])
    out = an.holm([0.01, np.nan, np.nan])
    assert out[0] == pytest.approx(0.03) and np.isnan(out[1:]).all()


def test_p_minim_wilcoxon():
    assert an.p_minim_wilcoxon(3) == pytest.approx(0.25)
    assert an.p_minim_wilcoxon(6) == pytest.approx(0.03125)


def _perechi(dif, ref=0.5):
    # 6 perechi (seed 0..2 x lr0 0.01, 0.1) cu diferente date fata de referinta
    rul = []
    for i, d in enumerate(dif):
        seed, lr0 = i % 3, [0.01, 0.1][i // 3]
        rul.append(rulare(method="cosine", seed=seed, lr0=lr0, val_acc=(0.3, ref)))
        rul.append(rulare(method="aimd", seed=seed, lr0=lr0, val_acc=(0.3, ref + d)))
    return df_din(*rul)


def test_wilcoxon_exact_6_perechi():
    # 6 diferente pozitive distincte -> p exact bilateral = 2 / 2^6 = 0.03125
    t, mesaje = an.teste_statistice(an.rulari(_perechi([0.01, 0.02, 0.03, 0.04, 0.05, 0.06])), "cosine")
    assert t.loc[0, "n_perechi"] == 6 and t.loc[0, "metoda_wilcoxon"] == "exact"
    assert t.loc[0, "p_wilcoxon"] == pytest.approx(0.03125)
    assert t.loc[0, "p_wilcoxon_holm"] == pytest.approx(0.03125)   # o singura metoda
    assert t.loc[0, "castiga"] == 6 and mesaje == []


def test_legaturi_detectate_si_cu_zgomot_de_virgula_mobila():
    # 0.03 si 0.03 + 1e-15 sunt aceeasi diferenta (dupa rotunjire) -> legatura -> aproximare normala,
    # etichetata 'approx', cu mesaj ca p e aproximativ
    t, mesaje = an.teste_statistice(an.rulari(_perechi([0.01, 0.02, 0.03, 0.03 + 1e-15, 0.05, 0.06])), "cosine")
    assert t.loc[0, "metoda_wilcoxon"] == "approx"
    assert any("APROXIMAT" in m for m in mesaje)


def test_avertisment_cand_p_sub_005_e_imposibil():
    df = _perechi([0.01, 0.02, 0.03, 0.04, 0.05, 0.06])
    df = df[df.lr0 == 0.01]   # raman 3 perechi -> p minim 0.25
    t, mesaje = an.teste_statistice(an.rulari(df), "cosine")
    assert t.loc[0, "n_perechi"] == 3
    assert t.loc[0, "p_wilcoxon"] == pytest.approx(0.25)
    assert any("imposibil" in m for m in mesaje)


def test_referinta_lipsa_da_eroare_cu_metodele_disponibile():
    df = df_din(rulare(method="aimd"), rulare(method="constant"))
    with pytest.raises(ValueError, match="disponibile: aimd, constant"):
        an.teste_statistice(an.rulari(df), "cosine")


def test_cli_referinta_lipsa_iese_cu_mesaj(tmp_path):
    rulare(method="aimd").to_csv(tmp_path / "a.csv", index=False)
    with pytest.raises(SystemExit, match="Metode disponibile: aimd"):
        an.main([str(tmp_path), "--referinta", "cosine", "--out", str(tmp_path / "iesiri")])


# ---------------------------------------------------------------- un singur seed / un singur lr0

def test_un_singur_seed_nu_crapa(tmp_path, capsys):
    rulare(method="constant", val_acc=(0.3, 0.8)).to_csv(tmp_path / "c.csv", index=False)
    rulare(method="aimd", val_acc=(0.5, 0.9)).to_csv(tmp_path / "a.csv", index=False)   # tot 2 epoci (F2)
    out = tmp_path / "iesiri"
    an.main([str(tmp_path / "c.csv").rsplit("/", 1)[0], "--referinta", "constant", "--out", str(out)])
    text = capsys.readouterr().out
    assert "un singur seed" in text
    assert "un singur lr0" in text
    assert "fara teste" in text
    t = pd.read_csv(out / "tabele" / f"final_gridwide_{tmp_path.name}.csv")
    assert t["acc_std"].isna().all()
    assert (out / "tabele" / f"final_gridwide_{tmp_path.name}.tex").exists()
    tu = pd.read_csv(out / "tabele" / f"tuned_lr0_final_{tmp_path.name}.csv")
    assert tu["acc_std"].isna().all() and set(tu.metrica) == {"val_acc"}
    assert set(tu.comparatie) == {"tuned lr0 (selected on validation)"}
    assert any(p.suffix == ".pdf" for p in (out / "figuri").iterdir())   # curbele se fac oricum


def test_cli_fara_factor_loss(tmp_path):
    # criteriul pe loss a fost scos -> optiunea nu mai exista
    rulare(method="constant").to_csv(tmp_path / "a.csv", index=False)
    with pytest.raises(SystemExit):
        an.main([str(tmp_path), "--referinta", "constant", "--factor-loss", "0.9", "--out", str(tmp_path / "o")])


# ---------------------------------------------------------------- tuned lr0 (selected on validation)

def test_selectie_tuned_egalitate_alege_lr0_mic_si_raporteaza_test_acc():
    # aimd s0: lr0 0.01 si 0.1 au aceeasi val_acc finala 0.9 -> egalitate -> lr0 mai mic (0.01),
    # chiar daca lr0=0.1 are test_acc mai mare (0.85): se raporteaza test_acc al rularii alese = 0.80
    # lr0 = 1: val_acc 0.95 dar NaN in loss -> divergent -> sansa 0.1 la selectie -> nu e ales
    df = df_din(rulare(lr0=0.01, val_acc=(0.5, 0.9), test_acc=0.80),
                rulare(lr0=0.1, val_acc=(0.5, 0.9), test_acc=0.85),
                rulare(lr0=1.0, val_acc=(0.5, 0.95), test_acc=0.95, loss_epoci=[[1, np.nan, 1], [1, 1, 1]]))
    sel = an.selectie_tuned_lr0(an.rulari(df))
    assert len(sel) == 1
    assert sel.loc[0, "lr0_ales"] == 0.01 and sel.loc[0, "n_lr0_la_egalitate"] == 2
    assert sel.loc[0, "n_lr0_candidati"] == 3
    assert sel.loc[0, "metrica"] == "test_acc" and sel.loc[0, "acc_raportata"] == pytest.approx(0.80)
    assert sel.loc[0, "val_acc_selectie"] == pytest.approx(0.9)


def test_tuned_fallback_val_acc_si_medie_std():
    # fara test_acc -> se raporteaza val_acc, etichetat 'val_acc'
    # s0: lr0 0.01 -> 0.8, lr0 0.1 -> 0.7 => 0.8;  s1: 0.6 / 0.9 => 0.9;  s2: 0.85 / 0.5 => 0.85
    # medie (0.8 + 0.9 + 0.85) / 3 = 0.85; std (ddof=1) = sqrt((0.05^2 + 0.05^2 + 0) / 2) = 0.05
    vals = {0: (0.8, 0.7), 1: (0.6, 0.9), 2: (0.85, 0.5)}
    df = df_din(*[rulare(lr0=lr0, seed=s, val_acc=(0.3, v[i])) for s, v in vals.items()
                  for i, lr0 in enumerate([0.01, 0.1])])
    sel = an.selectie_tuned_lr0(an.rulari(df))
    assert list(sel.lr0_ales) == [0.01, 0.1, 0.01]
    t = an.tabel_tuned_lr0(sel)
    assert t.loc[0, "metrica"] == "val_acc" and t.loc[0, "n_seeds"] == 3
    assert t.loc[0, "acc_medie"] == pytest.approx(0.85) and t.loc[0, "acc_std"] == pytest.approx(0.05)
    assert t.loc[0, "lr0_alese"] == "s0:0.01, s1:0.1, s2:0.01"
    assert t.loc[0, "comparatie"] == "tuned lr0 (selected on validation)"


def test_tuned_test_pereche_pe_seed_cu_holm():
    # referinta constant: 0.5, 0.6, 0.7 (seed 0, 1, 2)
    # aimd  = ref + (0.01, 0.02, 0.03): medie 0.02, sd 0.01 -> t = 0.02 / (0.01/sqrt(3)) = 2*sqrt(3)
    #   df = 2: p bilateral = 1 - |t| / sqrt(t^2 + 2) = 1 - sqrt(12/14)
    # cubic = ref + (0.01, 0.03, 0.05): medie 0.03, sd 0.02 -> t = 1.5*sqrt(3), t^2 = 6.75
    #   p = 1 - sqrt(6.75 / 8.75)
    # Holm (2 metode): p_aimd = 0.07418 < p_cubic = 0.12169 -> aimd: 2*0.07418 = 0.14836;
    #   cubic: max(0.14836, 1*0.12169) = 0.14836
    # Wilcoxon exact, n=3, toate pozitive: W = 0, p = 2/2^3 = 0.25; Holm: max(0.5, 0.25) = 0.5 la ambele
    ref = [0.5, 0.6, 0.7]
    rul = []
    for met, dif in [("constant", (0, 0, 0)), ("aimd", (0.01, 0.02, 0.03)), ("cubic", (0.01, 0.03, 0.05))]:
        for s in range(3):
            rul.append(rulare(method=met, seed=s, val_acc=(0.3, ref[s] + dif[s])))
    sel = an.selectie_tuned_lr0(an.rulari(df_din(*rul)))
    t, mesaje = an.teste_tuned_lr0(sel, "constant")
    t = t.set_index("method")
    p_aimd, p_cubic = 1 - math.sqrt(12 / 14), 1 - math.sqrt(6.75 / 8.75)
    assert t.loc["aimd", "n_perechi"] == 3 and t.loc["aimd", "df_t"] == 2
    assert t.loc["aimd", "t_stat"] == pytest.approx(2 * math.sqrt(3))
    assert t.loc["aimd", "p_ttest"] == pytest.approx(p_aimd)
    assert t.loc["cubic", "t_stat"] == pytest.approx(1.5 * math.sqrt(3))
    assert t.loc["cubic", "p_ttest"] == pytest.approx(p_cubic)
    assert t.loc["aimd", "p_ttest_holm"] == pytest.approx(2 * p_aimd)
    assert t.loc["cubic", "p_ttest_holm"] == pytest.approx(2 * p_aimd)
    assert t.loc["aimd", "w_stat"] == 0 and t.loc["aimd", "p_wilcoxon"] == pytest.approx(0.25)
    assert t.loc["cubic", "p_wilcoxon_holm"] == pytest.approx(0.5)
    assert set(t.metrica) == {"val_acc"} and set(t.comparatie) == {"tuned lr0 (selected on validation)"}
    assert sum("imposibil" in m for m in mesaje) == 2      # n = 3 -> p < 0.05 imposibil, se spune


def test_cli_tuned_eticheteaza_test_acc(tmp_path):
    for s in range(2):
        rulare(method="constant", seed=s, val_acc=(0.3, 0.8), test_acc=0.7 + s / 100).to_csv(
            tmp_path / f"c{s}.csv", index=False)
        rulare(method="aimd", seed=s, val_acc=(0.3, 0.9), test_acc=0.75).to_csv(tmp_path / f"a{s}.csv", index=False)
    out = tmp_path / "iesiri"
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(out), "--eticheta", "x"])
    tu = pd.read_csv(out / "tabele" / "tuned_lr0_final_x.csv").set_index("method")
    assert set(tu.metrica) == {"test_acc"}
    assert tu.loc["constant", "acc_medie"] == pytest.approx(0.705)
    tt = pd.read_csv(out / "tabele" / "tuned_lr0_teste_x.csv")
    assert tt.loc[0, "n_perechi"] == 2 and tt.loc[0, "metrica"] == "test_acc"
    g = pd.read_csv(out / "tabele" / "teste_gridwide_x.csv")
    assert set(g.comparatie) == {"grid-wide (all lr0)"}


# ---------------------------------------------------------------- runda 2 (review statistic, 5 dec)

def _tuned_cu_diferente(dife, ref=(0.5, 0.6, 0.7)):
    rul = [rulare(method="constant", seed=s, val_acc=(0.3, ref[s])) for s in range(3)]
    for met, dif in dife.items():
        rul += [rulare(method=met, seed=s, val_acc=(0.3, ref[s] + dif[s])) for s in range(3)]
    return an.selectie_tuned_lr0(an.rulari(df_din(*rul)))


def test_t_degenerat_la_diferente_constante_si_holm_cu_familie_fixa():
    # S4: reno = ref + 0.05 la toate seed-urile -> std ~ 0 -> t nedefinit, p_ttest NaN (nu 1e-33)
    # Holm cu familie fixa m = 3 (reno numarat ca p = 1):
    #   p_aimd = 1 - sqrt(6/7) = 0.074180, p_cubic = 1 - sqrt(6.75/8.75) = 0.121690
    #   aimd: 3 * 0.074180 = 0.222540; cubic: max(0.222540, 2 * 0.121690 = 0.243380) = 0.243380; reno NaN
    sel = _tuned_cu_diferente({"aimd": (0.01, 0.02, 0.03), "cubic": (0.01, 0.03, 0.05), "reno": (0.05, 0.05, 0.05)})
    t, mesaje = an.teste_tuned_lr0(sel, "constant")
    t = t.set_index("method")
    assert t.loc["reno", "t_degenerat"] and np.isnan(t.loc["reno", "t_stat"]) and np.isnan(t.loc["reno", "p_ttest"])
    assert np.isnan(t.loc["reno", "p_ttest_holm"])
    p_aimd, p_cubic = 1 - math.sqrt(6 / 7), 1 - math.sqrt(6.75 / 8.75)
    assert t.loc["aimd", "p_ttest_holm"] == pytest.approx(3 * p_aimd)
    assert t.loc["cubic", "p_ttest_holm"] == pytest.approx(2 * p_cubic)
    assert not t.loc["aimd", "t_degenerat"]
    assert any("t nedefinit" in m for m in mesaje)


def test_t_degenerat_cu_zgomot_float32_si_toate_zero():
    # diferente 0.05 +- 3e-8 (zgomot float32): std 3e-8 < 1e-6 -> degenerat, fara p artificial
    ref = pd.Series([0.5, 0.6, 0.7])
    rand, _ = an.test_pereche(ref + np.array([0.05, 0.05 + 3e-8, 0.05 - 3e-8]), ref)
    assert rand["t_degenerat"] and np.isnan(rand["p_ttest"])
    # toate diferentele 0 -> t nedefinit, p = 1
    rand, _ = an.test_pereche(ref.copy(), ref)
    assert rand["t_degenerat"] and rand["p_ttest"] == 1.0 and np.isnan(rand["t_stat"])


def test_t_pe_diferente_nerotunjite():
    # S6: diferentele au o componenta sub 1e-9 (rotunjirea la 9 zecimale ar schimba-o);
    # t trebuie sa fie exact scipy pe diferentele brute
    ref = pd.Series([0.5, 0.6, 0.7])
    dif = np.array([0.0100000000004, 0.0200000000001, 0.0300000000004])
    rand, _ = an.test_pereche(ref + dif, ref)
    asteptat = stats.ttest_1samp((ref + dif).to_numpy() - ref.to_numpy(), 0.0)
    assert rand["t_stat"] == pytest.approx(asteptat.statistic, rel=1e-13)
    assert rand["t_stat"] != pytest.approx(stats.ttest_1samp(np.round(dif, 9), 0.0).statistic, rel=1e-13)


def test_baselines_parametru_si_metode_necunoscute(tmp_path, capsys):
    # S5: 'cosine_annealing' (0.99) nu e in lista implicita -> tinta 0.9 * 0.6 = 0.54 si avertisment;
    # cu baselines date explicit -> tinta 0.9 * 0.99 = 0.891
    df = df_din(rulare(method="cosine_annealing", val_acc=(0.5, 0.99)), rulare(method="constant", val_acc=(0.5, 0.6)))
    r = an.rulari(df)
    assert an.metode_necunoscute(r) == ["cosine_annealing"]
    assert an.tinta_tta(r, 0.9)[("digits", "mlp")]["tinta"] == pytest.approx(0.54)
    ti = an.tinta_tta(r, 0.9, baselines=["constant", "cosine_annealing"])[("digits", "mlp")]
    assert ti["tinta"] == pytest.approx(0.891) and ti["baseline"] == "cosine_annealing"
    assert an.metode_necunoscute(r, ["constant", "cosine_annealing"]) == []
    for i, d in enumerate([rulare(method="cosine_annealing", val_acc=(0.5, 0.99)),
                           rulare(method="constant", val_acc=(0.5, 0.6))]):          # aceleasi epoci (F2)
        d.to_csv(tmp_path / f"{i}.csv", index=False)
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(tmp_path / "o")])
    assert "metode necunoscute: cosine_annealing" in capsys.readouterr().out


def test_tta_cenzurat_nu_depinde_de_care_rulari_ating_tinta():
    # S3: tinta 0.72 (ca in test_time_to_accuracy_cu_revenire_si_neatins), E = 5 epoci -> cenzura 6
    # aimd s0: 4; aimd s1: neatins -> 6. medie cenzurata (4 + 6)/2 = 5, mediana 5, frac_atins 0.5
    # medie doar pe atinse = 4 (ramane, etichetata)
    df = df_din(rulare(method="constant", val_acc=(0.3, 0.4, 0.5, 0.6, 0.8)),
                rulare(method="aimd", seed=0, val_acc=(0.5, 0.75, 0.6, 0.8, 0.9)),
                rulare(method="aimd", seed=1, val_acc=(0.6, 0.8, 0.8, 0.8, 0.7)))
    per_rulare, _, per_metoda, _ = an.time_to_accuracy(df, an.rulari(df), prag=0.9)
    pm = per_metoda.set_index("method")
    assert pm.loc["aimd", "frac_atins"] == pytest.approx(0.5)
    assert pm.loc["aimd", "epoca_medie_cenzurata"] == pytest.approx(5)
    assert pm.loc["aimd", "epoca_mediana_cenzurata"] == pytest.approx(5)
    assert pm.loc["aimd", "epoca_medie_atinse"] == pytest.approx(4)
    assert pm.loc["aimd", "valoare_cenzura"] == 6
    assert pm.loc["constant", "epoca_medie_cenzurata"] == pytest.approx(5)


def test_val_este_test_marcheaza_toate_iesirile(tmp_path, monkeypatch):
    # S8: cu --val-este-test: coloana val_este_test = True in TOATE CSV-urile, nota in TOATE legendele
    # .tex si in toate figurile; fara flag: coloana False si fara nota
    for s in range(2):
        for lr0 in (0.01, 0.1):
            rulare(method="constant", seed=s, lr0=lr0, val_acc=(0.3, 0.8)).to_csv(tmp_path / f"c{s}{lr0}.csv", index=False)
            rulare(method="aimd", seed=s, lr0=lr0, val_acc=(0.5, 0.85 + s / 100)).to_csv(
                tmp_path / f"a{s}{lr0}.csv", index=False)
    note = []
    original = an._nota_fig
    monkeypatch.setattr(an, "_nota_fig", lambda fig, nota: (note.append(nota), original(fig, nota)))
    out = tmp_path / "cu"
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(out), "--eticheta", "x", "--val-este-test"])
    csvuri = sorted((out / "tabele").glob("*.csv"))
    assert len(csvuri) == 13   # final, divergente, rulari, robustete, tta x3, arie, congestii, teste_gridwide, tuned x3
    for f in csvuri:
        assert pd.read_csv(f)["val_este_test"].all(), f.name
        assert "val = test" in f.with_suffix(".tex").read_text(), f.name
    nr_fig = len(list((out / "figuri").glob("*.png")))
    assert len(note) == nr_fig and all("val = test" in n for n in note)
    note.clear()
    out2 = tmp_path / "fara"
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(out2), "--eticheta", "x"])
    for f in sorted((out2 / "tabele").glob("*.csv")):
        assert not pd.read_csv(f)["val_este_test"].any()
        assert "val = test" not in f.with_suffix(".tex").read_text()
    assert all(n == "" for n in note)


# ---------------------------------------------------------------- runda 3: validator + conventia lui Alin

def _scrie_digits(d, cale):
    """Ca src/experiment_digits.py (csv.DictWriter): val_* neevaluat = '' ; NaN real in train_loss =
    float('nan') -> scris 'nan'."""
    import csv
    with open(cale, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(d.columns))
        w.writeheader()
        for rec in d.to_dict("records"):
            for c in ("val_loss", "val_acc"):
                if isinstance(rec[c], float) and math.isnan(rec[c]):
                    rec[c] = ""
            w.writerow(rec)


def _nan_oprita(seed=1):
    # train_loss NaN in epoca 3, antrenarea se opreste fara validare in epoca 3
    return rulare(seed=seed, val_acc=(0.5, 0.9, np.nan), loss_epoci=[[1, 1, 1], [1, 1, 1], [1, np.nan, np.nan]],
                  val_loss_epoci=[1, 1, np.nan])


def test_validator_digits_style_trece_si_nan_real_e_divergent(tmp_path):
    # fisier valid scris ca experiment_digits ('nan' literal in train_loss) -> trece; rularea e divergenta
    _scrie_digits(_nan_oprita(), tmp_path / "a.csv")
    erori, avert = an.valideaza_csv(tmp_path / "a.csv")
    assert erori == [] and avert == []
    r = an.rulari(an.incarca_tot(tmp_path))
    assert r.loc[0, "divergenta"] and r.loc[0, "criterii"] == "nefinit" and r.loc[0, "acc"] == pytest.approx(0.1)


def test_validator_pandas_implicit_cu_nan_real_e_eroare_nu_analiza_tacuta(tmp_path, capsys):
    # pandas to_csv implicit scrie NaN-ul real din train_loss ca celula goala -> eroare de format
    # (fisier, rand, coloana) si analiza NU porneste; toate fisierele gresite sunt listate, nu doar primul
    _nan_oprita().to_csv(tmp_path / "rau1.csv", index=False)
    d = rulare(seed=2)
    d["lr"] = d["lr"].astype(object)
    d.loc[4, "lr"] = "abc"
    d.to_csv(tmp_path / "rau2.csv", index=False)
    rulare(seed=3).to_csv(tmp_path / "bun.csv", index=False)
    erori, _ = an.valideaza_csv(tmp_path / "rau1.csv")
    # randurile 7 si 8 din date (index 7, 8) -> liniile 9 si 10 din fisier, step 7 si 8
    assert erori == [f"{tmp_path / 'rau1.csv'}: rand 9 (step=7), coloana train_loss: celula goala "
                     "(conventia: train_loss nu e niciodata gol; un NaN real se scrie 'nan')",
                     f"{tmp_path / 'rau1.csv'}: rand 10 (step=8), coloana train_loss: celula goala "
                     "(conventia: train_loss nu e niciodata gol; un NaN real se scrie 'nan')"]
    erori, _ = an.valideaza_csv(tmp_path / "rau2.csv")
    assert erori == [f"{tmp_path / 'rau2.csv'}: rand 6 (step=4), coloana lr: text neparsabil 'abc'"]
    with pytest.raises(an.EroareValidare):
        an.incarca_tot(tmp_path)
    with pytest.raises(SystemExit) as ex:
        an.main([str(tmp_path), "--referinta", "aimd", "--out", str(tmp_path / "o")])
    assert "rau1.csv" in str(ex.value.code) and "rau2.csv" in str(ex.value.code) and "3 erori de format in 2 fisiere" in str(ex.value.code)
    assert not (tmp_path / "o").exists()                       # nimic exportat
    with pytest.raises(SystemExit) as ex:
        an.main([str(tmp_path), "--doar-valideaza"])
    assert "VALIDARE ESUATA: 3 erori in 2 din 3 fisiere" in str(ex.value.code)


def test_validator_respinge_pandas_na_rep_nan(tmp_path):
    # to_csv(na_rep='nan') scrie 'nan' si in celulele neevaluate (val_* din interiorul epocii) -> RESPINS
    # (decizia lui Alin). 3 epoci x 2 randuri interioare x 2 coloane (val_loss, val_acc) = 12 erori;
    # prima: randul de date 0 = linia 2, step 0, coloana val_loss
    rulare(val_acc=(0.5, 0.9, 0.95)).to_csv(tmp_path / "a.csv", index=False, na_rep="nan")
    erori, avert = an.valideaza_csv(tmp_path / "a.csv")
    assert len(erori) == 12 and avert == []
    assert erori[0] == (f"{tmp_path / 'a.csv'}: rand 2 (step=0), coloana val_loss: valoare 'nan' pe un rand care "
                        "nu e ultimul al epocii 0 (conventia: gol = neevaluat; nici 'nan' nu e permis aici, "
                        "ex. to_csv(na_rep='nan'))")
    assert any("rand 3 (step=1), coloana val_acc" in e for e in erori)
    with pytest.raises(SystemExit) as ex:
        an.main([str(tmp_path), "--doar-valideaza"])
    assert "VALIDARE ESUATA: 12 erori in 1 din 1 fisiere" in str(ex.value.code)
    # o valoare scrisa in interior (nu doar 'nan') e la fel eroare, si pt test_acc
    d = rulare(val_acc=(0.5, 0.9), test_acc=0.8)
    d.loc[1, "test_acc"] = 0.7
    d.to_csv(tmp_path / "b.csv", index=False)      # restul NaN -> gol (fara NaN real in train_loss)
    erori, _ = an.valideaza_csv(tmp_path / "b.csv")
    assert len(erori) == 1 and "rand 3 (step=1), coloana test_acc: valoare '0.7'" in erori[0]


def test_salvare_csv_din_experiment_digits_cu_nan_real_e_acceptat_si_divergent(tmp_path):
    # scriu cu functia lui P4 (importata, nu copiata): val_* neevaluate = '' (ca in executa()),
    # NaN real = float('nan') -> 'nan'. train_loss NaN in epoca 2, val_loss NaN real la finalul ei.
    from src.experiment_digits import salvare_csv
    d = rulare(val_acc=(0.5, 0.9, 0.12), loss_epoci=[[1, 1, 1], [1, 1, 1], [np.nan] * 3],
               val_loss_epoci=[1.0, 1.0, np.nan])
    capete = set(d.groupby("epoch").tail(1).index)
    randuri = []
    for i, rec in zip(d.index, d.to_dict("records")):
        if i not in capete:
            rec["val_loss"] = rec["val_acc"] = ""
        randuri.append(rec)
    salvare_csv(randuri, str(tmp_path / "a.csv"))
    text = (tmp_path / "a.csv").read_text()
    assert ",nan," in text                       # NaN real scris literal
    assert an.valideaza_csv(tmp_path / "a.csv") == ([], [])
    r = an.rulari(an.incarca_tot(tmp_path))
    assert r.loc[0, "divergenta"] and r.loc[0, "criterii"] == "nefinit+acc" and r.loc[0, "acc"] == pytest.approx(0.1)
    assert not r.loc[0, "incompleta"]


def test_validator_epoca_din_mijloc_fara_validare_e_eroare_ultima_nu(tmp_path):
    # epoca 1 (din 3) fara validare pe ultimul rand -> eroare; doar ultima epoca poate lipsi (S1)
    d = rulare(val_acc=(0.5, 0.9, 0.95))
    d.loc[5, ["val_loss", "val_acc"]] = np.nan
    _scrie_digits(d, tmp_path / "a.csv")
    erori, _ = an.valideaza_csv(tmp_path / "a.csv")
    assert len(erori) == 1 and "rand 7 (step=5), coloana val_acc: epoca 1 nu are validare" in erori[0]
    # val_acc scris, val_loss gol -> eroare
    d = rulare(val_acc=(0.5, 0.9))
    d.loc[2, "val_loss"] = np.nan
    _scrie_digits(d, tmp_path / "b.csv")
    erori, _ = an.valideaza_csv(tmp_path / "b.csv")
    assert len(erori) == 1 and "val_loss/val_acc: una e goala" in erori[0]


def test_s1_rulare_taiata_ramane_incompleta_nu_divergenta_dupa_validare(tmp_path):
    # ultima epoca taiata (ultimul rand lipseste) -> validatorul o accepta; incompleta, acc 0.9, nedivergenta
    _scrie_digits(rulare(seed=0, val_acc=(0.5, 0.9, 0.95)).iloc[:-1], tmp_path / "s0.csv")
    _scrie_digits(rulare(seed=1, val_acc=(0.5, 0.9, 0.95)), tmp_path / "s1.csv")
    assert an.valideaza_folder(tmp_path)[0] == []
    r = an.rulari(an.incarca_tot(tmp_path)).set_index("seed")
    assert r.loc[0, "incompleta"] and not r.loc[0, "divergenta"] and r.loc[0, "acc"] == pytest.approx(0.9)
    assert r.loc[0, "nr_epoci"] == 2 and r.loc[0, "n_epoci_fara_val"] == 1
    assert not r.loc[1, "incompleta"]


def _wilcoxon_enumerare_de_mana(dif):
    # 2^n combinatii de semne pe rang-urile |dif| nenule; p = P(|W+ - T/2| >= |w+ - T/2|)
    import itertools
    nz = np.array([x for x in dif if x != 0])
    rg = stats.rankdata(np.abs(nz))
    T, w = rg.sum(), rg[nz > 0].sum()
    bune = sum(abs(sum(r for r, s in zip(rg, semne) if s) - T / 2) >= abs(w - T / 2) - 1e-12
               for semne in itertools.product([0, 1], repeat=len(nz)))
    return bune / 2 ** len(nz)


def test_wilcoxon_exact_fara_legaturi_si_approx_cu_legaturi():
    # fara legaturi -> exact = enumerare de mana:
    #   [0.01, 0.02, -0.03]: rang-uri 1, 2, 3; W+ = 3, T/2 = 3 -> |W+ - 3| = 0 -> toate 8 -> p = 1
    #   [0.01, 0.02, 0.03]:  W+ = 6 -> doar +++ si --- -> 2/8 = 0.25
    #   [0.01, 0.02, 0]: zeroul se scoate -> rang-uri 1, 2, W+ = 3 -> ++ si -- -> 2/4 = 0.5
    ref = pd.Series(np.zeros(3))
    for dif, p in [([0.01, 0.02, -0.03], 1.0), ([0.01, 0.02, 0.03], 0.25), ([0.01, 0.02, 0.0], 0.5)]:
        rand, _ = an.test_pereche(pd.Series(dif), ref)
        assert rand["metoda_wilcoxon"] == "exact" and rand["p_wilcoxon"] == pytest.approx(p)
        assert rand["p_wilcoxon"] == pytest.approx(_wilcoxon_enumerare_de_mana(dif))
    for dif in ([-1, 2, -3, 4, 5, 6, 7], [0.3, -0.12, 0.25, 0.07, 0.41, -0.05, 0.19]):
        assert an.wilcoxon_exact(dif)[1] == pytest.approx(_wilcoxon_enumerare_de_mana(dif), abs=1e-12)
        assert an.wilcoxon_exact(dif)[1] == pytest.approx(stats.wilcoxon(dif, method="exact").pvalue, abs=1e-12)
    # cu legaturi ([0.05]*3, [0.01, 0.01, 0.02]) -> 'approx', mesaj explicit; p_minim_posibil pastrat
    rand, mesaje = an.test_pereche(pd.Series([0.05, 0.05, 0.05]), ref)
    assert rand["metoda_wilcoxon"] == "approx" and rand["p_minim_posibil"] == pytest.approx(0.25)
    assert any("APROXIMAT" in m and "sub minimul exact" in m for m in mesaje)
    rand, _ = an.test_pereche(pd.Series([0.01, 0.01, 0.02]), ref)
    assert rand["metoda_wilcoxon"] == "approx"


def test_epoci_planificate_per_metoda(tmp_path):
    # plateau cu 2 epoci planificate langa aimd cu 3: implicit (maximul per metoda) plateau NU e incompleta,
    # cenzura plateau = 3, aimd = 4. Cu --epoci 3 (toate): plateau incompleta, cenzura 4.
    # Cu --epoci 3 plateau=2: plateau completa, cenzura 3.
    df = df_din(rulare(method="plateau", val_acc=(0.5, 0.6)), rulare(method="aimd", val_acc=(0.5, 0.9, 0.95)))
    r = an.rulari(df)
    rr = r.set_index("method")
    assert not rr.loc["plateau", "incompleta"] and rr.loc["plateau", "epoci_planificate"] == 2
    pr = an.time_to_accuracy(df, r, 0.9)[0].set_index("method")
    assert pr.loc["plateau", "valoare_cenzura"] == 3 and pr.loc["aimd", "valoare_cenzura"] == 4
    assert an.rulari(df, epoci_planificate={None: 3}).set_index("method").loc["plateau", "incompleta"]
    assert an.rulari(df, epoci_planificate=3).set_index("method").loc["plateau", "incompleta"]
    r2 = an.rulari(df, epoci_planificate={None: 3, "plateau": 2}).set_index("method")
    assert not r2.loc["plateau", "incompleta"] and not r2.loc["aimd", "incompleta"]
    for m, d in df.groupby("method"):
        d.to_csv(tmp_path / f"{m}.csv", index=False)
    out = tmp_path / "o"
    an.main([str(tmp_path), "--referinta", "plateau", "--epoci", "3", "plateau=2", "--out", str(out), "--eticheta", "x"])
    tta = pd.read_csv(out / "tabele" / "tta_rulari_x.csv").set_index("method")
    assert tta.loc["plateau", "valoare_cenzura"] == 3 and tta.loc["aimd", "valoare_cenzura"] == 4
    assert not pd.read_csv(out / "tabele" / "rulari_x.csv")["incompleta"].any()


def test_doar_valideaza_ok(tmp_path, capsys):
    _scrie_digits(rulare(), tmp_path / "a.csv")
    an.main([str(tmp_path), "--doar-valideaza"])
    assert "VALIDARE OK: 1 fisiere" in capsys.readouterr().out


# ---------------------------------------------------------------- runda 3: G1, G3, G4

def test_validator_step_repetat_si_epoca_care_scade_sunt_erori(tmp_path):
    # G1: rulare reluata adaugata in acelasi fisier: steps 0-5 (epocile 0, 1), apoi din nou 3-8 (epocile 1, 2)
    # -> step-urile 3, 4, 5 apar de doua ori (6 randuri) -> 6 erori de step
    a = rulare(val_acc=(0.5, 0.6))                                     # steps 0..5
    b = rulare(val_acc=(0.5, 0.9, 0.97)).iloc[3:].copy()               # steps 3..8, epocile 1, 2
    _scrie_digits(pd.concat([a, b], ignore_index=True), tmp_path / "a.csv")
    erori, _ = an.valideaza_csv(tmp_path / "a.csv")
    assert len([e for e in erori if "coloana step: step" in e]) == 6
    assert any("rand 5 (step=3), coloana step: step 3 apare de mai multe ori" in e for e in erori)
    with pytest.raises(an.EroareValidare):
        an.incarca_tot(tmp_path)
    # epoca scade cand step-ul creste: step 3 are epoca 0 dupa step 2 cu epoca 1 -> 1 eroare
    d = rulare(val_acc=(0.5, 0.6))
    d.loc[2, "epoch"] = 1
    d.loc[2, ["val_loss", "val_acc"]] = np.nan
    d.loc[5, ["val_loss", "val_acc"]] = np.nan
    d.loc[[0, 1], "epoch"] = 0
    d.loc[3, "epoch"] = 0
    _scrie_digits(d, tmp_path / "b.csv")
    erori, _ = an.valideaza_csv(tmp_path / "b.csv")
    assert erori == [f"{tmp_path / 'b.csv'}: rand 5 (step=3), coloana epoch: epoca 0 e mai mica decat epoca "
                     "randului cu step-ul anterior (epoca trebuie sa nu scada cand step-ul creste)"]


def test_validator_epoci_neconsecutive_sunt_eroare(tmp_path):
    # G3: epocile 0, 1, 3 -> eroare cu epoca lipsa [2]
    d = rulare(val_acc=(0.5, 0.6, 0.7))
    d.loc[d.epoch == 2, "epoch"] = 3
    _scrie_digits(d, tmp_path / "a.csv")
    erori, _ = an.valideaza_csv(tmp_path / "a.csv")
    assert erori == [f"{tmp_path / 'a.csv'}: coloana epoch: epoci lipsa [2] intre 0 si 3 "
                     "(epocile trebuie sa fie consecutive)"]


def test_avertisment_cand_maximele_de_epoci_difera_intre_metode(capsys):
    # G4: aimd taiata la 2 epoci in toate rularile, constant are 3 -> implicitul nu o vede (incompleta False),
    # dar se tipareste un avertisment; cu --epoci 3 e detectata
    df = df_din(rulare(method="aimd", seed=0, val_acc=(0.5, 0.9)), rulare(method="aimd", seed=1, val_acc=(0.5, 0.9)),
                rulare(method="constant", val_acc=(0.5, 0.6, 0.7)))
    r = an.rulari(df)
    assert not r[r.method == "aimd"]["incompleta"].any()
    out = capsys.readouterr().out
    assert "numarul maxim de epoci complete difera intre metode (aimd=2, constant=3)" in out
    assert an.rulari(df, epoci_planificate=3).query("method == 'aimd'")["incompleta"].all()
    assert "difera intre metode" not in capsys.readouterr().out          # cu --epoci nu mai avertizeaza


def test_validator_epocile_incep_de_la_0(tmp_path):
    # R1: epocile 1..3 -> eroare cu fisier, coloana epoch, cea mai mica epoca 1
    d = rulare(val_acc=(0.5, 0.6, 0.7))
    d["epoch"] += 1
    _scrie_digits(d, tmp_path / "a.csv")
    erori, _ = an.valideaza_csv(tmp_path / "a.csv")
    assert erori == [f"{tmp_path / 'a.csv'}: coloana epoch: cea mai mica epoca e 1, nu 0 (epocile incep de la 0)"]
    # doar epocile 3..4 (log fara primele epoci) -> eroare
    d = rulare(val_acc=(0.5, 0.6))
    d["epoch"] += 3
    _scrie_digits(d, tmp_path / "b.csv")
    erori, _ = an.valideaza_csv(tmp_path / "b.csv")
    assert erori == [f"{tmp_path / 'b.csv'}: coloana epoch: cea mai mica epoca e 3, nu 0 (epocile incep de la 0)"]
    with pytest.raises(an.EroareValidare):
        an.incarca_tot(tmp_path)
    # fisier digits-style numerotat de la 0 -> trece
    _scrie_digits(rulare(val_acc=(0.5, 0.6, 0.7)), tmp_path / "c.csv")
    assert an.valideaza_csv(tmp_path / "c.csv") == ([], [])


# ---------------------------------------------------------------- 10 dec: D7, arie pe epoci complete, congestii,
# nume de metode configurabile (ablatia aimd_sigur), Wilcoxon primar

def _d7(tmp_path, nume="d7.csv", train="nan", val="nan", test_acc=None, seed=1, val_acc=(0.5, 0.8, 0.9),
        method="aimd"):
    """Rulare de 3 epoci planificate oprita (D7) la step 7 (epoca 2, randul 2 din 3; step 8 nu mai exista).
    Ultimul rand: train_loss = train ('nan'/'inf' = D7; un numar = taiere cu loss finit), val_loss/val_acc
    (si test_acc daca exista coloana) = val ('nan' sau '' = gol)."""
    d = rulare(method=method, seed=seed, val_acc=val_acc, test_acc=test_acc).iloc[:-1].copy()
    i = d.index[-1]
    explicit = {(i, "train_loss"): train, (i, "val_loss"): val, (i, "val_acc"): val}
    if test_acc is not None:
        explicit[(i, "test_acc")] = val
    return scrie_csv(d, tmp_path / nume, explicit)


@pytest.mark.parametrize("train,val", [("nan", "nan"), ("nan", ""), ("inf", "nan"), ("-inf", "")])
def test_d7_oprita_la_nan_e_divergenta_nu_incompleta(tmp_path, train, val):
    # s0 completa (0.5, 0.8, 0.9); s1 oprita la step 7 (epoca 2) cu train_loss nefinit.
    # Asteptat s1: validatorul o accepta; epoci complete 0, 1 (epoca 2 = epoca de oprire, nu completa nici cu
    # val 'nan'); criterii = 'nefinit' (val_acc finala 0.8 > 0.2, deci nici acc, nici acc_lipsa);
    # divergenta, acc = sansa 0.1, incompleta False, epoci_completate_sansa = 3 - 2 = 1
    scrie_csv(rulare(seed=0, val_acc=(0.5, 0.8, 0.9)), tmp_path / "s0.csv")
    _d7(tmp_path, train=train, val=val)
    assert an.valideaza_folder(tmp_path)[0] == []
    r = an.rulari(an.incarca_tot(tmp_path)).set_index("seed")
    assert r.loc[1, "oprita_nefinit"] and r.loc[1, "divergenta"] and r.loc[1, "criterii"] == "nefinit"
    assert not r.loc[1, "incompleta"]
    assert r.loc[1, "nr_epoci"] == 2 and r.loc[1, "ultima_epoca_completa"] == 1
    assert r.loc[1, "val_acc_finala"] == pytest.approx(0.8) and r.loc[1, "acc"] == pytest.approx(0.1)
    assert r.loc[1, "epoci_completate_sansa"] == 1
    assert not r.loc[0, "oprita_nefinit"] and not r.loc[0, "divergenta"] and r.loc[0, "epoci_completate_sansa"] == 0
    # nicio tabela nu o numara ca incompleta
    r = r.reset_index()
    assert an.tabel_final(r).loc[0, "n_incomplete"] == 0 and an.tabel_final(r).loc[0, "n_div"] == 1
    t = an.divergente(r).loc[0]
    assert t["n_incomplete"] == 0 and t["n_div"] == 1 and t["n_nefinit"] == 1 and t["n_oprite_nefinit"] == 1
    assert t["n_acc_lipsa"] == 0


def test_d7_cu_test_acc_nan_si_raportare_test_acc(tmp_path):
    # coloana test_acc: s0 completa cu test_acc 0.88; s1 D7 cu train 'inf' si val_*/test_acc 'nan' pe ultimul
    # rand -> metrica test_acc; s1 divergenta -> acc = sansa 0.1; medie (0.88 + 0.1) / 2 = 0.49
    scrie_csv(rulare(seed=0, val_acc=(0.5, 0.8, 0.9), test_acc=0.88), tmp_path / "s0.csv")
    _d7(tmp_path, train="inf", val="nan", test_acc=0.88)
    assert an.valideaza_folder(tmp_path)[0] == []
    r = an.rulari(an.incarca_tot(tmp_path))
    assert set(r.metrica) == {"test_acc"}
    t = an.tabel_final(r)
    assert t.loc[0, "acc_medie"] == pytest.approx(0.49) and t.loc[0, "n_incomplete"] == 0


def test_taiere_cu_loss_finit_ramane_incompleta(tmp_path):
    # acelasi fisier ca la D7, dar train_loss finit (1.0) si val gol pe ultimul rand -> taiata (timeout):
    # incompleta, NU divergenta, NU oprita_nefinit, acc 0.8 (epoca 1), fara completare cu sansa
    scrie_csv(rulare(seed=0, val_acc=(0.5, 0.8, 0.9)), tmp_path / "s0.csv")
    _d7(tmp_path, train="1.0", val="")
    r = an.rulari(an.incarca_tot(tmp_path)).set_index("seed")
    assert r.loc[1, "incompleta"] and not r.loc[1, "divergenta"] and not r.loc[1, "oprita_nefinit"]
    assert r.loc[1, "acc"] == pytest.approx(0.8) and r.loc[1, "epoci_completate_sansa"] == 0
    assert an.divergente(r.reset_index()).loc[0, "n_incomplete"] == 1


def test_validator_d7_respinge_in_continuare_val_loss_gol_cu_val_acc_nan(tmp_path):
    # D7 nu relaxeaza regula 'val_loss si val_acc amandoua goale sau amandoua scrise'
    d = rulare(val_acc=(0.5, 0.8, 0.9)).iloc[:-1].copy()
    scrie_csv(d, tmp_path / "a.csv", {(7, "train_loss"): "nan", (7, "val_acc"): "nan"})
    erori, _ = an.valideaza_csv(tmp_path / "a.csv")
    assert len(erori) == 1 and "val_loss/val_acc: una e goala" in erori[0]
    # si o valoare pe un rand din interiorul epocii de oprire ramane eroare
    scrie_csv(d, tmp_path / "b.csv", {(7, "train_loss"): "nan", (7, "val_acc"): "nan", (7, "val_loss"): "nan",
                                      (6, "val_acc"): "nan", (6, "val_loss"): "nan"})
    erori, _ = an.valideaza_csv(tmp_path / "b.csv")
    assert len(erori) == 2 and all("rand 8 (step=6)" in e and "nu e ultimul al epocii 2" in e for e in erori)


def test_arie_incompleta_doar_epoci_complete_si_d7_completata_cu_sansa(tmp_path):
    # 3 epoci planificate (s0 completa). Sansa digits 0.1.
    # s0: (0.5 + 0.8 + 0.9) / 3 = 0.733333
    # s1 taiata cu loss finit (incompleta, nedivergenta): doar epocile complete (0.5 + 0.8) / 2 = 0.65
    #     (inainte: epoca taiata -> sansa, (0.5 + 0.8 + 0.1) / 3 = 0.466667)
    # s2 D7 (divergenta, oprita in epoca 2): (0.5 + 0.8 + 0.1) / 3 = 0.466667 (epoca 2 planificata -> sansa)
    scrie_csv(rulare(seed=0, val_acc=(0.5, 0.8, 0.9)), tmp_path / "s0.csv")
    _d7(tmp_path, "s1.csv", train="1.0", val="", seed=1)
    _d7(tmp_path, "s2.csv", train="nan", val="nan", seed=2)
    df = an.incarca_tot(tmp_path)
    r = an.rulari(df)
    t = an.aria_sub_curba(df, r=r)
    vals = [(0.5 + 0.8 + 0.9) / 3, 0.65, (0.5 + 0.8 + 0.1) / 3]
    assert t.loc[0, "arie_medie"] == pytest.approx(np.mean(vals))
    assert t.loc[0, "arie_std"] == pytest.approx(np.std(vals, ddof=1))
    assert t.loc[0, "n_rulari"] == 3 and t.loc[0, "n_div"] == 1 and t.loc[0, "n_incomplete"] == 1
    assert t.loc[0, "n_completate_sansa"] == 1 and t.loc[0, "n_fara_arie"] == 0
    # fara r: aceeasi valoare (r calculat intern)
    assert an.aria_sub_curba(df).loc[0, "arie_medie"] == pytest.approx(np.mean(vals))
    # cu --epoci 5: D7 primeste sansa pe 3 epoci: (0.5 + 0.8 + 3 * 0.1) / 5 = 0.32; s0 si s1 nedivergente,
    # deci tot pe epocile lor complete (0.733333, 0.65) desi sunt incomplete fata de 5
    r5 = an.rulari(df, epoci_planificate=5)
    t5 = an.aria_sub_curba(df, r=r5)
    vals5 = [(0.5 + 0.8 + 0.9) / 3, 0.65, 0.32]
    assert t5.loc[0, "arie_medie"] == pytest.approx(np.mean(vals5))


def test_tta_rulare_d7_nu_atinge_tinta(tmp_path):
    # constant (baseline): 0.3, 0.5, 0.8 -> tinta 0.9 * 0.8 = 0.72
    # aimd D7: 0.75, 0.8, apoi oprita in epoca 2. Pe epocile complete ar fi 'stabil' de la epoca 1;
    # cu epoca 2 planificata -> sansa 0.1 < 0.72 -> neatins, cenzurat la 3 + 1 = 4
    scrie_csv(rulare(method="constant", seed=1, val_acc=(0.3, 0.5, 0.8)), tmp_path / "c.csv")
    _d7(tmp_path, val_acc=(0.75, 0.8, 0.9))
    # (cu --epoci 3; fara --epoci, implicitul = maximul METODEI = 2 epoci complete, deci nimic de completat:
    # limita G4 cunoscuta, avertizata; vezi ultimul assert)
    df = an.incarca_tot(tmp_path)
    pr = an.time_to_accuracy(df, an.rulari(df, epoci_planificate=3), prag=0.9)[0].set_index("method")
    assert pr.loc["constant", "tinta"] == pytest.approx(0.72)
    assert not pr.loc["aimd", "atins"] and np.isnan(pr.loc["aimd", "epoca"])
    assert pr.loc["aimd", "epoca_cenzurata"] == 4 and pr.loc["aimd", "epoca_prima_atingere"] == 1
    assert pr.loc["constant", "epoca"] == 3
    # fara --epoci: implicitul (maximul metodei = 2) nu completeaza nimic, dar F4 (divergent -> neatins) o
    # prinde oricum; main refuza oricum sa ruleze fara --epoci aici (F2)
    r_impl = an.rulari(df)
    assert r_impl.set_index("method").loc["aimd", "epoci_completate_sansa"] == 0
    assert np.isnan(an.time_to_accuracy(df, r_impl, prag=0.9)[0].set_index("method").loc["aimd", "epoca"])


def _cu_congestii(d, randuri, lr):
    d = d.copy()
    for i, l in zip(randuri, lr):
        d.loc[i, "congestion"] = 1
        d.loc[i, "lr"] = l
    return d


def test_tabel_congestii():
    # aimd lr0=0.01: s0 congestii la randurile 2 (lr dupa 0.005) si 5 (lr dupa 0.0025); randurile anterioare
    #                (1, 4) au lr 0.01 -> lr INAINTE mediu 0.01, dupa 0.00375; n 2, n_pasi 9;
    #                s1 fara congestii -> n 0, lr NaN.
    #   n_congestii: medie (2 + 0) / 2 = 1, std ddof=1 = sqrt(((2-1)^2 + (0-1)^2) / 1) = sqrt(2)
    #   la 1000 pasi: 2000/9 = 222.22 si 0 -> medie 111.11, std sqrt(2) * 111.11
    #   lr_mediu_congestie: doar s0 -> medie 0.01, std NaN (o singura valoare); n_cu 1, n_fara 1
    # aimd_sigur (varianta TCP) fara congestii -> status ok, n 0 +- 0, lr NaN, n_fara 2
    # constant (baseline) fara congestii -> n.a., toate valorile NaN
    # plateau (baseline) cu o congestie (rand 4, lr 0.004) -> inclus (ok): n 1, lr 0.004
    df = df_din(_cu_congestii(rulare(seed=0), [2, 5], [0.005, 0.0025]), rulare(seed=1),
                rulare(method="aimd_sigur", seed=0), rulare(method="aimd_sigur", seed=1),
                rulare(method="constant"), _cu_congestii(rulare(method="plateau"), [4], [0.004]))
    pr = an.congestii_per_rulare(df).set_index(["method", "seed"])
    assert pr.loc[("aimd", 0), "n_congestii"] == 2 and pr.loc[("aimd", 0), "lr_mediu_congestie"] == pytest.approx(0.01)
    assert pr.loc[("aimd", 0), "lr_mediu_dupa_congestie"] == pytest.approx(0.00375)
    assert pr.loc[("aimd", 0), "n_pasi"] == 9 and pr.loc[("aimd", 0), "congestii_la_1000_pasi"] == pytest.approx(2000 / 9)
    assert pr.loc[("aimd", 1), "n_congestii"] == 0 and np.isnan(pr.loc[("aimd", 1), "lr_mediu_congestie"])
    t = an.tabel_congestii(df).set_index("method")
    assert list(t.index) == ["aimd", "aimd_sigur", "constant", "plateau"]
    a = t.loc["aimd"]
    assert a["status"] == "ok" and a["n_rulari"] == 2 and a["n_cu_congestii"] == 1 and a["n_fara_congestii"] == 1
    assert a["n_congestii_medie"] == pytest.approx(1) and a["n_congestii_std"] == pytest.approx(math.sqrt(2))
    assert a["lr_mediu_congestie_medie"] == pytest.approx(0.01) and np.isnan(a["lr_mediu_congestie_std"])
    assert a["lr_mediu_dupa_congestie_medie"] == pytest.approx(0.00375)
    assert a["n_pasi_medie"] == 9 and a["n_pasi_std"] == 0
    assert a["congestii_la_1000_pasi_medie"] == pytest.approx(1000 / 9)
    assert a["congestii_la_1000_pasi_std"] == pytest.approx(math.sqrt(2) * 1000 / 9)
    s = t.loc["aimd_sigur"]
    assert s["status"] == "ok" and s["n_congestii_medie"] == 0 and s["n_congestii_std"] == 0
    assert s["n_fara_congestii"] == 2 and np.isnan(s["lr_mediu_congestie_medie"])
    c = t.loc["constant"]
    assert c["status"] == "n.a." and pd.isna(c["n_cu_congestii"]) and np.isnan(c["n_congestii_medie"])
    p = t.loc["plateau"]
    assert p["status"] == "ok" and p["n_congestii_medie"] == 1 and p["lr_mediu_congestie_medie"] == pytest.approx(0.01)
    assert p["lr_mediu_dupa_congestie_medie"] == pytest.approx(0.004)
    assert c["n_pasi_medie"] == 9 and np.isnan(c["congestii_la_1000_pasi_medie"])


def test_ordine_metode_variante_dupa_parinte_si_necunoscute_la_final():
    baza = ["aimd", "reno", "constant", "cosine"]
    # aimd_sigur dupa aimd; aimd-x dupa aimd (alfabetic intre variante); reno_v2 dupa reno; zeta, alfa la final
    # (alfabetic); 'aimdx' NU e varianta (fara separator) -> necunoscuta; cosine absent: cosine_w ii ia locul
    prez = ["zeta", "constant", "aimd_sigur", "reno_v2", "aimd", "alfa", "aimd-x", "reno", "aimdx", "cosine_w"]
    assert an.ordine_metode(prez, baza) == ["aimd", "aimd-x", "aimd_sigur", "reno", "reno_v2", "constant",
                                            "cosine_w", "aimdx", "alfa", "zeta"]
    assert an.parinte("aimd_sigur", baza) == "aimd" and an.parinte("aimdx", baza) is None
    # stiluri: varianta = culoarea parintelui, alta linie; necunoscuta = determinist
    assert an._stil("aimd_sigur") == (an._stil("aimd")[0], "-.", "D") and an._stil("aimd_sigur") != an._stil("aimd")
    assert an._stil("zeta") == an._stil("zeta") and an._stil("zeta")[1] == ":"


def test_ablatie_aimd_sigur_rand_propriu_peste_tot(tmp_path, monkeypatch):
    # aimd (0.9) si aimd_sigur (0.6) pe 2 lr0 x 2 seed-uri, referinta constant (0.5); reno (0.7).
    # Asteptat: randuri separate in toate tabelele, ordinea aimd, aimd_sigur, reno, constant;
    # in figuri cate o linie per metoda (legenda contine si aimd, si aimd_sigur)
    for s in range(2):
        for lr0 in (0.01, 0.1):
            for met, acc in (("aimd", 0.9), ("aimd_sigur", 0.6), ("reno", 0.7), ("constant", 0.5)):
                rulare(method=met, seed=s, lr0=lr0, val_acc=(0.4, acc + s / 100)).to_csv(
                    tmp_path / f"{met}_{lr0}_{s}.csv", index=False)
    etichete = []
    original = an._salveaza
    monkeypatch.setattr(an, "_salveaza", lambda fig, folder, nume: (
        etichete.append((nume, fig.axes[0].get_legend_handles_labels()[1])), original(fig, folder, nume)))
    out = tmp_path / "o"
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(out), "--eticheta", "x"])
    tab = out / "tabele"
    f = pd.read_csv(tab / "final_gridwide_x.csv")
    assert list(dict.fromkeys(f.method)) == ["aimd", "aimd_sigur", "reno", "constant"]
    assert f.groupby("method")["n_rulari"].sum().to_dict() == {"aimd": 4, "aimd_sigur": 4, "reno": 4, "constant": 4}
    fa = f.set_index(["method", "lr0"])
    assert fa.loc[("aimd", 0.01), "acc_medie"] == pytest.approx(0.905)
    assert fa.loc[("aimd_sigur", 0.01), "acc_medie"] == pytest.approx(0.605)
    for nume in ("divergente_x", "robustete_gridwide_x", "tta_gridwide_x", "tuned_lr0_final_x"):
        assert list(pd.read_csv(tab / f"{nume}.csv").method) == ["aimd", "aimd_sigur", "reno", "constant"], nume
    for nume in ("arie_x", "congestii_x", "tta_x"):
        assert list(dict.fromkeys(pd.read_csv(tab / f"{nume}.csv").method)) == \
            ["aimd", "aimd_sigur", "reno", "constant"], nume
    # F7: familia principala FARA varianta; aimd_sigur e in tabelele de ablatie (vs aimd, vs constant)
    for nume in ("teste_gridwide_x", "tuned_lr0_teste_x"):
        assert list(pd.read_csv(tab / f"{nume}.csv").method) == ["aimd", "reno"], nume
    for nume in ("ablatie_gridwide_x", "tuned_lr0_ablatie_x"):
        ab = pd.read_csv(tab / f"{nume}.csv")
        assert list(zip(ab.method, ab.referinta, ab.tip_comparatie)) == \
            [("aimd_sigur", "aimd", "vs parinte"), ("aimd_sigur", "constant", "vs referinta")], nume
    # congestii: toate rularile logheaza 0 -> metodele TCP (si varianta) 'ok' cu 0, baseline-ul 'n.a.'
    # (textul 'n.a.' ramane text la recitirea CSV-ului, nu devine NaN ca 'n/a')
    cg = pd.read_csv(tab / "congestii_x.csv")
    assert set(cg[cg.method == "constant"].status) == {"n.a."}
    assert set(cg[cg.method != "constant"].status) == {"ok"} and (cg[cg.method != "constant"].n_congestii_medie == 0).all()
    assert len(etichete) == 3          # sensibilitate + 2 x curbe
    for nume, lab in etichete:
        assert [x for x in lab if x in ("aimd", "aimd_sigur", "reno", "constant")] == \
            ["aimd", "aimd_sigur", "reno", "constant"], nume
    # --metode-tcp: alt nume de ablatie, tot dupa parinte; ordinea globala revine dupa main
    for f_ in tmp_path.glob("aimd_sigur_*.csv"):
        d = pd.read_csv(f_)
        d["method"] = "aimd_lrmax"
        d.to_csv(f_, index=False)
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(out), "--eticheta", "y",
             "--metode-tcp", "reno,aimd,aimd_lrmax"])
    assert list(pd.read_csv(tab / "divergente_y.csv").method) == ["reno", "aimd", "aimd_lrmax", "constant"]
    assert an.ORDINE_METODE == an.METODE_TCP + an.BASELINES


def test_tabele_de_teste_wilcoxon_primar_inaintea_t_testului(tmp_path):
    # ordinea coloanelor: w_stat, p_wilcoxon, metoda_wilcoxon, p_wilcoxon_holm, p_minim_posibil, apoi
    # t_stat, df_t, p_ttest, t_degenerat, p_ttest_holm; valorile neschimbate (aceeasi functie test_pereche)
    for s in range(3):
        rulare(method="constant", seed=s, val_acc=(0.3, 0.5)).to_csv(tmp_path / f"c{s}.csv", index=False)
        rulare(method="aimd", seed=s, val_acc=(0.3, 0.6 + s / 100)).to_csv(tmp_path / f"a{s}.csv", index=False)
    out = tmp_path / "o"
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(out), "--eticheta", "x"])
    w = ["w_stat", "p_wilcoxon", "metoda_wilcoxon", "p_wilcoxon_holm", "p_minim_posibil"]
    tt = ["t_stat", "df_t", "p_ttest", "t_degenerat", "p_ttest_holm"]
    for nume in ("teste_gridwide_x", "tuned_lr0_teste_x"):
        t = pd.read_csv(out / "tabele" / f"{nume}.csv")
        cols = list(t.columns)
        assert cols[cols.index("w_stat"):cols.index("w_stat") + 10] == w + tt, nume
        # dif 0.1, 0.11, 0.12, fara legaturi -> Wilcoxon exact p = 2/8 = 0.25
        assert t.loc[0, "p_wilcoxon"] == pytest.approx(0.25) and t.loc[0, "metoda_wilcoxon"] == "exact"
        assert "Wilcoxon signed-rank = test primar" in (out / "tabele" / f"{nume}.tex").read_text()


# ---------------------------------------------------------------- 10 dec, runda 2 (reviews/2026-12-10_stats.md)

def _d7_epoca0(tmp_path, seed, method="aimd_sigur"):
    # o singura linie: step 0, epoca 0, train_loss nan, val_* nan -> oprita D7 fara nicio epoca completa
    d = rulare(method=method, seed=seed, val_acc=(0.5,)).iloc[[0]].copy()
    scrie_csv(d, tmp_path / f"{method}_s{seed}.csv",
              {(0, "train_loss"): "nan", (0, "val_loss"): "nan", (0, "val_acc"): "nan"})


def test_d7_la_epoca_0_cere_epoci_si_cu_epoci_da_sansa(tmp_path):
    # F2 + F9: aimd_sigur, 3 seed-uri oprite la step 0; constant 4 epoci (0.3, 0.5, 0.7, 0.8).
    # Fara --epoci -> eroare (altfel E = 0: arie NaN, TTA cenzurat la 1, 'cea mai rapida').
    # Cu --epoci 4: arie aimd_sigur = (4 x 0.1) / 4 = 0.1 la fiecare seed; TTA neatins, cenzura 5.
    for s in range(3):
        _d7_epoca0(tmp_path, s)
        scrie_csv(rulare(method="constant", seed=s, val_acc=(0.3, 0.5, 0.7, 0.8)), tmp_path / f"c{s}.csv")
    assert an.valideaza_folder(tmp_path)[0] == []
    out = tmp_path / "o"
    with pytest.raises(SystemExit) as ex:
        an.main([str(tmp_path), "--referinta", "constant", "--out", str(out), "--eticheta", "x"])
    assert "--epoci" in str(ex.value.code) and "3 rulari oprite la loss nefinit (D7)" in str(ex.value.code)
    assert not out.exists()
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(out), "--eticheta", "x", "--epoci", "4"])
    ar = pd.read_csv(out / "tabele" / "arie_x.csv").set_index("method")
    assert ar.loc["aimd_sigur", "arie_medie"] == pytest.approx(0.1) and ar.loc["aimd_sigur", "n_completate_sansa"] == 3
    assert ar.loc["aimd_sigur", "n_fara_arie"] == 0
    tm = pd.read_csv(out / "tabele" / "tta_gridwide_x.csv").set_index("method")
    assert tm.loc["aimd_sigur", "n_atins"] == 0 and tm.loc["aimd_sigur", "epoca_medie_cenzurata"] == 5
    dv = pd.read_csv(out / "tabele" / "divergente_x.csv").set_index("method")
    assert dv.loc["aimd_sigur", "n_oprite_nefinit"] == 3 and dv.loc["aimd_sigur", "n_incomplete"] == 0


def test_f2_maxime_diferite_fara_epoci_e_eroare_toy_like_nu(tmp_path):
    # aimd 2 epoci, constant 3, fara --epoci -> eroare; acelasi numar de epoci -> ruleaza
    rulare(method="aimd", val_acc=(0.5, 0.9)).to_csv(tmp_path / "a.csv", index=False)
    rulare(method="constant", val_acc=(0.3, 0.5, 0.8)).to_csv(tmp_path / "c.csv", index=False)
    with pytest.raises(SystemExit) as ex:
        an.main([str(tmp_path), "--referinta", "constant", "--out", str(tmp_path / "o")])
    assert "maximul de epoci complete difera intre metode (aimd=2, constant=3)" in str(ex.value.code)
    an.main([str(tmp_path), "--referinta", "constant", "--out", str(tmp_path / "o"), "--epoci", "3"])


def test_taiata_divergenta_pe_acuratete_nu_e_completata_si_e_semnalata(capsys):
    # F1: 30 epoci planificate, taiata dupa 2: [0.15, 0.199] -> divergenta (0.199 <= 0.2), incompleta.
    # NU se completeaza cu sansa: arie = (0.15 + 0.199) / 2 = 0.1745 (runda 1 dadea (0.349 + 28 x 0.1) / 30 = 0.105);
    # [0.15, 0.201] -> nedivergenta: arie 0.1755 -> continuu (diferenta 0.001, nu 0.07)
    for va, div, arie in (((0.15, 0.199), True, 0.1745), ((0.15, 0.201), False, 0.1755)):
        df = rulare(val_acc=va)
        r = an.rulari(df, epoci_planificate=30)
        assert r.loc[0, "divergenta"] == div and r.loc[0, "incompleta"] and r.loc[0, "epoci_completate_sansa"] == 0
        assert r.loc[0, "taiata_divergenta_reluare"] == div
        assert an.aria_sub_curba(df, r=r).loc[0, "arie_medie"] == pytest.approx(arie)
        assert an.divergente(r).loc[0, "n_taiate_div_reluare"] == int(div)
    an.rulari(rulare(val_acc=(0.15, 0.199)), epoci_planificate=30)
    assert "RELUATI-LE" in capsys.readouterr().out


def test_d7_cu_val_acc_finit_pe_ultima_epoca_tta_neatins(tmp_path):
    # F4: aimd 3 epoci (0.75, 0.8, 0.95); ultimul rand: train_loss 'nan', val_loss 'nan', val_acc 0.95 (finit)
    # -> epoca 2 completa, divergenta (nefinit), nimic de completat; TTA: tinta 0.72 (constant 0.8) -> fara F4
    # ar fi atinsa la epoca 1; cu F4 neatins (prima atingere ramane 1). Aria: val_acc brut (0.75+0.8+0.95)/3
    scrie_csv(rulare(method="constant", seed=1, val_acc=(0.3, 0.5, 0.8)), tmp_path / "c.csv")
    scrie_csv(rulare(val_acc=(0.75, 0.8, 0.95)), tmp_path / "a.csv", {(8, "train_loss"): "nan", (8, "val_loss"): "nan"})
    df = an.incarca_tot(tmp_path)
    r = an.rulari(df, epoci_planificate=3)
    ra = r.set_index("method").loc["aimd"]
    assert ra["divergenta"] and ra["oprita_nefinit"] and ra["nr_epoci"] == 3 and ra["epoci_completate_sansa"] == 0
    pr = an.time_to_accuracy(df, r, prag=0.9)[0].set_index("method")
    assert not pr.loc["aimd", "atins"] and pr.loc["aimd", "epoca_cenzurata"] == 4
    assert pr.loc["aimd", "epoca_prima_atingere"] == 1
    ar = an.aria_sub_curba(df, r=r).set_index("method")
    assert ar.loc["aimd", "arie_medie"] == pytest.approx((0.75 + 0.8 + 0.95) / 3)


def test_validator_congestion_doar_0_sau_1(tmp_path):
    d = rulare()
    d.loc[3, "congestion"] = 2
    _scrie_digits(d, tmp_path / "a.csv")
    erori, _ = an.valideaza_csv(tmp_path / "a.csv")
    assert erori == [f"{tmp_path / 'a.csv'}: rand 5 (step=3), coloana congestion: trebuie sa fie 0 sau 1 "
                     "(PLAN.md, D3), nu '2'"]
    d = rulare().astype(object)
    d.loc[4, "congestion"] = ""
    _scrie_digits(d, tmp_path / "b.csv")
    erori, _ = an.valideaza_csv(tmp_path / "b.csv")
    assert len(erori) == 1 and "rand 6 (step=4), coloana congestion: celula goala" in erori[0]


def test_lr_inainte_de_scadere_pe_rulare_facuta_de_mana():
    # lr0 = 0.1; lr logat DUPA on_batch_end: congestii la step 0, 3, 6
    # lr:    0.05* 0.06 0.07 | 0.035* 0.045 0.055 | 0.0275* 0.0375 0.0475
    # inainte: step 0 -> lr0 = 0.1; step 3 -> 0.07; step 6 -> 0.055 -> medie 0.075
    # dupa: (0.05 + 0.035 + 0.0275) / 3 = 0.0375; n 3, n_pasi 9, 1000 * 3 / 9 = 333.33
    d = rulare(lr0=0.1)
    d["lr"] = [0.05, 0.06, 0.07, 0.035, 0.045, 0.055, 0.0275, 0.0375, 0.0475]
    d["congestion"] = [1, 0, 0, 1, 0, 0, 1, 0, 0]
    d = d.sample(frac=1, random_state=0)                # ordinea randurilor nu conteaza (se sorteaza dupa step)
    pr = an.congestii_per_rulare(d).loc[0]
    assert pr["lr_mediu_congestie"] == pytest.approx(0.075)
    assert pr["lr_mediu_dupa_congestie"] == pytest.approx(0.0375)
    assert pr["n_congestii"] == 3 and pr["n_pasi"] == 9 and pr["congestii_la_1000_pasi"] == pytest.approx(1000 / 3)


def test_familie_ablatie_separata_si_familia_principala_fara_variante():
    # 3 seed-uri, un lr0. Final: constant 0.5; aimd 0.80, 0.82, 0.84; aimd_sigur 0.70, 0.71, 0.75
    # principala: doar aimd vs constant (dif 0.30, 0.32, 0.34; exact p = 2/8 = 0.25); Holm m = 1 -> 0.25
    #   (cu aimd_sigur in familie ar fi fost m = 2 -> 0.5)
    # ablatie: aimd_sigur vs aimd (dif -0.10, -0.11, -0.09 -> p 0.25) si vs constant (0.20, 0.21, 0.25 -> 0.25);
    #   Holm in familia de 2: 2 x 0.25 = 0.5 la ambele
    df = df_din(*[rulare(method="constant", seed=s, val_acc=(0.4, 0.5)) for s in range(3)],
                *[rulare(method="aimd", seed=s, val_acc=(0.4, v)) for s, v in enumerate((0.80, 0.82, 0.84))],
                *[rulare(method="aimd_sigur", seed=s, val_acc=(0.4, v)) for s, v in enumerate((0.70, 0.71, 0.75))])
    r = an.rulari(df)
    t, _ = an.teste_statistice(r, "constant")
    assert list(t.method) == ["aimd"] and t.loc[0, "p_wilcoxon"] == pytest.approx(0.25)
    assert t.loc[0, "p_wilcoxon_holm"] == pytest.approx(0.25)
    ab, _ = an.teste_statistice(r, "constant", familie="ablatie")
    assert list(zip(ab.method.astype(str), ab.referinta, ab.tip_comparatie)) == \
        [("aimd_sigur", "aimd", "vs parinte"), ("aimd_sigur", "constant", "vs referinta")]
    assert ab["dif_medie"].tolist() == pytest.approx([-0.10, (0.20 + 0.21 + 0.25) / 3])
    assert ab["p_wilcoxon"].tolist() == pytest.approx([0.25, 0.25])
    assert ab["p_wilcoxon_holm"].tolist() == pytest.approx([0.5, 0.5])
    assert set(ab.metoda_wilcoxon) == {"exact"} and ab["p_minim_posibil"].tolist() == pytest.approx([0.25, 0.25])
    cols = list(ab.columns)
    assert cols.index("tip_comparatie") == cols.index("referinta") + 1 and cols.index("w_stat") < cols.index("t_stat")
    # referinta = parintele: o singura comparatie (vs parinte)
    ab2, _ = an.teste_statistice(r, "aimd", familie="ablatie")
    assert list(zip(ab2.method.astype(str), ab2.referinta)) == [("aimd_sigur", "aimd")]
    # tuned (perechi pe seed): aceleasi valori, un singur lr0
    abt, _ = an.teste_tuned_lr0(an.selectie_tuned_lr0(r), "constant", familie="ablatie")
    assert abt["p_wilcoxon_holm"].tolist() == pytest.approx([0.5, 0.5])
