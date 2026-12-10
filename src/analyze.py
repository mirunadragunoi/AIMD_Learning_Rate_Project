# analiza rezultatelor: CSV-uri (formatul din PLAN.md) -> tabele, figuri, teste statistice
#
# rulare:
#   python -m src.analyze <folder> [--referinta cosine] [--prag 0.9] [--marja 0.10]
#                                  [--nr-clase DATASET=K ...] [--out rezultate] [--eticheta toy]
#
# iesiri: <out>/tabele/*.csv + *.tex si <out>/figuri/*.pdf + *.png
# doua comparatii, separate si in numele fisierelor:
#   *_gridwide_*  = grid-wide (all lr0): toate rularile din grila, perechi (seed, lr0)
#   tuned_lr0_*   = tuned lr0 (selected on validation): per (metoda, seed) lr0 ales dupa val_acc finala
# toate definitiile metricilor sunt scrise si in DEFINITII (se afiseaza la rulare)

import argparse
import math
import os
import sys
import warnings
import zlib
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

# coloanele obligatorii, in ordinea din PLAN.md (decizia 3)
COLOANE = ["method", "dataset", "model", "seed", "lr0", "step", "epoch",
           "lr", "train_loss", "val_loss", "val_acc", "congestion"]

# cheia unei rulari
CHEIE = ["dataset", "model", "method", "lr0", "seed"]
# cheia unei configuratii (rularile ei difera doar prin seed)
CONFIG = ["dataset", "model", "method", "lr0"]
GRUP = ["dataset", "model"]

# numarul de clase per set de date -> nivelul sansei = 1 / nr_clase
# seturile noi se adauga aici sau din linia de comanda (--nr-clase cifar100=100)
NR_CLASE = {"digits": 10, "cifar10": 10, "tweet": 3, "imdb": 2}

# baseline-urile clasice (numele din PLAN.md; numele exacte din src/schedulers/baseline.py (P3) nu sunt
# inca verificate: fisierul nu exista). Folosite pt tinta de la time-to-accuracy; parametru --baselines
BASELINES = ["constant", "step", "cosine", "onecycle", "plateau"]
# metodele TCP cunoscute: src/schedulers/congestion.py:242-246 (aimd, mimd, aiad, reno, cubic) + vegas (PLAN)
# + ablatia "AIMD cu lr_max = lr_sigur" (docs/decizii.md, D8). "aimd_sigur" e un NUME PROVIZORIU (train.py
# nu exista inca); parametru --metode-tcp. Ablatia e o metoda separata: nu se uneste niciodata cu aimd.
ABLATIE_AIMD = "aimd_sigur"
METODE_TCP = ["aimd", ABLATIE_AIMD, "reno", "cubic", "mimd", "aiad", "vegas"]

# ordinea metodelor in tabele si culoarea fiecareia (culoarea urmeaza metoda, nu rangul)
# paleta: cele 8 nuante validate din ghidul de vizualizare; metodele TCP au linie plina,
# baseline-urile linie intrerupta + alt marker (codare compusa, ca sa nu depindem doar de culoare)
CULORI = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
STIL_METODA = {
    "aimd": (CULORI[0], "-", "o"), "reno": (CULORI[1], "-", "o"), "cubic": (CULORI[2], "-", "o"),
    "mimd": (CULORI[3], "-", "o"), "aiad": (CULORI[4], "-", "o"), "vegas": (CULORI[5], "-", "o"),
    "constant": (CULORI[6], "--", "s"), "cosine": (CULORI[7], "--", "s"), "step": (CULORI[0], "--", "^"),
    "onecycle": (CULORI[1], "--", "^"), "plateau": (CULORI[2], "--", "^"),
}
# o varianta (nume = parinte + separator + sufix, ex. aimd_sigur) ia culoarea parintelui cu linie '-.'
# si marker romb; o metoda fara stil si fara parinte ia un stil determinist din numele ei (crc32)
SEPARATORI_VARIANTA = "_-.+"
STIL_VARIANTA = ("-.", "D")
MARKERI_NECUNOSCUTE = ["x", "v", "P", "*", "h"]
# ordinea de baza = metodele TCP, apoi baseline-urile (in ordinea listelor); main o inlocuieste cu
# --metode-tcp si --baselines (seteaza_metode). Variantele vin imediat dupa parinte, restul la final.
ORDINE_METODE = METODE_TCP + BASELINES

# toleranta la comparatia cu pragul de divergenta (zgomot float32 ~1e-8; rezolutia unei acurateti
# pe N exemple e 1/N, deci 1e-6 nu muta nicio valoare reala cat timp N < 10^6)
TOL_ACC = 1e-6

# ---- valori implicite din revizia statistica 10 dec (reviews/2026-12-10_stats.md), DE CONFIRMAT de Alin;
# fiecare se schimba dintr-un singur loc:
# F1: ce rulari primesc sansa pe epocile planificate lipsa (arie, TTA): "d7" = doar rularile oprite la loss
#     nefinit (oprita_nefinit); "divergente" = toate rularile divergente (varianta din runda 1)
COMPLETARE_SANSA = "d7"
# F2: fara --epoci, o oprire D7 sau maxime de epoci complete diferite intre metode -> eroare (False = avertisment)
EPOCI_OBLIGATORII = True
# F4: orice rulare divergenta = 'neatins' la time-to-accuracy (False = TTA pe val_acc brut + completare)
TTA_DIVERGENT_NEATINS = True
# F7: familia Holm principala exclude variantele (parinte + separator + sufix, ex. aimd_sigur), testate separat
FAMILIE_FARA_VARIANTE = True

ETICHETA_GRID = "grid-wide (all lr0)"
ETICHETA_TUNED = "tuned lr0 (selected on validation)"

DEFINITII = """\
DEFINITII
- acuratete finala raportata: {metrica} la ultima epoca COMPLETA a rularii ({motiv}).
- conventia CSV (decizia lui Alin): gol = neevaluat la acel pas; nefinit real = 'nan'/'inf'/'-inf'
  scris literal; train_loss, lr, step, epoch niciodata goale. Fiecare CSV e verificat inainte de
  analiza (valideaza_csv); daca un fisier incalca conventia, programul se opreste cu lista erorilor.
- val_loss / val_acc / test_acc pot fi scrise DOAR pe ultimul rand al epocii; pe orice alt rand o
  valoare negoala (chiar si 'nan', ex. to_csv(na_rep='nan')) e eroare de format. Pe ultimul rand
  'nan' = valoare nefinita reala (conteaza la divergenta), gol = neevaluat.
- validatorul respinge si: step repetat in aceeasi rulare, epoca ce scade cand step-ul creste,
  epoci neconsecutive, rulari a caror prima epoca nu e 0 (epocile incep de la 0: TTA = epoca + 1),
  congestion gol sau diferit de 0/1.
- epoca completa = ultimul ei rand are val_acc scris. Doar ultima epoca a unei rulari poate lipsi
  (rulare taiata la mijlocul epocii -> incompleta, S1); orice alta epoca fara validare e eroare.
  EXCEPTIE (D7, oprire la primul loss nefinit): daca ULTIMUL rand al rularii are train_loss nan/inf
  si val_acc nan sau gol, epoca lui e epoca de oprire: NU e completa (val 'nan' acolo e marcaj, nu
  evaluare), rularea e oprita_nefinit, DIVERGENTA (criteriul nefinit) si NU incompleta.
- rulare divergenta (decizia lui Alin, 5 dec 2026): cel putin un criteriu adevarat:
    [nefinit]   train_loss nan/inf oriunde in rulare, sau val_loss nan/inf la final de epoca;
    [acc]       val_acc la ultima epoca completa <= sansa + marja + 1e-6 (sansa = 1/nr_clase,
                marja = {marja:g}; toleranta 1e-6 = zgomot float32, ex. 72/360 scris 0.20000000298);
    [acc_lipsa] val_acc scris 'nan' la ultima epoca completa.
  Criteriul vechi pe train_loss (>= factor * ln(nr_clase)) a fost scos: dadea doar alarme false.
  train_loss mediu pe ultima epoca apare doar informativ (loss_ultima_epoca, train_loss_final_medie).
  O rulare divergenta primeste acuratetea = sansa in mediile si minimele acuratetei FINALE (tabelul
  grid-wide, robustete la lr0, tuned lr0), in tinta de time-to-accuracy si la selectia tuned lr0.
  In time-to-accuracy per rulare o rulare divergenta e mereu 'neatins'. In aria sub curba se
  foloseste val_acc brut pe epocile complete, plus sansa pe epocile planificate lipsa DOAR la
  rularile oprite D7 (vezi mai jos).
  Coloana n_div spune cate rulari au fost inlocuite asa. Nicio rulare nu e scoasa.
- rulare incompleta: are o epoca fara validare (taiata, ex. timeout) sau mai putine epoci complete
  decat {epoci_txt}. Se evalueaza la ultima epoca completa, se numara (n_incomplete) si NU devine
  divergenta din acest motiv (daca are loss nefinit e si divergenta). O rulare oprita la loss nefinit
  (D7, ultimul rand cu train_loss nan/inf) e divergenta si NU se numara la n_incomplete; o rulare
  taiata cu train_loss FINIT pe ultimul rand ramane incompleta. O rulare taiata (incompleta) si
  divergenta fara oprire D7 (ex. divergenta doar pe acuratete dupa 2 epoci din 30) NU primeste sansa
  pe epocile lipsa; e semnalata (taiata_divergenta_reluare, n_taiate_div_reluare): de RELUAT.
  Implicitul (maximul de epoci complete per (dataset, model, metoda)) NU vede o metoda taiata la
  aceeasi epoca in toate rularile; de aceea, fara --epoci, o oprire D7 sau maxime diferite intre
  metode in acelasi (dataset, model) opresc programul cu eroare (dati --epoci N sau METODA=N, numarul
  PLANIFICAT de epoci). Censura TTA e per metoda, deci mediile cenzurate sunt comparabile doar daca
  metodele au acelasi buget.
- time-to-accuracy: prima epoca (numarata de la 1) de la care val_acc ramane >= tinta pana la
  ultima epoca completa (inceputul ultimei serii de epoci peste tinta). Daca val_acc < tinta la
  ultima epoca -> 'neatins' (NaN + atins=False), numarat in n_neatins.
  tinta = prag x max peste configuratiile baseline ({baselines}) (metoda, lr0) ale mediei pe
  seed-uri a val_acc finale (divergent -> sansa), pe acelasi (dataset, model); prag = {prag:g}.
  test_acc NU se foloseste niciodata pt tinta.
  Per metoda: epoca_medie_atinse e conditionata pe rularile care ating tinta (favorizeaza metodele
  care esueaza des); de aceea se raporteaza si frac_atins si epoca_medie/mediana_cenzurata, cu
  neatins = E+1 (E = {epoci_txt}; margine inferioara, nu depinde de selectie).
  ORICE rulare divergenta (inclusiv una care a terminat toate epocile, sau oprita D7) e 'neatins',
  ca la acuratetea finala (divergent -> sansa); epoca_prima_atingere ramane cea bruta.
- aria sub curba: media val_acc pe epocile COMPLETE ale rularii (o epoca taiata nu intra; val_acc
  nefinit pe o epoca completa -> sansa). Rulare oprita D7 cu mai putine epoci complete decat cele
  planificate: fiecare epoca planificata de dupa ultima epoca completa primeste sansa, deci media e
  pe E epoci (acelasi buget ca epoci_planificate) si o metoda instabila nu e favorizata de faptul ca
  s-a oprit devreme (n_completate_sansa). Orice alta rulare (incompleta nedivergenta, taiata si
  divergenta pe acuratete): doar epocile complete. O rulare divergenta care a terminat toate epocile
  (ex. divergenta pe acuratete la final, sau loss nefinit si antrenare continuata) are aria pe val_acc
  BRUT, necorectata (spre deosebire de acuratetea finala si TTA).
- congestii (cerut de P4), per rulare: n_pasi = nr. de randuri logate; n_congestii = suma coloanei
  congestion; congestii_la_1000_pasi = 1000 x n_congestii / n_pasi; lr_mediu_congestie = media lr-ului
  INAINTE de scadere la pasii cu congestion = 1 = lr de pe randul ANTERIOR al rularii (lr0 la primul
  rand). Presupune ca lr e logat DUPA pasul schedulerului, ca in src/experiment_digits.py:142,145
  (on_batch_end, apoi get_lr()); de confirmat pt train.py. lr_mediu_dupa_congestie_medie = lr de pe
  randul cu congestia (dupa scadere), secundar. Randul de oprire D7 intra si el. NaN daca rularea nu
  are congestii. Apoi medie +- std (ddof=1) pe seed-uri per (dataset, model, metoda, lr0); mediile de
  lr sunt doar peste cele n_cu_congestii rulari care au congestii (n_fara_congestii = cate lipsesc).
  O metoda care nu e TCP ({metode_tcp}) si nu are niciun rand cu congestion = 1 apare cu status n.a.
- robustete la lr0 [grid-wide]: pt fiecare metoda, media pe seed-uri la fiecare lr0, apoi media si
  minimul acestor valori peste grila de lr0.
- comparatie {grid}: Wilcoxon signed-rank = test PRIMAR; t-test pereche = test SECUNDAR (raportat
  dupa Wilcoxon in tabele). Metoda vs referinta ({referinta}), pe perechi (seed, lr0) comune, bilateral.
- Wilcoxon: zerourile se scot. Fara legaturi intre |diferentele| nenule si n_nenule <= 50 -> p
  EXACT (distributia celor 2^n semne), metoda_wilcoxon = 'exact'. Cu legaturi (sau n > 50) ->
  aproximarea normala, metoda_wilcoxon = 'approx': p e APROXIMATIV si la n mic poate iesi sub
  minimul exact. p_minim_posibil = cel mai mic p exact posibil fara legaturi (2/2^n).
- comparatie {tuned}: pt fiecare (metoda, seed), lr0 = argmax val_acc finala (divergent -> sansa,
  valori rotunjite la 9 zecimale; la egalitate se alege lr0 cel MAI MIC). Daca toate lr0 ale unui
  seed diverg, toate sunt la egalitate (sansa) -> se alege lr0 minim si se raporteaza sansa.
  Se raporteaza {metrica} a rularii alese, medie +- std (ddof=1) pe seed-uri. Test pereche vs
  {referinta} pe seed-uri (Wilcoxon primar, t-test pereche secundar), bilateral. Cu n = 3 seed-uri puterea e
  foarte mica: Wilcoxon exact nu poate cobori sub p = 0.25.
- t-test: pe diferentele brute; daca std(dif) < 1e-6 (diferente constante) t e nedefinit
  (t_degenerat=True, p NaN; p = 1 daca toate diferentele sunt 0).
- Holm: familia principala = metodele comparate cu referinta in acelasi (dataset, model), FARA
  variante (nume parinte + separator + sufix, cu parintele prezent, ex. aimd_sigur), separat pt t-test
  si pt Wilcoxon si separat pt {grid} si {tuned}. Marimea familiei e fixa: un p lipsa/nedefinit se
  numara ca p = 1.
- ablatii (familie separata): fiecare varianta vs parintele ei si vs referinta ({referinta}), acelasi
  format (Wilcoxon primar), Holm doar in aceasta familie, per (dataset, model), {grid} si {tuned}
  (tabelele ablatie_gridwide_* si tuned_lr0_ablatie_*). La {tuned} cu 3 seed-uri p >= 0.25.
- valorile implicite de mai sus pt completarea cu sansa (doar D7), --epoci obligatoriu, TTA divergent
  = neatins si familia Holm fara variante vin din revizia statistica din 10 dec; confirmate de P1 (10 dec)
  (constantele COMPLETARE_SANSA, EPOCI_OBLIGATORII, TTA_DIVERGENT_NEATINS, FAMILIE_FARA_VARIANTE).
- metode: TCP = {metode_tcp}; baseline = {baselines}. Fiecare nume de metoda din CSV e o metoda
  separata (rand propriu in toate tabelele, linie proprie in figuri); o varianta (ex. ablatia
  aimd_sigur = AIMD cu lr_max = lr_sigur) apare imediat dupa parintele ei, nu e unita cu el.{nota_val}"""

# note pt legendele LaTeX (deja escapate)
NOTA_DIV = (r"Rulari divergente $\to$ sansa (1/nr. clase) in acuratetea finala (medii, minime, selectie tuned); "
            r"divergent: val\_acc $\le$ sansa + marja + $10^{-6}$ sau loss nan/inf.")
NOTA_TUNED = (r"lr0 = argmax val\_acc finala per (metoda, seed); egalitate $\to$ lr0 minim; toate divergente "
              r"$\to$ lr0 minim, raportat sansa.")
NOTA_HOLM = ("Holm peste metode per (dataset, model), separat pt t si Wilcoxon; familie fixa (p lipsa = 1); "
             "variantele (ex. aimd\\_sigur) nu fac parte din familie, sunt testate separat (ablatie).")
NOTA_ABLATIE = ("Familie Holm separata: toate comparatiile variantelor din (dataset, model), separat pt t si "
                "Wilcoxon; coloana referinta = metoda comparata, tip\\_comparatie = vs parinte / vs referinta.")
NOTA_TESTE = ("Wilcoxon signed-rank = test primar (coloanele w\\_stat ... p\\_minim\\_posibil); "
              "t-test pereche = test secundar (coloanele t\\_stat ... p\\_ttest\\_holm).")
NOTA_ARIE = (r"Media val\_acc pe epocile complete; val\_acc nefinit $\to$ sansa. Rulari oprite la loss nefinit "
             r"(D7) cu mai putine epoci complete decat cele planificate: sansa pe fiecare epoca planificata lipsa "
             r"(n\_completate\_sansa); celelalte rulari (inclusiv taiate si divergente, de reluat): doar epocile "
             r"complete; rulari divergente complete: val\_acc brut.")
NOTA_CONGESTII = (r"n\_congestii = suma coloanei congestion pe rulare; congestii\_la\_1000\_pasi = 1000 $\times$ "
                  r"n\_congestii / n\_pasi; lr\_mediu\_congestie = media lr-ului INAINTE de scadere (lr de pe randul "
                  r"anterior; presupune lr logat dupa pasul schedulerului, ca in experiment\_digits.py, de confirmat "
                  r"pt train.py), doar peste cele n\_cu\_congestii rulari care au congestii (n\_fara\_congestii "
                  r"lipsesc din medie); lr\_mediu\_dupa\_congestie\_medie = lr dupa scadere (secundar). "
                  r"Metodele non-TCP fara congestii: n.a.")


# ---------------------------------------------------------------- incarcare

# conventia CSV (decizia lui Alin, 5 dec 2026; e ce scrie deja src/experiment_digits.py):
# - celula goala = neevaluat la acest pas (val_loss / val_acc / test_acc pe randurile care nu sunt
#   finalul epocii);
# - o valoare nefinita reala se scrie literal nan / inf / -inf;
# - train_loss, lr, step, epoch nu sunt niciodata goale; step unic in rulare, epoch nedescrescator in
#   step si fara goluri (0, 1, 3 e eroare); epocile incep de la 0 (1..3 e eroare);
# - val_loss / val_acc / test_acc pot fi negoale DOAR pe ultimul rand al epocii: acolo 'nan' = nefinit
#   real (conteaza la divergenta), gol = neevaluat (epoca taiata -> rulare incompleta, S1). Pe orice
#   alt rand trebuie sa fie goale; chiar si 'nan' acolo e eroare (respinge to_csv(na_rep='nan')).
NUMERICE = ["seed", "lr0", "step", "epoch", "lr", "train_loss", "val_loss", "val_acc", "congestion"]
INTREGI = ["seed", "step", "epoch", "congestion"]
NICIODATA_GOALE = ["train_loss", "lr", "step", "epoch"]


class EroareValidare(ValueError):
    pass


def _e_numar(t):
    try:
        float(t)
        return True
    except ValueError:
        return False


def valideaza_csv(cale):
    """Verifica un CSV fata de conventie. Intoarce (erori, avertismente), liste de texte cu
    fisier / rand (linia din fisier, antetul = linia 1) / step / coloana / ce e gresit.

    - train_loss, lr, step, epoch goale -> eroare;
    - text neparsabil intr-o coloana numerica (sau ne-intreg in seed/step/epoch/congestion) -> eroare;
    - val_acc si val_loss trebuie sa fie amandoua goale sau amandoua scrise -> altfel eroare;
    - ultimul rand (dupa step) al fiecarei epoci trebuie sa aiba val_acc. EXCEPTIE: ultima epoca a
      unei rulari (cea mai mare valoare de epoch) poate sa nu aiba validare: asa se recunoaste o
      rulare TAIATA la mijlocul epocii (S1: incompleta, evaluata la ultima epoca completa). Orice
      alta epoca fara validare pe ultimul rand -> eroare.
    - step repetat in aceeasi rulare, sau epoca care scade cand step-ul creste -> eroare (G1);
    - epoci neconsecutive (ex. 0, 1, 3) -> eroare (G3);
    - cea mai mica epoca a unei rulari diferita de 0 (ex. 1..3 sau 3..4) -> eroare (R1);
    - val_loss / val_acc / test_acc NEGOALE (inclusiv 'nan') pe un rand care nu e ultimul al epocii ->
      eroare (decizia lui Alin: acolo doar gol = neevaluat; un fisier scris cu to_csv(na_rep='nan')
      e respins). Pe ultimul rand al epocii 'nan' = valoare nefinita reala (conteaza la divergenta),
      iar gol = neevaluat (epoca si rularea sunt incomplete, S1).
    - congestion goala sau diferita de 0/1 -> eroare (PLAN.md: 0/1);
    - D7 (oprire la primul loss nefinit): ultimul rand al rularii are train_loss 'nan'/'inf' si val_* (si
      test_acc) 'nan' sau goale. E acceptat fara regula speciala: e ultimul rand al ultimei epoci, unde
      ambele forme sunt permise; interpretarea (divergenta, nu incompleta) e in epoci() / rulari()."""
    nume = str(cale)
    erori, avert = [], []
    try:
        t = pd.read_csv(cale, dtype=str, keep_default_na=False)
    except Exception as ex:          # fisier corupt / gol
        return [f"{nume}: nu se poate citi ({ex})"], avert
    lipsa = [c for c in COLOANE if c not in t.columns]
    if lipsa:
        return erori, [f"{nume}: nu are coloanele din PLAN.md {lipsa} -> sarit (nu e log de rulare)"]
    numerice = NUMERICE + (["test_acc"] if "test_acc" in t.columns else [])
    t = t.apply(lambda c: c.str.strip())

    def loc(i):
        return f"{nume}: rand {i + 2} (step={t.at[i, 'step'] or '?'})"

    for c in NICIODATA_GOALE:
        for i in t.index[t[c] == ""]:
            erori.append(f"{loc(i)}, coloana {c}: celula goala (conventia: {c} nu e niciodata gol; "
                         "un NaN real se scrie 'nan')")
    for c in numerice:
        for i in t.index[(t[c] != "") & ~t[c].map(_e_numar)]:
            erori.append(f"{loc(i)}, coloana {c}: text neparsabil '{t.at[i, c]}'")
    for c in INTREGI:
        ok = (t[c] != "") & t[c].map(_e_numar)
        for i in t.index[ok]:
            v = float(t.at[i, c])
            if not (math.isfinite(v) and v == int(v)):
                erori.append(f"{loc(i)}, coloana {c}: trebuie sa fie intreg, nu '{t.at[i, c]}'")
            elif c == "congestion" and v not in (0, 1):
                erori.append(f"{loc(i)}, coloana congestion: trebuie sa fie 0 sau 1 (PLAN.md, D3), nu '{t.at[i, c]}'")
    for i in t.index[t["congestion"] == ""]:
        erori.append(f"{loc(i)}, coloana congestion: celula goala (trebuie sa fie 0 sau 1)")
    for i in t.index[(t["val_acc"] == "") != (t["val_loss"] == "")]:
        erori.append(f"{loc(i)}, coloanele val_loss/val_acc: una e goala si cealalta nu "
                     f"(val_loss='{t.at[i, 'val_loss']}', val_acc='{t.at[i, 'val_acc']}')")
    if erori:                        # restul verificarilor au nevoie de step/epoch valide
        return erori, avert
    num = t.assign(**{c: pd.to_numeric(t[c]) for c in ["step", "epoch"]}).assign(_rand=t.index)
    for cheie, r in num.groupby([c for c in CHEIE if c in num.columns], sort=False):
        r = r.sort_values("step", kind="stable")
        # G1: un step repetat (ex. rulare reluata si adaugata in acelasi fisier) sau o epoca care scade
        # cand step-ul creste -> eroare; altfel s-ar amesteca doua incercari
        dubluri = r[r["step"].duplicated(keep=False)]
        for _, rr in dubluri.iterrows():
            erori.append(f"{loc(rr['_rand'])}, coloana step: step {rr['step']} apare de mai multe ori in "
                         "aceeasi rulare (rulare reluata/adaugata in acelasi fisier?)")
        scade = r[r["epoch"].diff() < 0]
        for _, rr in scade.iterrows():
            erori.append(f"{loc(rr['_rand'])}, coloana epoch: epoca {rr['epoch']} e mai mica decat epoca "
                         "randului cu step-ul anterior (epoca trebuie sa nu scada cand step-ul creste)")
        # G3: epocile trebuie sa fie consecutive (0, 1, 3 -> eroare)
        ep_unice = np.sort(r["epoch"].unique())
        lipsa_ep = sorted(set(range(int(ep_unice[0]), int(ep_unice[-1]) + 1)) - set(ep_unice.tolist()))
        if lipsa_ep:
            erori.append(f"{nume}: coloana epoch: epoci lipsa {lipsa_ep} intre {int(ep_unice[0])} si "
                         f"{int(ep_unice[-1])} (epocile trebuie sa fie consecutive)")
        # R1: epocile incep de la 0 (TTA = eticheta epocii + 1, neatins = planificat + 1; o rulare
        # numerotata de la 1 ar da TTA decalat cu 1, iar un log fara primele epoci ar trece neobservat)
        if int(ep_unice[0]) != 0:
            erori.append(f"{nume}: coloana epoch: cea mai mica epoca e {int(ep_unice[0])}, nu 0 "
                         "(epocile incep de la 0)")
        if len(dubluri) or len(scade) or lipsa_ep or int(ep_unice[0]) != 0:
            continue                 # 'ultimul rand al epocii' nu mai e bine definit
        ultima_epoca = r["epoch"].max()
        capete = r.groupby("epoch").tail(1)
        for _, rr in capete.iterrows():
            if rr["val_acc"] == "" and rr["epoch"] != ultima_epoca:
                erori.append(f"{loc(rr['_rand'])}, coloana val_acc: epoca {rr['epoch']} nu are validare "
                             "pe ultimul rand (doar ultima epoca a unei rulari taiate poate lipsi)")
        interior = r[~r.index.isin(capete.index)]
        for c in ["val_loss", "val_acc"] + (["test_acc"] if "test_acc" in r.columns else []):
            for _, rr in interior[interior[c] != ""].iterrows():
                erori.append(f"{loc(rr['_rand'])}, coloana {c}: valoare '{rr[c]}' pe un rand care nu e "
                             f"ultimul al epocii {rr['epoch']} (conventia: gol = neevaluat; nici 'nan' nu e "
                             "permis aici, ex. to_csv(na_rep='nan'))")
    return erori, avert


def valideaza_folder(folder):
    """Valideaza toate CSV-urile din folder (recursiv). Intoarce (erori, avertismente, nr_fisiere)."""
    fisiere = sorted(Path(folder).rglob("*.csv"))
    erori, avert = [], []
    for f in fisiere:
        e, a = valideaza_csv(f)
        erori += e
        avert += a
    return erori, avert, len(fisiere)


def incarca_tot(folder):
    """Toate CSV-urile din folder (recursiv) intr-un singur DataFrame, DUPA validare (valideaza_csv).
    Daca vreun fisier incalca conventia -> EroareValidare cu TOATE problemele din TOATE fisierele.

    metoda / lr0 / seed se iau din coloane, nu din numele fisierelor. Fisierele fara cele 12
    coloane sunt sarite cu mesaj. Coloane in plus (test_acc, timp_epoca...) sunt pastrate.
    Citire simpla: 'nan'/'inf' -> nefinit, gol -> neevaluat (NaN). Coloana 'evaluat' = celula val_acc
    nu e goala (ca un 'nan' scris explicit sa ramana diferit de un gol)."""
    fisiere = sorted(Path(folder).rglob("*.csv"))
    if not fisiere:
        raise FileNotFoundError(f"niciun CSV in {folder}")
    erori, avert, _ = valideaza_folder(folder)
    for a in avert:
        print("[atentie]", a)
    if erori:
        fis = sorted({e.split(":")[0] for e in erori})
        raise EroareValidare(f"{len(erori)} erori de format in {len(fis)} fisiere "
                             f"({', '.join(fis)}):\n" + "\n".join(erori))
    bucati = []
    for f in fisiere:
        d = pd.read_csv(f)
        if [c for c in COLOANE if c not in d.columns]:
            continue                                     # deja raportat de validator
        d["fisier"] = str(f)
        d["evaluat"] = (pd.read_csv(f, usecols=["val_acc"], dtype=str, keep_default_na=False)["val_acc"]
                        .str.strip() != "").to_numpy()
        bucati.append(d)
    if not bucati:
        raise ValueError(f"niciun CSV din {folder} nu are coloanele din PLAN.md: {COLOANE}")
    df = pd.concat(bucati, ignore_index=True)

    for c in ["lr0", "lr", "train_loss", "val_loss", "val_acc"] + (["test_acc"] if "test_acc" in df else []):
        df[c] = pd.to_numeric(df[c], errors="raise")
    for c in INTREGI:
        df[c] = pd.to_numeric(df[c], errors="raise").astype(int)
    for c in ["method", "dataset", "model"]:
        df[c] = df[c].astype(str)

    # aceeasi rulare in doua fisiere -> eroare (altfel s-ar numara de doua ori)
    per_rulare = df.groupby(CHEIE)["fisier"].nunique()
    dubluri = per_rulare[per_rulare > 1]
    if len(dubluri):
        raise ValueError("aceleasi rulari apar in mai multe fisiere:\n" + dubluri.to_string())
    return df


def nr_clase(dataset, extra=None):
    tabel = {**NR_CLASE, **(extra or {})}
    if dataset not in tabel:
        raise ValueError(f"nu stiu cate clase are '{dataset}'; adauga --nr-clase {dataset}=K")
    return tabel[dataset]


def epoci(df):
    """Un rand per (rulare, epoca). Validarea se ia de pe ULTIMUL rand (dupa step) al epocii (validatorul
    garanteaza ca celelalte randuri au val_* goale); epoca e
    completa daca acel rand e evaluat (celula val_acc nu e goala; in memorie: val_acc nu e NaN).
    O epoca taiata (validatorul o permite doar ca ultima epoca) are completa=False si val_* NaN.
    D7: daca ULTIMUL rand al rularii are train_loss nefinit si val_acc nefinit/gol, epoca lui e epoca de
    oprire (oprire=True): completa=False chiar daca val_acc e scris 'nan' (marcaj, nu evaluare). Un
    val_acc finit pe acel rand e o evaluare reala -> epoca ramane completa (oprire=True totusi).
    test_acc = ultima valoare din epoca."""
    df = df.sort_values(CHEIE + ["step"], kind="stable")
    evaluat = df["evaluat"] if "evaluat" in df else df["val_acc"].notna()
    g = df.groupby(CHEIE + ["epoch"], sort=True)
    ep = pd.DataFrame({"train_loss_medie": g["train_loss"].mean(),
                       "congestii": g["congestion"].sum(), "lr_final": g["lr"].last()})
    if "test_acc" in df:
        ep["test_acc"] = g["test_acc"].last()
    capat = df.assign(_evaluat=evaluat.to_numpy()).groupby(CHEIE + ["epoch"]).tail(1).set_index(CHEIE + ["epoch"])
    ep = ep.join(capat[["val_loss", "val_acc", "_evaluat"]], how="left").rename(columns={"_evaluat": "completa"})
    # D7: ultimul rand al rularii cu train_loss nefinit
    ultim = df.groupby(CHEIE).tail(1).set_index(CHEIE + ["epoch"])
    oprit = ultim.index[~np.isfinite(ultim["train_loss"].to_numpy(dtype=float))]
    ep["oprire"] = ep.index.isin(oprit)
    marcaj = ep["oprire"] & ~np.isfinite(ep["val_acc"].to_numpy(dtype=float))
    ep.loc[marcaj, "completa"] = False
    ep.loc[~ep["completa"], ["val_loss", "val_acc"]] = np.nan
    return ep.reset_index()


def metrica_finala(df):
    """('test_acc', motiv) daca exista coloana test_acc cu valori, altfel ('val_acc', motiv)."""
    if "test_acc" in df.columns and df["test_acc"].notna().any():
        return "test_acc", "coloana test_acc exista in CSV-uri"
    return "val_acc", "nu exista coloana test_acc; ATENTIE: verificati pe ce split e calculat val_acc"


def epoci_planificate_per_rulare(r, spec=None):
    """Numarul planificat de epoci pt fiecare rulare (Series aliniat cu r).
    spec: None | int (toate metodele) | dict {metoda: N, None: N_implicit}. Pt metodele fara valoare
    data: maximul de epoci complete din acelasi (dataset, model, metoda) (implicit documentat)."""
    implicit = r.groupby(GRUP + ["method"])["nr_epoci"].transform("max")
    if spec is None:
        return implicit
    if isinstance(spec, int):
        return pd.Series(spec, index=r.index)
    toate = spec.get(None)
    return pd.Series([spec.get(m, toate) for m in r["method"]], index=r.index).fillna(implicit).astype(int)


def rulari(df, marja=0.10, extra_clase=None, epoci_planificate=None):
    """Un rand per rulare: acuratetea finala, criteriile de divergenta si acuratetea folosita.

    Rularea se evalueaza la ultima epoca COMPLETA. Divergenta = train_loss nefinit (nan/inf) oriunde,
    sau val_loss nefinit pe un rand evaluat (final de epoca), SAU val_acc finala <= sansa + marja +
    TOL_ACC, SAU val_acc 'nan' pe ultima epoca completa (acc_lipsa). Conventia CSV e verificata de
    valideaza_csv inainte (train_loss nu e niciodata gol, deci orice NaN in train_loss e nefinit real).
    Incompleta = ultima epoca taiata (fara validare) sau mai putine epoci complete decat epocile
    planificate ale METODEI (epoci_planificate_per_rulare). Incompleta NU inseamna divergenta.
    oprita_nefinit (D7) = ultimul rand al rularii are train_loss nefinit -> divergenta, NU incompleta.
    epoci_completate_sansa = epocile planificate lipsa, completate cu sansa in aria sub curba si in TTA,
    doar la rularile oprite D7 (COMPLETARE_SANSA). taiata_divergenta_reluare = incompleta, divergenta si
    necompletata (de reluat). loss_ultima_epoca e doar informativ."""
    metrica, _ = metrica_finala(df)
    ep = epoci(df)
    nef_tr = df.groupby(CHEIE)["train_loss"].apply(lambda s: bool((~np.isfinite(s)).any()))
    epc = ep[ep.completa]
    nef_val = epc.groupby(CHEIE)["val_loss"].apply(lambda s: bool((~np.isfinite(s)).any()))
    nefinit = nef_tr | nef_val.reindex(nef_tr.index, fill_value=False)
    randuri = []
    for cheie, e_tot in ep.groupby(CHEIE, sort=True):
        e_tot = e_tot.sort_values("epoch")
        e = e_tot[e_tot.completa]
        k = nr_clase(cheie[0], extra_clase)
        sansa = 1.0 / k
        if len(e):
            ultima = e.iloc[-1]
            val_fin = float(ultima["val_acc"])
            acc = float(ultima["test_acc"]) if metrica == "test_acc" else val_fin
            loss_ult = float(ultima["train_loss_medie"])
        else:
            val_fin = acc = loss_ult = float("nan")
        crit_nefinit = bool(nefinit.loc[cheie])
        # val_acc scrisa explicit nan la o epoca completa (o epoca fara validare nu se numara aici)
        crit_lipsa = len(e) > 0 and not math.isfinite(val_fin)
        # toleranta TOL_ACC: val_acc vine din float32 (ex. 72/360 se scrie 0.20000000298) si altfel
        # o acuratete exact la prag ar scapa din cauza zgomotului de reprezentare
        crit_acc = math.isfinite(val_fin) and val_fin <= sansa + marja + TOL_ACC
        criterii = [n for n, v in [("nefinit", crit_nefinit), ("acc", crit_acc),
                                   ("acc_lipsa", crit_lipsa)] if v]
        divergenta = bool(criterii)
        randuri.append(dict(zip(CHEIE, cheie), nr_epoci=len(e), n_epoci_fara_val=len(e_tot) - len(e),
                            oprita_nefinit=bool(e_tot["oprire"].any()),
                            ultima_epoca_completa=int(e["epoch"].iloc[-1]) if len(e) else np.nan,
                            val_acc_finala=val_fin, acc_finala=acc, metrica=metrica, sansa=sansa,
                            loss_ultima_epoca=loss_ult,
                            divergenta=divergenta, criterii="+".join(criterii) if criterii else "-",
                            val_acc_c=sansa if divergenta else val_fin,
                            acc=sansa if divergenta else acc))
    r = pd.DataFrame(randuri)
    r["epoci_planificate"] = epoci_planificate_per_rulare(r, epoci_planificate).to_numpy()
    if epoci_planificate is None:
        # G4: implicitul (maximul per metoda) nu vede o metoda taiata la aceeasi epoca in toate rularile
        maxime = r.groupby(GRUP + ["method"])["nr_epoci"].max()
        for (d, m), mx in maxime.groupby(level=[0, 1]):
            if mx.nunique() > 1:
                print(f"[ATENTIE] ({d}, {m}): numarul maxim de epoci complete difera intre metode ("
                      + ", ".join(f"{k[2]}={v}" for k, v in mx.items()) + "). Fara --epoci, fiecare metoda e "
                      "comparata cu propriul maxim: o metoda taiata la aceeasi epoca in toate rularile NU apare "
                      "ca incompleta. Dati --epoci N (sau METODA=N).")
    # D7: o rulare oprita la loss nefinit e divergenta (criteriul nefinit), NU incompleta
    r["incompleta"] = ((r["nr_epoci"] < r["epoci_planificate"]) | (r["n_epoci_fara_val"] > 0)) & ~r["oprita_nefinit"]
    # epocile planificate lipsa care primesc sansa in aria sub curba / TTA (F1: implicit doar rularile D7)
    completez = r["oprita_nefinit"] if COMPLETARE_SANSA == "d7" else r["divergenta"]
    r["epoci_completate_sansa"] = np.where(completez,
                                           (r["epoci_planificate"] - r["nr_epoci"]).clip(lower=0), 0).astype(int)
    # F1: rulare taiata (incompleta, fara oprire D7) si divergenta (ex. doar pe acuratete): NU se completeaza
    # cu sansa (ar fi discontinuu: 0.199 vs 0.201 la epoca 2 muta aria cu ~0.07); se semnaleaza -> de reluat
    r["taiata_divergenta_reluare"] = r["incompleta"] & r["divergenta"] & (r["epoci_completate_sansa"] == 0)
    peste = r[r.nr_epoci > r.epoci_planificate]
    if len(peste):
        print("[atentie] rulari cu mai multe epoci complete decat cele planificate:\n"
              + peste[CHEIE + ["nr_epoci", "epoci_planificate"]].to_string(index=False))
    if r["incompleta"].any():
        print("[atentie] rulari INCOMPLETE (epoca fara validare sau mai putine epoci complete; evaluate la"
              " ultima epoca completa, raman in tabele, n_incomplete):\n"
              + r[r.incompleta][CHEIE + ["nr_epoci", "n_epoci_fara_val"]].to_string(index=False))
    if r["oprita_nefinit"].any():
        print("[atentie] rulari OPRITE la loss nefinit (D7: ultimul rand cu train_loss nan/inf): DIVERGENTE, "
              "NU incomplete; epocile planificate lipsa -> sansa in arie si TTA:\n"
              + r[r.oprita_nefinit][CHEIE + ["nr_epoci", "epoci_planificate", "criterii"]].to_string(index=False))
    if r["taiata_divergenta_reluare"].any():
        print("[ATENTIE] rulari TAIATE si DIVERGENTE fara oprire D7 (ex. divergente doar pe acuratete la ultima "
              "epoca completa): NU sunt completate cu sansa in arie/TTA; acuratetea finala = sansa. "
              "RELUATI-LE (taiata_divergenta_reluare):\n"
              + r[r.taiata_divergenta_reluare][CHEIE + ["nr_epoci", "epoci_planificate", "val_acc_finala",
                                                         "criterii"]].to_string(index=False))
    lipsa = r[~r.divergenta & r.acc.isna()]
    if len(lipsa):
        print(f"[atentie] {len(lipsa)} rulari nedivergente fara {metrica} final -> NaN in medii:\n"
              + lipsa[CHEIE].to_string(index=False))
    return r


# ---------------------------------------------------------------- tabele

def seteaza_metode(metode_tcp=None, baselines=None):
    """Ordinea de baza a metodelor (TCP, apoi baseline, in ordinea listelor). Apelat din main cu
    --metode-tcp / --baselines; intoarce ordinea veche (ca main sa o poata reface)."""
    global ORDINE_METODE
    vechi = ORDINE_METODE
    tcp = METODE_TCP if metode_tcp is None else list(metode_tcp)
    bl = BASELINES if baselines is None else list(baselines)
    ORDINE_METODE = list(dict.fromkeys(list(tcp) + list(bl)))
    return vechi


def parinte(metoda, candidati):
    """Cel mai lung nume din candidati de forma metoda = parinte + separator + sufix (ex. aimd_sigur ->
    aimd), sau None. Separatori: SEPARATORI_VARIANTA."""
    gasite = [c for c in candidati if c != metoda and len(metoda) > len(c) + 1
              and metoda.startswith(c) and metoda[len(c)] in SEPARATORI_VARIANTA]
    return max(gasite, key=len) if gasite else None


def ordine_metode(prezente, ordine_baza=None):
    """Ordinea metodelor prezente: radacinile in ordinea de baza (ORDINE_METODE), apoi cele necunoscute
    fara parinte (alfabetic); fiecare varianta imediat dupa parintele ei (variantele aceluiasi parinte
    alfabetic). Un parinte absent din date tot fixeaza locul variantelor lui. Determinista."""
    baza = list(ORDINE_METODE if ordine_baza is None else ordine_baza)
    prezente = sorted(set(map(str, prezente)))
    toate = list(dict.fromkeys(baza + prezente))
    copii = {m: [] for m in toate}
    radacini = []
    for m in toate:
        p = parinte(m, toate)
        (copii[p] if p is not None else radacini).append(m)
    radacini = [m for m in baza if m in radacini] + sorted(m for m in radacini if m not in baza)
    out = []

    def emite(m):
        if m in prezente:
            out.append(m)
        for c in sorted(copii[m]):
            emite(c)
    for m in radacini:
        emite(m)
    return out


def _ordine(df, col="method"):
    return pd.Categorical(df[col].astype(str), categories=ordine_metode(df[col]), ordered=True)


def _medie_std(g, col):
    n = g[col].count()
    std = g[col].std(ddof=1)
    return g[col].mean(), std.where(n >= 2)


def _are_criteriu(s, nume):
    return s.map(lambda c: nume in c.split("+")).sum()


def tabel_final(r):
    """[grid-wide] Acuratetea finala medie +- std (pe seed-uri) per (dataset, model, metoda, lr0).
    train_loss_final_medie = media pe seed-uri a train_loss mediu pe ultima epoca (doar informativ)."""
    g = r.groupby(CONFIG, sort=False)
    medie, std = _medie_std(g, "acc")
    t = pd.DataFrame({"n_rulari": g.size(), "n_div": g["divergenta"].sum().astype(int),
                      "n_incomplete": g["incompleta"].sum().astype(int),
                      "acc_medie": medie, "acc_std": std,
                      "train_loss_final_medie": g["loss_ultima_epoca"].mean()}).reset_index()
    t["method"] = _ordine(t)
    return t.sort_values(GRUP + ["method", "lr0"]).reset_index(drop=True)


def divergente(r):
    """Cate rulari divergente / incomplete are fiecare metoda si ce criteriu le-a prins."""
    t = r.groupby(GRUP + ["method"]).agg(
        n_rulari=("divergenta", "size"), n_div=("divergenta", "sum"),
        n_nefinit=("criterii", lambda s: _are_criteriu(s, "nefinit")),
        n_acc=("criterii", lambda s: _are_criteriu(s, "acc")),
        n_acc_lipsa=("criterii", lambda s: _are_criteriu(s, "acc_lipsa")),
        n_incomplete=("incompleta", "sum"), n_oprite_nefinit=("oprita_nefinit", "sum"),
        n_taiate_div_reluare=("taiata_divergenta_reluare", "sum")).reset_index()
    for c in ("n_div", "n_nefinit", "n_acc", "n_acc_lipsa", "n_incomplete", "n_oprite_nefinit", "n_taiate_div_reluare"):
        t[c] = t[c].astype(int)
    t["method"] = _ordine(t)
    return t.sort_values(GRUP + ["method"]).reset_index(drop=True)


def robustete_lr0(r):
    """Per metoda: media si minimul (peste grila de lr0) ale acuratetei medii pe seed-uri."""
    per_lr0 = r.groupby(CONFIG)["acc"].mean().reset_index()
    randuri = []
    for (d, m, met), e in per_lr0.groupby(GRUP + ["method"]):
        i = e["acc"].idxmin()
        sub = r[(r.dataset == d) & (r.model == m) & (r.method == met)]
        randuri.append(dict(dataset=d, model=m, method=met, n_lr0=len(e),
                            acc_medie_grila=e["acc"].mean(), acc_minima=e.loc[i, "acc"],
                            lr0_cel_mai_slab=e.loc[i, "lr0"], n_div=int(sub["divergenta"].sum()),
                            n_rulari=len(sub)))
    t = pd.DataFrame(randuri)
    t["method"] = _ordine(t)
    return t.sort_values(GRUP + ["method"]).reset_index(drop=True)


def metode_necunoscute(r, baselines=None, metode_tcp=None):
    """Metodele din date care nu sunt nici baseline (lista data), nici metode TCP (lista data), nici
    variante ale unei metode TCP (parinte + separator + sufix, ex. aimd_sigur). O astfel de metoda nu
    intra in tinta de time-to-accuracy chiar daca e un baseline cu alt nume."""
    baselines = BASELINES if baselines is None else list(baselines)
    tcp = METODE_TCP if metode_tcp is None else list(metode_tcp)
    rest = set(r["method"].astype(str)) - set(baselines) - set(tcp)
    return sorted(m for m in rest if parinte(m, tcp) is None)


def tinta_tta(r, prag, baselines=None):
    """Tinta de time-to-accuracy per (dataset, model):
    prag x max peste configuratiile baseline (metoda, lr0) ale mediei pe seed-uri a val_acc finale
    (divergent -> sansa). Se foloseste DOAR val_acc, niciodata test_acc."""
    baselines = BASELINES if baselines is None else list(baselines)
    medii = r[r.method.isin(baselines)].groupby(CONFIG).agg(
        val_acc=("val_acc_c", "mean"), n_seeds=("seed", "nunique")).reset_index()
    tinte = {}
    for (d, m), e in r.groupby(GRUP):
        b = medii[(medii.dataset == d) & (medii.model == m)]
        if b.empty:
            print(f"[atentie] ({d}, {m}): niciun baseline din {baselines} -> sar peste time-to-accuracy")
            continue
        best = b.loc[b["val_acc"].idxmax()]
        tinte[(d, m)] = dict(tinta=prag * best["val_acc"], prag=prag, baseline=best["method"],
                             lr0=best["lr0"], acc_baseline=best["val_acc"], n_seeds=int(best["n_seeds"]))
    return tinte


def epoca_stabila(epoci_, val_acc, tinta):
    """(epoca de la 1 de la care val_acc ramane >= tinta pana la final, prima epoca >= tinta).
    (NaN, ...) daca la ultima epoca val_acc < tinta sau NaN. Epocile se dau sortate."""
    epoci_ = np.asarray(epoci_)
    ok = np.asarray(val_acc, dtype=float) >= tinta          # NaN -> False
    prima = int(epoci_[np.argmax(ok)]) + 1 if ok.any() else np.nan
    if len(ok) == 0 or not ok[-1]:
        return np.nan, prima
    sub = np.where(~ok)[0]
    start = sub[-1] + 1 if len(sub) else 0
    return int(epoci_[start]) + 1, prima


def time_to_accuracy(df, r, prag=0.9, baselines=None):
    """Per rulare: epoca de la care val_acc ramane >= tinta pana la final (vezi epoca_stabila), pe
    epocile COMPLETE + epocile planificate lipsa ale rularilor oprite D7 cu val_acc = sansa
    (epoci_completate). F4 (TTA_DIVERGENT_NEATINS): ORICE rulare divergenta e neatinsa (epoca NaN,
    atins=False), oricate epoci ar fi terminat, ca la acuratetea finala (divergent -> sansa);
    epoca_prima_atingere ramane cea bruta. Rularile care nu termina peste tinta (inclusiv fara nicio
    epoca completa): epoca NaN, atins=False (numarate, nu scoase).
    epoca_cenzurata = epoca, sau E+1 daca neatins, cu E = epocile planificate ale METODEI rularii
    (r['epoci_planificate']: --epoci, altfel maximul din (dataset, model, metoda)). E o margine
    inferioara a timpului real, dar nu depinde de care rulari au atins tinta (S3).
    Intoarce (per_rulare, per_configuratie, per_metoda, tinte)."""
    tinte = tinta_tta(r, prag, baselines)
    # epocile complete + sansa pe epocile planificate lipsa ale rularilor oprite D7
    ep = epoci_completate(epoci(df), r)
    pe_rulare = {k: e.sort_values("epoch") for k, e in ep.groupby(CHEIE, sort=True)}
    randuri = []
    for _, rr in r.sort_values(CHEIE).iterrows():
        cheie = tuple(rr[c] for c in CHEIE)
        if cheie[:2] not in tinte:
            continue
        tinta = tinte[cheie[:2]]["tinta"]
        e = pe_rulare.get(cheie)
        if e is None:
            epoca, prima = np.nan, np.nan
        else:
            epoca, prima = epoca_stabila(e["epoch"].to_numpy(), e["val_acc"].to_numpy(), tinta)
        if TTA_DIVERGENT_NEATINS and bool(rr["divergenta"]):
            epoca = np.nan                       # F4: divergent -> neatins (ca acc -> sansa)
        cenz = int(rr["epoci_planificate"]) + 1
        randuri.append(dict(zip(CHEIE, cheie), tinta=tinta, atins=not np.isnan(epoca), epoca=epoca,
                            epoca_cenzurata=cenz if np.isnan(epoca) else epoca, valoare_cenzura=cenz,
                            epoca_prima_atingere=prima))
    per_rulare = pd.DataFrame(randuri)
    if per_rulare.empty:
        return per_rulare, per_rulare, per_rulare, tinte

    def agrega(chei):
        g = per_rulare.groupby(chei, sort=False)
        medie, std = _medie_std(g, "epoca")
        n_atins = g["atins"].sum().astype(int)
        t = pd.DataFrame({"n_rulari": g.size(), "n_atins": n_atins, "n_neatins": g.size() - n_atins,
                          "frac_atins": n_atins / g.size(),
                          "epoca_medie_atinse": medie, "epoca_std_atinse": std,
                          "epoca_medie_cenzurata": g["epoca_cenzurata"].mean(),
                          "epoca_mediana_cenzurata": g["epoca_cenzurata"].median(),
                          "valoare_cenzura": g["valoare_cenzura"].max()}).reset_index()
        t["method"] = _ordine(t)
        return t.sort_values(chei).reset_index(drop=True)

    return per_rulare, agrega(CONFIG), agrega(GRUP + ["method"]), tinte


def epoci_completate(ep, r):
    """Epocile COMPLETE din ep (iesirea lui epoci) + epocile planificate lipsa ale rularilor oprite (D7)
    (r['epoci_completate_sansa'] > 0, vezi COMPLETARE_SANSA), cu val_acc = sansa si completata_sansa=True. Epocile adaugate
    continua numerotarea dupa ultima epoca completa (0 daca rularea nu are niciuna)."""
    ep = ep[ep.completa].assign(completata_sansa=False)
    adaug = []
    for _, rr in r[r["epoci_completate_sansa"] > 0].iterrows():
        start = 0 if pd.isna(rr["ultima_epoca_completa"]) else int(rr["ultima_epoca_completa"]) + 1
        for k in range(int(rr["epoci_completate_sansa"])):
            adaug.append({**{c: rr[c] for c in CHEIE}, "epoch": start + k, "val_acc": float(rr["sansa"]),
                          "completa": False, "completata_sansa": True})
    if adaug:
        ep = pd.concat([ep, pd.DataFrame(adaug)], ignore_index=True)
    return ep.sort_values(CHEIE + ["epoch"], kind="stable").reset_index(drop=True)


def aria_sub_curba(df, extra_clase=None, r=None, marja=0.10, epoci_planificate=None):
    """Per rulare: media val_acc pe epocile COMPLETE (val_acc nefinit pe o epoca completa -> sansa; o
    epoca taiata nu intra). Rularile oprite la NaN/inf (D7, oprita_nefinit) cu mai putine epoci complete
    decat cele planificate primesc sansa pe fiecare epoca planificata lipsa (epoci_completate;
    COMPLETARE_SANSA). Apoi medie +- std (ddof=1)
    pe seed-uri per configuratie. r = iesirea lui rulari (calculata aici daca lipseste).
    O rulare fara nicio epoca completa si nedivergenta are arie NaN (numarata in n_fara_arie)."""
    if r is None:
        r = rulari(df, marja, extra_clase, epoci_planificate)
    ep = epoci_completate(epoci(df), r)
    sansa = r.set_index(CHEIE)["sansa"]
    ep["sansa"] = sansa.reindex(pd.MultiIndex.from_frame(ep[CHEIE])).to_numpy()
    ep["val_acc_c"] = ep["val_acc"].where(np.isfinite(ep["val_acc"].astype(float)), ep["sansa"])
    arie = ep.groupby(CHEIE)["val_acc_c"].mean()
    per_rulare = r[CHEIE + ["divergenta", "incompleta", "epoci_completate_sansa"]].copy()
    per_rulare["arie"] = arie.reindex(pd.MultiIndex.from_frame(per_rulare[CHEIE])).to_numpy()
    g = per_rulare.groupby(CONFIG, sort=False)
    medie, std = _medie_std(g, "arie")
    t = pd.DataFrame({"n_rulari": g.size(), "n_div": g["divergenta"].sum().astype(int),
                      "n_incomplete": g["incompleta"].sum().astype(int),
                      "n_completate_sansa": (g["epoci_completate_sansa"].apply(lambda s: int((s > 0).sum()))),
                      "n_fara_arie": g["arie"].apply(lambda s: int(s.isna().sum())),
                      "arie_medie": medie, "arie_std": std}).reset_index()
    t["method"] = _ordine(t)
    return t.sort_values(GRUP + ["method", "lr0"]).reset_index(drop=True)


def congestii_per_rulare(df):
    """Per rulare (toate randurile, inclusiv o epoca taiata si randul de oprire D7):
    n_pasi = numarul de randuri (pasi logati); n_congestii = suma coloanei congestion;
    congestii_la_1000_pasi = 1000 * n_congestii / n_pasi;
    lr_mediu_congestie = media lr-ului INAINTE de scadere pe pasii cu congestion == 1 = lr-ul randului
    anterior din aceeasi rulare (lr0 pt primul rand). Presupune ca lr e logat DUPA pasul schedulerului
    (ca in src/experiment_digits.py:142,145: on_batch_end, apoi get_lr()); de confirmat pt train.py.
    lr_mediu_dupa_congestie = media lr de pe randul cu congestion == 1 (dupa scadere; secundar).
    NaN daca rularea nu are congestii."""
    d = df.sort_values(CHEIE + ["step"], kind="stable")
    inainte = d.groupby(CHEIE, sort=False)["lr"].shift(1).fillna(d["lr0"])
    c1 = d["congestion"] == 1
    d = d.assign(_lr_inainte=inainte.where(c1), _lr_dupa=d["lr"].where(c1))
    g = d.groupby(CHEIE, sort=True)
    t = pd.DataFrame({"n_pasi": g.size(), "n_congestii": g["congestion"].sum().astype(int),
                      "lr_mediu_congestie": g["_lr_inainte"].mean(),
                      "lr_mediu_dupa_congestie": g["_lr_dupa"].mean()}).reset_index()
    t["congestii_la_1000_pasi"] = 1000.0 * t["n_congestii"] / t["n_pasi"]
    return t


def tabel_congestii(df, metode_tcp=None):
    """Per (dataset, model, metoda, lr0): medie +- std (ddof=1) pe seed-uri a n_pasi, n_congestii,
    congestii_la_1000_pasi si lr_mediu_congestie (lr inainte de scadere; vezi congestii_per_rulare), plus
    media lr_mediu_dupa_congestie (secundar). Mediile de lr sunt doar peste rularile cu congestii
    (n_cu_congestii); n_fara_congestii spune cate rulari lipsesc din ele. O metoda care nu e TCP
    (metode_tcp sau varianta a uneia) si nu are niciun rand cu congestion == 1 in (dataset, model) ->
    status "n.a.", valori de congestie NaN (n_pasi ramane)."""
    tcp = METODE_TCP if metode_tcp is None else list(metode_tcp)
    pr = congestii_per_rulare(df)
    are = pr.groupby(GRUP + ["method"])["n_congestii"].transform("sum") > 0
    e_tcp = pr["method"].map(lambda m: m in tcp or parinte(m, tcp) is not None)
    pr["status"] = np.where(e_tcp | are, "ok", "n.a.")
    g = pr.groupby(CONFIG, sort=False)
    m_p, s_p = _medie_std(g, "n_pasi")
    m_n, s_n = _medie_std(g, "n_congestii")
    m_r, s_r = _medie_std(g, "congestii_la_1000_pasi")
    m_lr, s_lr = _medie_std(g, "lr_mediu_congestie")
    n_cu = g["n_congestii"].apply(lambda s: int((s > 0).sum()))
    t = pd.DataFrame({"status": g["status"].first(), "n_rulari": g.size(), "n_cu_congestii": n_cu,
                      "n_fara_congestii": g.size() - n_cu,
                      "n_pasi_medie": m_p, "n_pasi_std": s_p,
                      "n_congestii_medie": m_n, "n_congestii_std": s_n,
                      "congestii_la_1000_pasi_medie": m_r, "congestii_la_1000_pasi_std": s_r,
                      "lr_mediu_congestie_medie": m_lr, "lr_mediu_congestie_std": s_lr,
                      "lr_mediu_dupa_congestie_medie": g["lr_mediu_dupa_congestie"].mean()}).reset_index()
    na = t["status"] == "n.a."
    for c in ("n_cu_congestii", "n_fara_congestii"):
        t[c] = t[c].astype("Int64")
        t.loc[na, c] = pd.NA
    t.loc[na, ["n_congestii_medie", "n_congestii_std", "congestii_la_1000_pasi_medie", "congestii_la_1000_pasi_std",
               "lr_mediu_congestie_medie", "lr_mediu_congestie_std", "lr_mediu_dupa_congestie_medie"]] = np.nan
    t["method"] = _ordine(t)
    return t.sort_values(GRUP + ["method", "lr0"]).reset_index(drop=True)


# ---------------------------------------------------------------- teste statistice

def holm(p):
    """Corectia Holm-Bonferroni cu familie FIXA: m = numarul total de comparatii planificate.
    Un p NaN (test imposibil / nedefinit) se numara in familie ca p = 1 (deci nu micsoreaza m si nu
    scade p-urile corectate ale celorlalte metode), dar ramane NaN in iesire."""
    p = np.asarray(p, dtype=float)
    pp = np.where(np.isfinite(p), p, 1.0)
    m = len(p)
    out = np.full_like(p, np.nan)
    if m == 0:
        return out
    curent = 0.0
    for i, idx in enumerate(np.argsort(pp, kind="stable")):
        curent = max(curent, min(1.0, (m - i) * pp[idx]))
        out[idx] = curent
    out[~np.isfinite(p)] = np.nan
    return out


def p_minim_wilcoxon(n):
    """Cel mai mic p bilateral exact posibil pt Wilcoxon cu n diferente nenule."""
    return min(1.0, 2.0 / 2 ** n) if n > 0 else 1.0


WILCOXON_EXACT_MAX = 50


def wilcoxon_exact(dif):
    """Wilcoxon signed-rank bilateral EXACT (zerourile scoase, rang-uri medii la legaturi).

    Distributia lui W+ sub H0 (fiecare semn +/- cu prob. 1/2, independent) se obtine exact, numarand
    toate cele 2^n combinatii de semne prin programare dinamica pe sume (rang-urile medii sunt multipli
    de 1/2, deci lucrez cu 2*rang intregi). p = P(|W+ - T/2| >= |w+ - T/2|), T = suma rang-urilor;
    distributia e simetrica, deci e acelasi lucru cu 2 * min(coada stanga, coada dreapta) fara legaturi.
    Intoarce (W = min(W+, W-), p, n_nenule)."""
    dif = np.asarray(dif, dtype=float)
    nz = dif[dif != 0]
    n = len(nz)
    if n == 0:
        return 0.0, 1.0, 0
    r2 = np.rint(2 * stats.rankdata(np.abs(nz))).astype(int)     # 2 x rang (intregi)
    tot = int(r2.sum())
    cnt = np.zeros(tot + 1, dtype=float)
    cnt[0] = 1.0
    for v in r2:                 # fiecare rang (v >= 2): semn - (suma ramane) sau + (suma creste cu v)
        nou = cnt.copy()
        nou[v:] += cnt[:-v]
        cnt = nou
    s_obs = int(r2[nz > 0].sum())
    sume = np.arange(tot + 1)
    p = cnt[np.abs(2 * sume - tot) >= abs(2 * s_obs - tot)].sum() / 2.0 ** n
    w_plus = s_obs / 2
    return float(min(w_plus, tot / 2 - w_plus)), float(min(1.0, p)), n


def test_pereche(x, ref):
    """Test pereche x vs ref (Series cu acelasi tip de index): t-test pereche + Wilcoxon, bilateral.
    Perechile cu NaN pe oricare parte sunt excluse si numarate (n_excluse_nan).
    t se calculeaza pe diferentele BRUTE (nerotunjite). Rotunjirea la 9 zecimale se foloseste doar
    pt zerouri/legaturi la Wilcoxon. Wilcoxon: zerourile se scot; fara legaturi si <= 50 diferente
    nenule -> distributia exacta (wilcoxon_exact), metoda_wilcoxon='exact'; altfel aproximarea normala
    a scipy, metoda_wilcoxon='approx' + mesaj (p aproximativ, poate iesi sub p_minim_posibil). Daca std(dif, ddof=1) < TOL_ACC (diferente constante, inclusiv
    zgomot float32), t e nedefinit: t_stat = NaN, p_ttest = NaN (sau 1 daca toate dif = 0),
    t_degenerat = True; nu se produce un p artificial de mic.
    Intoarce (dict cu rezultate, lista de mesaje)."""
    comune = x.index.intersection(ref.index)
    xs = x.loc[comune].to_numpy(dtype=float)
    rs = ref.loc[comune].to_numpy(dtype=float)
    ok = np.isfinite(xs) & np.isfinite(rs)
    dif_brut = xs[ok] - rs[ok]
    # rotunjit doar pt zerouri/legaturi (altfel depind de ultima zecimala dupa parsarea CSV-ului)
    dif = np.round(dif_brut, 9)
    n = len(dif)
    nenule = int(np.sum(dif != 0))
    rand = dict(n_perechi=n, n_excluse_nan=int((~ok).sum()), n_nenule=nenule,
                dif_medie=dif_brut.mean() if n else np.nan,
                dif_mediana=np.median(dif_brut) if n else np.nan,
                castiga=int(np.sum(dif > 0)), pierde=int(np.sum(dif < 0)), egal=int(np.sum(dif == 0)),
                t_stat=np.nan, df_t=n - 1 if n >= 2 else np.nan, p_ttest=np.nan, t_degenerat=False,
                w_stat=np.nan, p_wilcoxon=np.nan, metoda_wilcoxon="-",
                p_minim_posibil=p_minim_wilcoxon(nenule))
    mesaje = []
    if n < 2:
        mesaje.append(f"{n} perechi -> fara teste")
        return rand, mesaje
    if nenule == 0:
        rand.update(w_stat=0.0, p_wilcoxon=1.0, metoda_wilcoxon="toate egale")
    else:
        # zerourile se scot (zero_method='wilcox'); exact doar daca NU exista legaturi intre |dif| nenule
        nz = np.abs(dif[dif != 0])
        legaturi = len(np.unique(nz)) < len(nz)
        if nenule <= WILCOXON_EXACT_MAX and not legaturi:
            w, pw, _ = wilcoxon_exact(dif)
            rand.update(w_stat=w, p_wilcoxon=pw, metoda_wilcoxon="exact")
        else:
            w = stats.wilcoxon(dif, zero_method="wilcox", method="approx")
            rand.update(w_stat=float(w.statistic), p_wilcoxon=float(w.pvalue), metoda_wilcoxon="approx")
            motiv = "legaturi intre diferente" if legaturi else f"> {WILCOXON_EXACT_MAX} diferente nenule"
            mesaje.append(f"Wilcoxon APROXIMAT (normal; {motiv}): p = {w.pvalue:.3g}"
                          + (f", sub minimul exact posibil {rand['p_minim_posibil']:.3g}"
                             if w.pvalue < rand["p_minim_posibil"] else ""))
    if np.std(dif_brut, ddof=1) < TOL_ACC:
        rand["t_degenerat"] = True
        if nenule == 0:
            rand["p_ttest"] = 1.0
            mesaje.append("toate diferentele 0 -> t nedefinit, p_ttest = 1")
        else:
            mesaje.append(f"diferente constante ({rand['dif_medie']:.4g} la toate perechile, std < "
                          f"{TOL_ACC:g}) -> t nedefinit, fara p_ttest (numarat ca p = 1 in Holm)")
    else:
        t = stats.ttest_1samp(dif_brut, 0.0)
        rand.update(t_stat=float(t.statistic), p_ttest=float(t.pvalue))
    if rand["p_minim_posibil"] > 0.05:
        mesaje.append(f"doar {nenule} diferente nenule -> Wilcoxon nu poate da p < "
                      f"{rand['p_minim_posibil']:.3g}; p exact < 0.05 imposibil; p aproximativ (legaturi) nu e interpretabil")
    return rand, mesaje


def variante(metode):
    """{varianta: parinte} pt metodele din lista care au parintele (parinte + separator + sufix) tot in lista."""
    metode = list(metode)
    return {v: p for v in metode if (p := parinte(v, metode)) is not None}


def _compara(r, referinta, chei_pereche, col, familie="principala"):
    """Teste pereche pe perechile chei_pereche, per (dataset, model), Holm in fiecare familie.
    familie='principala': fiecare metoda vs referinta, FARA variante (FAMILIE_FARA_VARIANTE; o varianta =
      nume parinte + separator + sufix cu parintele prezent in acelasi (dataset, model), ex. aimd_sigur).
    familie='ablatie': fiecare varianta vs parintele ei si vs referinta (daca referinta nu e chiar parintele),
      Holm doar in aceasta familie separata. Coloana 'referinta' = metoda cu care se compara."""
    rezultate, mesaje = [], []
    for (d, m), e in r.groupby(GRUP):
        metode = sorted(set(e.method))
        if referinta not in metode:
            raise ValueError(f"metoda de referinta '{referinta}' lipseste pt ({d}, {m}); "
                             f"metode disponibile: {', '.join(metode)}")
        var = variante(metode)
        if familie == "principala":
            perechi = [(met, referinta, None) for met in metode
                       if met != referinta and not (FAMILIE_FARA_VARIANTE and met in var)]
        else:
            perechi = []
            for v in ordine_metode(var):
                perechi.append((v, var[v], "vs parinte"))
                if referinta not in (v, var[v]):
                    perechi.append((v, referinta, "vs referinta"))
        bloc = []
        for met, comp, tip in perechi:
            x = e[e.method == met].set_index(chei_pereche)[col]
            y = e[e.method == comp].set_index(chei_pereche)[col]
            rand, msg = test_pereche(x, y)
            mesaje += [f"({d}, {m}) {met} vs {comp}: {txt}" if tip else f"({d}, {m}) {met}: {txt}" for txt in msg]
            bloc.append(dict(dataset=d, model=m, method=met, referinta=comp,
                             **({"tip_comparatie": tip} if tip else {}), **rand))
        if bloc:
            b = pd.DataFrame(bloc)
            b["p_ttest_holm"] = holm(b["p_ttest"])
            b["p_wilcoxon_holm"] = holm(b["p_wilcoxon"])
            rezultate.append(b)
    t = pd.concat(rezultate, ignore_index=True) if rezultate else pd.DataFrame()
    if not t.empty:
        t["method"] = _ordine(t)
        t = t.sort_values(GRUP + ["method"], kind="stable").reset_index(drop=True)
        t = t[[c for c in COLOANE_TESTE if c in t] + [c for c in t if c not in COLOANE_TESTE]]
    return t, mesaje


# ordinea coloanelor in tabelele de teste: Wilcoxon (PRIMAR) inaintea t-testului (SECUNDAR)
COLOANE_TESTE = ["dataset", "model", "method", "referinta", "tip_comparatie", "n_perechi", "n_excluse_nan",
                 "n_nenule", "dif_medie", "dif_mediana", "castiga", "pierde", "egal",
                 "w_stat", "p_wilcoxon", "metoda_wilcoxon", "p_wilcoxon_holm", "p_minim_posibil",
                 "t_stat", "df_t", "p_ttest", "t_degenerat", "p_ttest_holm"]


def teste_statistice(r, referinta="cosine", familie="principala"):
    """[grid-wide (all lr0)] Teste pe perechi (seed, lr0), per (dataset, model); familie: vezi _compara.
    Ridica ValueError daca referinta lipseste dintr-un (dataset, model)."""
    return _compara(r, referinta, ["seed", "lr0"], "acc", familie)


def selectie_tuned_lr0(r):
    """[tuned lr0 (selected on validation)] Per (dataset, model, metoda, seed): rularea cu cea mai
    mare val_acc finala (divergent -> sansa; rotunjit la 9 zecimale). La egalitate: lr0 cel mai mic.
    acc_raportata = acuratetea finala raportata a rularii alese (test_acc daca exista, altfel val_acc;
    divergent -> sansa), cu coloana 'metrica' care spune care."""
    randuri = []
    for cheie, e in r.groupby(GRUP + ["method", "seed"], sort=True):
        cand = e.assign(_v=np.round(e["val_acc_c"].astype(float), 9)).dropna(subset=["_v"])
        if cand.empty:
            continue
        vmax = cand["_v"].max()
        la_max = cand[cand["_v"] == vmax].sort_values("lr0")
        ales = la_max.iloc[0]
        randuri.append(dict(zip(GRUP + ["method", "seed"], cheie), n_lr0_candidati=len(e),
                            n_lr0_la_egalitate=len(la_max), lr0_ales=ales["lr0"],
                            val_acc_selectie=ales["val_acc_c"], metrica=ales["metrica"],
                            acc_raportata=ales["acc"], divergenta=bool(ales["divergenta"])))
    t = pd.DataFrame(randuri)
    if not t.empty:
        t["method"] = _ordine(t)
        t = t.sort_values(GRUP + ["method", "seed"]).reset_index(drop=True)
        t.insert(0, "comparatie", ETICHETA_TUNED)
    return t


def tabel_tuned_lr0(sel):
    """[tuned lr0 (selected on validation)] medie +- std (ddof=1) pe seed-uri a acc_raportata."""
    g = sel.groupby(GRUP + ["method"], sort=False, observed=True)
    medie, std = _medie_std(g, "acc_raportata")
    t = pd.DataFrame({"comparatie": ETICHETA_TUNED, "metrica": g["metrica"].first(),
                      "n_seeds": g.size(), "acc_medie": medie, "acc_std": std,
                      "n_div_alese": g["divergenta"].sum().astype(int),
                      "lr0_alese": g.apply(lambda e: ", ".join(f"s{s}:{l:g}" for s, l in
                                                            zip(e["seed"], e["lr0_ales"])),
                                           include_groups=False)}).reset_index()
    t["method"] = _ordine(t)
    return t.sort_values(GRUP + ["method"]).reset_index(drop=True)


def teste_tuned_lr0(sel, referinta="cosine", familie="principala"):
    """[tuned lr0 (selected on validation)] teste pe seed-uri (perechi dupa seed); familie: vezi _compara."""
    t, mesaje = _compara(sel.assign(method=sel["method"].astype(str)), referinta, ["seed"],
                         "acc_raportata", familie)
    if not t.empty:
        t.insert(0, "comparatie", ETICHETA_TUNED)
        t.insert(1, "metrica", sel["metrica"].iloc[0])
    return t, mesaje


# ---------------------------------------------------------------- figuri

def _stil(metoda):
    """(culoare, linie, marker). Metodele din STIL_METODA au stil fix; o varianta (parinte + separator
    + sufix, ex. aimd_sigur) ia culoarea parintelui cu linie '-.' si marker romb; altfel stil determinist
    din crc32(nume) (acelasi la fiecare rulare, nu depinde de ce alte metode sunt in date)."""
    metoda = str(metoda)
    if metoda in STIL_METODA:
        return STIL_METODA[metoda]
    p = parinte(metoda, list(STIL_METODA))
    if p is not None:
        return (STIL_METODA[p][0],) + STIL_VARIANTA
    h = zlib.crc32(metoda.encode("utf-8"))
    return CULORI[h % len(CULORI)], ":", MARKERI_NECUNOSCUTE[(h // len(CULORI)) % len(MARKERI_NECUNOSCUTE)]


def _salveaza(fig, folder, nume):
    os.makedirs(folder, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(folder, f"{nume}.{ext}"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def _axe(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(True, color="#e4e3df", linewidth=0.6)
    ax.set_axisbelow(True)


def _nota_fig(fig, nota):
    if nota:
        fig.text(0.01, -0.03, nota, fontsize=7, color="#8a1c1c", ha="left", va="top", wrap=True)


def grafic_sensibilitate(r, folder, eticheta="", nume_metrica="acuratete finala", nota=""):
    """Acuratete vs lr0 (axa log), o linie per metoda, banda +- std pe seed-uri."""
    fisiere = []
    for (d, m), e in r.groupby(GRUP):
        if e["lr0"].nunique() < 2:
            print(f"[info] ({d}, {m}): un singur lr0 -> sar peste graficul de sensibilitate")
            continue
        fig, ax = plt.subplots(figsize=(7, 4.2))
        t = tabel_final(e)
        for met in t["method"].cat.categories:
            s = t[t.method == met].sort_values("lr0")
            if s.empty:
                continue
            c, ls, mk = _stil(met)
            ax.plot(s.lr0, s.acc_medie, color=c, linestyle=ls, linewidth=2, label=met)
            # marker plin = nicio rulare divergenta; marker gol = cel putin o rulare inlocuita cu sansa
            plin, gol = s[s.n_div == 0], s[s.n_div > 0]
            ax.plot(plin.lr0, plin.acc_medie, linestyle="none", marker=mk, markersize=7, color=c)
            ax.plot(gol.lr0, gol.acc_medie, linestyle="none", marker=mk, markersize=7,
                    markerfacecolor="white", markeredgewidth=1.6, color=c)
            if s.acc_std.notna().any():
                sd = s.acc_std.fillna(0)
                ax.fill_between(s.lr0, s.acc_medie - sd, s.acc_medie + sd, color=c, alpha=0.12,
                                linewidth=0)
        ax.axhline(e["sansa"].iloc[0], color="#8a8984", linewidth=1, linestyle=":")
        ax.text(e["lr0"].min(), e["sansa"].iloc[0], " sansa", va="bottom", fontsize=8, color="#52514e")
        ax.plot([], [], linestyle="none", marker="o", markerfacecolor="white", color="#52514e",
                label="marker gol: rulari\ndivergente -> sansa")
        ax.set_xscale("log")
        ax.set_xlabel("lr0")
        ax.set_ylabel(f"{nume_metrica}\n(medie pe seed-uri, divergent -> sansa)")
        ax.set_title(f"{d} · {m}: sensibilitate la lr0", fontsize=10)
        _axe(ax)
        ax.legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1))
        _nota_fig(fig, nota)
        nume = f"sensibilitate_{eticheta}_{d}_{m}".replace("__", "_")
        _salveaza(fig, folder, nume)
        fisiere.append(nume)
    return fisiere


def grafic_curbe(df, folder, eticheta="", nota=""):
    """val_acc pe epoci, medie pe seed-uri (banda +- std), cate o figura per (dataset, model, lr0)."""
    ep = epoci(df)
    fisiere = []
    for (d, m, lr0), e in ep.groupby(GRUP + ["lr0"]):
        fig, ax = plt.subplots(figsize=(7, 4.2))
        g = e.groupby(["method", "epoch"])["val_acc"]
        agg = pd.DataFrame({"medie": g.mean(), "std": g.std(ddof=1), "n": g.count()}).reset_index()
        for met in ordine_metode(agg.method):
            s = agg[agg.method == met]
            c, ls, mk = _stil(met)
            x = s.epoch + 1
            ax.plot(x, s.medie, color=c, linestyle=ls, linewidth=2, label=met)
            if (s.n >= 2).any():
                sd = s["std"].fillna(0)
                ax.fill_between(x, s.medie - sd, s.medie + sd, color=c, alpha=0.12, linewidth=0)
        ax.set_xlabel("epoca")
        ax.set_ylabel("val_acc (medie pe seed-uri, valori brute)")
        ax.set_title(f"{d} · {m} · lr0 = {lr0:g}", fontsize=10)
        _axe(ax)
        ax.legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1))
        _nota_fig(fig, nota)
        nume = f"curbe_{eticheta}_{d}_{m}_lr{lr0:g}".replace("__", "_")
        _salveaza(fig, folder, nume)
        fisiere.append(nume)
    return fisiere


# ---------------------------------------------------------------- export

NOTA_VAL_TEST = ("val = test: val_acc e calculat pe setul de test, deci selectia (lr0, tinta) si "
                 "raportarea folosesc acelasi split")


def exporta(t, folder, nume, legenda="", val_este_test=False):
    """Scrie tabelul ca CSV si ca LaTeX (pt Overleaf). Fiecare tabel primeste coloana val_este_test;
    daca e True, nota NOTA_VAL_TEST intra si in legenda."""
    os.makedirs(folder, exist_ok=True)
    t = t.copy()
    t["val_este_test"] = bool(val_este_test)
    if val_este_test:
        legenda = f"{legenda.rstrip('. ')}. ATENTIE: {NOTA_VAL_TEST.replace('_', chr(92) + '_')}."
    if "method" in t and isinstance(t["method"].dtype, pd.CategoricalDtype):
        t["method"] = t["method"].astype(str)
    t.to_csv(os.path.join(folder, f"{nume}.csv"), index=False)
    # lr0 cu %g, altfel 1e-4 ar aparea ca 0.000
    for c in ("lr0", "lr0_cel_mai_slab", "lr0_ales"):
        if c in t:
            t[c] = t[c].map("{:g}".format)
    t.to_latex(os.path.join(folder, f"{nume}.tex"), index=False, float_format="%.3f",
               na_rep="--", caption=legenda or None, label=f"tab:{nume}", escape=True)


def _afiseaza(titlu, t):
    print(f"\n=== {titlu} ===")
    if t is None or len(t) == 0:
        print("(gol)")
        return
    t = t.copy()
    if "method" in t and isinstance(t["method"].dtype, pd.CategoricalDtype):
        t["method"] = t["method"].astype(str)
    with pd.option_context("display.width", 200, "display.max_columns", 30, "display.max_rows", 500,
                           "display.float_format", "{:.4g}".format):
        print(t.to_string(index=False))


def main(argv=None):
    p = argparse.ArgumentParser(description="CSV-uri -> tabele, figuri, teste statistice")
    p.add_argument("folder")
    p.add_argument("--referinta", default="cosine",
                   help="metoda de referinta pt testele pereche (grid-wide si tuned lr0)")
    p.add_argument("--prag", type=float, default=0.9,
                   help="time-to-accuracy: tinta = prag x cea mai buna val_acc finala medie a unui baseline")
    p.add_argument("--marja", type=float, default=0.10, help="divergent daca val_acc finala <= sansa + marja")
    p.add_argument("--nr-clase", nargs="*", default=[], metavar="DATASET=K",
                   help=f"suprascrie nr. de clase (implicit: {NR_CLASE})")
    p.add_argument("--baselines", default=",".join(BASELINES),
                   help="metodele baseline (separate prin virgula) pt tinta de time-to-accuracy si ordinea "
                        "in tabele (dupa metodele TCP)")
    p.add_argument("--metode-tcp", default=",".join(METODE_TCP),
                   help="metodele TCP (separate prin virgula): ordinea in tabele/figuri si tabelul de congestii. "
                        f"'{ABLATIE_AIMD}' (ablatia AIMD cu lr_max = lr_sigur) e un nume PROVIZORIU, de confirmat "
                        "cu echipa. Un nume parinte+separator+sufix (ex. aimd_sigur) e tratat ca varianta: rand "
                        "propriu, imediat dupa parinte, niciodata unit cu el")
    p.add_argument("--epoci", nargs="*", default=[], metavar="N|METODA=N",
                   help="epoci planificate: N pt toate metodele si/sau METODA=N per metoda. Rularile cu mai "
                        "putine epoci complete sunt incomplete; TTA neatins se cenzureaza la N+1. Implicit: "
                        "maximul de epoci complete din acelasi (dataset, model, metoda)")
    p.add_argument("--doar-valideaza", action="store_true",
                   help="doar verifica conventia CSV a fisierelor si iese (0 = ok, 1 = erori)")
    p.add_argument("--val-este-test", action="store_true",
                   help="val_acc e calculat pe setul de test (ex. digits toy): nota in toate iesirile")
    p.add_argument("--out", default="rezultate")
    p.add_argument("--eticheta", default=None, help="prefix pt fisiere (implicit: numele folderului)")
    a = p.parse_args(argv)
    baselines = [x.strip() for x in a.baselines.split(",") if x.strip()]
    metode_tcp = [x.strip() for x in a.metode_tcp.split(",") if x.strip()]
    vechi = seteaza_metode(metode_tcp, baselines)
    try:
        return _analizeaza(a, baselines, metode_tcp)
    finally:
        globals()["ORDINE_METODE"] = vechi        # ordinea globala revine (ex. intre teste)


def _analizeaza(a, baselines, metode_tcp):
    extra = {}
    for x in a.nr_clase:
        k, v = x.split("=")
        extra[k] = int(v)
    vt = a.val_este_test
    eticheta = a.eticheta if a.eticheta is not None else Path(a.folder.rstrip("/")).name
    dir_tab, dir_fig = os.path.join(a.out, "tabele"), os.path.join(a.out, "figuri")

    epoci_spec = None
    for x in a.epoci:
        epoci_spec = epoci_spec or {}
        if "=" in x:
            k, v = x.split("=")
            epoci_spec[k] = int(v)
        else:
            epoci_spec[None] = int(x)

    if a.doar_valideaza:
        erori, avert, n = valideaza_folder(a.folder)
        for x in avert:
            print("[atentie]", x)
        if erori:
            fis = sorted({e.split(":")[0] for e in erori})
            sys.exit(f"VALIDARE ESUATA: {len(erori)} erori in {len(fis)} din {n} fisiere:\n" + "\n".join(erori))
        print(f"VALIDARE OK: {n} fisiere CSV din {a.folder} respecta conventia "
              f"({len(avert)} avertismente)")
        return

    try:
        df = incarca_tot(a.folder)
    except EroareValidare as ex:
        sys.exit(f"EROARE: conventia CSV nu e respectata, nu analizez nimic.\n{ex}")
    metrica, motiv = metrica_finala(df)
    r = rulari(df, a.marja, extra, epoci_spec)

    # F2: fara --epoci, implicitul (maximul per metoda) e gresit daca o metoda se opreste devreme -> eroare
    if epoci_spec is None:
        motive = []
        if r["oprita_nefinit"].any():
            motive.append(f"{int(r.oprita_nefinit.sum())} rulari oprite la loss nefinit (D7)")
        for (d, m), e in r.groupby(GRUP):
            mx = e.groupby("method")["nr_epoci"].max()
            if mx.nunique() > 1:
                motive.append(f"({d}, {m}): maximul de epoci complete difera intre metode ("
                              + ", ".join(f"{k}={v}" for k, v in mx.items()) + ")")
        if motive:
            text = ("fara --epoci, epocile planificate ar fi maximul fiecarei metode, deci o metoda oprita devreme "
                    "ar parea completa / rapida: " + "; ".join(motive)
                    + ". Dati --epoci N (sau METODA=N) cu numarul PLANIFICAT de epoci.")
            if EPOCI_OBLIGATORII:
                sys.exit("EROARE: " + text)
            print("[ATENTIE] " + text)

    # verific referinta inainte de orice export, ca sa nu raman cu iesiri pe jumatate
    for (d, m), e in r.groupby(GRUP):
        if a.referinta not in set(e.method):
            sys.exit(f"EROARE: metoda de referinta '{a.referinta}' lipseste pt ({d}, {m}). "
                     f"Metode disponibile: {', '.join(sorted(set(e.method)))}. "
                     f"Alege una cu --referinta.")

    print(DEFINITII.format(metrica=metrica, motiv=motiv, marja=a.marja, baselines=", ".join(baselines),
                           prag=a.prag, referinta=a.referinta, grid=ETICHETA_GRID, tuned=ETICHETA_TUNED,
                           metode_tcp=", ".join(metode_tcp),
                           nota_val=f"\n- ATENTIE: {NOTA_VAL_TEST}." if vt else "",
                           epoci_txt=(f"epocile planificate ale metodei (--epoci {' '.join(a.epoci)}; metodele "
                                      "fara valoare: maximul din (dataset, model, metoda))" if a.epoci else
                                      "epocile planificate ale metodei = maximul de epoci complete din "
                                      "acelasi (dataset, model, metoda) (implicit; dati --epoci)")))
    necunoscute = metode_necunoscute(r, baselines, metode_tcp)
    if necunoscute:
        print("\n" + "!" * 78 + f"\n[ATENTIE] metode necunoscute: {', '.join(necunoscute)}.\n"
              f"Nu sunt nici baseline ({', '.join(baselines)}), nici TCP ({', '.join(metode_tcp)}).\n"
              "NU intra in tinta de time-to-accuracy. Daca sunt baseline-uri, dati-le cu --baselines.\n"
              + "!" * 78)
    print(f"\n{len(r)} rulari din {a.folder}: " + ", ".join(
        f"{d}/{m}: {e.method.nunique()} metode, {e.lr0.nunique()} lr0, {e.seed.nunique()} seed-uri"
        for (d, m), e in r.groupby(GRUP)))
    print(f"rulari divergente: {int(r.divergenta.sum())} (din care oprite la loss nefinit, D7: "
          f"{int(r.oprita_nefinit.sum())}), incomplete: {int(r.incompleta.sum())} (toate raman in tabele)")
    print("ordinea metodelor: " + ", ".join(ordine_metode(r.method)))
    if r.groupby(CONFIG)["seed"].nunique().max() < 2:
        print("[info] un singur seed per configuratie -> std nu se calculeaza (apare ca --)")
    if vt:
        print(f"[ATENTIE] --val-este-test: {NOTA_VAL_TEST}")
    elif metrica == "val_acc":
        print("[atentie] fara test_acc: la 'tuned lr0' lr0 e ales si raportat pe acelasi val_acc"
              " -> estimare optimista; daca val_acc e de fapt pe test, rulati cu --val-este-test")

    t_final = tabel_final(r)
    t_div = divergente(r)
    t_rob = robustete_lr0(r)
    tta_rulari, tta, tta_met, tinte = time_to_accuracy(df, r, a.prag, baselines)
    t_arie = aria_sub_curba(df, extra, r=r)
    t_cong = tabel_congestii(df, metode_tcp)
    t_test, mesaje = teste_statistice(r, a.referinta)
    if not t_test.empty:
        t_test.insert(0, "comparatie", ETICHETA_GRID)
    sel = selectie_tuned_lr0(r)
    t_tuned = tabel_tuned_lr0(sel)
    t_test_tuned, mesaje_tuned = teste_tuned_lr0(sel, a.referinta)
    # F7: familia separata a variantelor (ablatii): varianta vs parinte si vs referinta
    t_abl, mesaje_abl = teste_statistice(r, a.referinta, familie="ablatie")
    if not t_abl.empty:
        t_abl.insert(0, "comparatie", ETICHETA_GRID)
    t_abl_tuned, mesaje_abl_tuned = teste_tuned_lr0(sel, a.referinta, familie="ablatie")
    mesaje += [f"[ablatie] {x}" for x in mesaje_abl]
    mesaje_tuned += [f"[ablatie] {x}" for x in mesaje_abl_tuned]

    _afiseaza(f"Acuratete finala [{ETICHETA_GRID}] ({metrica}; divergent -> sansa)", t_final)
    _afiseaza("Rulari divergente / incomplete per metoda (pe criterii; o rulare poate avea mai multe)", t_div)
    _afiseaza("Rulari divergente (detaliu)",
              r[r.divergenta][CHEIE + ["val_acc_finala", "acc_finala", "loss_ultima_epoca", "criterii"]])
    _afiseaza(f"Robustete la lr0 [{ETICHETA_GRID}]", t_rob)
    for (d, m), ti in tinte.items():
        print(f"\n[time-to-accuracy] ({d}, {m}): tinta = {a.prag:g} x {ti['acc_baseline']:.4f} "
              f"(val_acc finala medie pe {ti['n_seeds']} seed-uri, {ti['baseline']}, lr0={ti['lr0']:g})"
              f" = {ti['tinta']:.4f}")
    _afiseaza("Time-to-accuracy per (metoda, lr0)", tta)
    _afiseaza(f"Time-to-accuracy per metoda [{ETICHETA_GRID}] (cenzurat: neatins = E+1)", tta_met)
    _afiseaza("Aria sub curba val_acc (epoci complete; oprite la NaN (D7): epocile planificate lipsa -> sansa)", t_arie)
    _afiseaza("Congestii per (metoda, lr0): n_congestii si lr mediu la congestie (n.a. = non-TCP fara congestii)",
              t_cong)
    _afiseaza(f"Teste statistice vs {a.referinta} [{ETICHETA_GRID}], perechi (seed, lr0); Wilcoxon primar, t-test secundar", t_test)
    _afiseaza(f"Selectia lr0 [{ETICHETA_TUNED}]", sel)
    _afiseaza(f"Acuratete finala [{ETICHETA_TUNED}] ({metrica})", t_tuned)
    _afiseaza(f"Teste pereche vs {a.referinta} [{ETICHETA_TUNED}], perechi pe seed; Wilcoxon primar, t-test secundar", t_test_tuned)
    _afiseaza(f"Ablatii (variante vs parinte si vs {a.referinta}) [{ETICHETA_GRID}], familie Holm separata", t_abl)
    _afiseaza(f"Ablatii (variante vs parinte si vs {a.referinta}) [{ETICHETA_TUNED}], familie Holm separata",
              t_abl_tuned)
    if t_test.empty or t_test["n_perechi"].max() < 2:
        print("[info] prea putine perechi -> testele statistice nu se pot face")
    for msg in mesaje:
        print(f"[atentie] [{ETICHETA_GRID}]", msg)
    for msg in mesaje_tuned:
        print(f"[atentie] [{ETICHETA_TUNED}]", msg)

    m_tex = metrica.replace("_", "\\_")
    exp = lambda t, nume, leg: exporta(t, dir_tab, nume, leg, val_este_test=vt)
    exp(t_final, f"final_gridwide_{eticheta}",
        f"Acuratetea finala ({m_tex}), {ETICHETA_GRID}, medie $\\pm$ std pe seed-uri per lr0. {NOTA_DIV}")
    exp(t_div, f"divergente_{eticheta}", f"Rulari divergente si incomplete per metoda. {NOTA_DIV}")
    exp(r, f"rulari_{eticheta}", f"Toate rularile. {NOTA_DIV}")
    exp(t_rob, f"robustete_gridwide_{eticheta}", f"Robustete la lr0, {ETICHETA_GRID}. {NOTA_DIV}")
    if len(tta):
        exp(tta_rulari, f"tta_rulari_{eticheta}", "Time-to-accuracy per rulare (tinta din val\\_acc)")
        exp(tta, f"tta_{eticheta}", "Time-to-accuracy per (metoda, lr0)")
        exp(tta_met, f"tta_gridwide_{eticheta}",
            f"Time-to-accuracy per metoda, {ETICHETA_GRID}. epoca\\_medie\\_atinse doar pe rularile care ating "
            "tinta; cenzurat: neatins = E+1")
    exp(t_arie, f"arie_{eticheta}", f"Aria sub curba val\\_acc. {NOTA_ARIE}")
    exp(t_cong, f"congestii_{eticheta}", f"Congestii per (metoda, lr0), medie $\\pm$ std pe seed-uri. {NOTA_CONGESTII}")
    if len(t_test):
        exp(t_test, f"teste_gridwide_{eticheta}",
            f"Teste pereche fata de {a.referinta}, {ETICHETA_GRID}, perechi (seed, lr0). {NOTA_TESTE} {NOTA_DIV} {NOTA_HOLM}")
    if len(sel):
        exp(sel, f"tuned_lr0_selectie_{eticheta}", f"Selectia lr0, {ETICHETA_TUNED}. {NOTA_TUNED} {NOTA_DIV}")
        exp(t_tuned, f"tuned_lr0_final_{eticheta}",
            f"Acuratetea finala ({m_tex}), {ETICHETA_TUNED}, medie $\\pm$ std pe seed-uri. {NOTA_TUNED} {NOTA_DIV}")
    if len(t_test_tuned):
        exp(t_test_tuned, f"tuned_lr0_teste_{eticheta}",
            f"Teste pereche fata de {a.referinta}, {ETICHETA_TUNED}, perechi pe seed (n mic, putere foarte "
            f"mica). {NOTA_TESTE} {NOTA_TUNED} {NOTA_HOLM}")
    if len(t_abl):
        exp(t_abl, f"ablatie_gridwide_{eticheta}",
            f"Ablatii: fiecare varianta vs parintele ei si vs {a.referinta}, {ETICHETA_GRID}, perechi (seed, lr0). "
            f"{NOTA_ABLATIE} {NOTA_TESTE} {NOTA_DIV}")
    if len(t_abl_tuned):
        exp(t_abl_tuned, f"tuned_lr0_ablatie_{eticheta}",
            f"Ablatii: fiecare varianta vs parintele ei si vs {a.referinta}, {ETICHETA_TUNED}, perechi pe seed. "
            f"{NOTA_ABLATIE} {NOTA_TESTE} {NOTA_TUNED} Cu n seed-uri, p exact Wilcoxon $\\ge$ p\\_minim\\_posibil "
            f"= 2/2\\textsuperscript{{n}} (n = 3: 0.25).")

    nume_metrica = "acuratete test" if metrica == "test_acc" else "acuratete finala (val_acc)"
    nota_fig = f"ATENTIE: {NOTA_VAL_TEST}." if vt else ""
    figs = (grafic_sensibilitate(r, dir_fig, eticheta, nume_metrica, nota_fig)
            + grafic_curbe(df, dir_fig, eticheta, nota_fig))
    print(f"\ntabele in {dir_tab}/, figuri in {dir_fig}/: {', '.join(figs)}")


if __name__ == "__main__":
    with warnings.catch_warnings():
        warnings.simplefilter("default")
        main()
