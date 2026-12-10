# compar detectorul v1 (prag relativ) cu detectorul v2 (zscore) si cu confirmari
# dupa B5 stiu ca thr 0.15 / ema 0.98 reactioneaza aproape numai la zgomot
# iar un prag relativ mare (thr 0.5) scapa de alarmele false pe tweet dar pe CIFAR detecteaza abia langa explozie
# aici vad care configuratie face AMBELE: putine alarme false SI o alarma la timp inainte de explozie

# nu antrenez nimic nou, refolosesc ce am salvat deja
# - rularile cu LR constant din B5: rezultate/alarme/rulari/ (alarmele de acolo sunt toate false)
# - range test urile din B4: rezultate/lr_range/ (acolo exista o explozie reala)
# detectorul il simulez cu clasa AIMD din congestion.py (alpha = 0), ca in analiza_alarme.py

# pt fiecare configuratie calculez
# (a) scaderi false pe epoca pe cele 5 rulari cu LR constant
# (b) pe range test ul CIFAR: scaderi inainte de minim, LR ul primei scaderi dupa minim, cat de departe e de explozie
# (c) pe range test urile de sentiment: LR ul primei scaderi
# si marchez configuratiile care trec ambele criterii, fara sa aleg una

# rulare din radacina proiectului, dupa src/analiza_alarme.py si src/lr_range_test.py
#   python -m src.compara_detectoare
# rezultatele ajung in rezultate/detectoare/

import contextlib
import csv
import io
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from src.analiza_alarme import RULARI, SEEDURI, WARMUP, obtine_rulare, salvare_tabel
from src.schedulers.congestion import AIMD

# setez parametrii pt comparatie
OUT = "rezultate/detectoare"
COOLDOWN = 50

# grila: pt relativ pragul e thr, pt zscore pragul e k
PRAGURI = {"relativ": [0.15, 0.25, 0.5], "zscore": [2.0, 3.0, 4.0]}
CONFIRMARI = [1, 2, 3]
EMAURI = [0.98, 0.99]

# range test urile din B4
RANGE_CIFAR = "rezultate/lr_range/cifar10_s0_p1000.csv"
RANGE_SENTIMENT = {"tweet": "rezultate/lr_range/tweet_s0_p1000.csv", "imdb": "rezultate/lr_range/imdb_s0_p1000.csv"}

# criteriile, fixate de P4 inainte de rulare
# (1) cel mult 0.2 scaderi false pe epoca pe TOATE cele 5 rulari cu LR constant
MAX_SCADERI_FALSE = 0.2
# (2) pe CIFAR prima scadere dupa minim la LR <= 0.18 si cu cel putin 5 pasi inainte de explozie
MAX_LR_ALARMA_CIFAR = 0.18
MIN_PASI_INAINTE = 5


# fac functiile necesare

def simuleaza(pierderi, detector, prag, confirmari, ema):
    # ii dau loss urile unul cate unul unui AIMD cu alpha = 0 si intorc lista de pasi in care lr ul a scazut
    # cu cooldown 50 deci sunt scaderile EFECTIVE pe care le ar face AIMD

    # optimizer fals pt un singur parametru, ca in teste/test_congestion.py
    p = torch.nn.Parameter(torch.zeros(1))
    opt = torch.optim.SGD([p], lr = 0.01)

    # pragul ajunge in thr sau in k dupa tipul detectorului, celalalt ramane la valoarea implicita
    parametri = dict(thr = prag) if detector == "relativ" else dict(k = prag)

    s = AIMD(opt, lr0 = 0.01, alpha = 0.0, beta = 0.5, ema = ema, cooldown = COOLDOWN, warmup = WARMUP, lr_min = 1e-12, detector = detector, confirmari = confirmari, **parametri)

    scaderi = []
    for pas, pierdere in enumerate(pierderi):
        s.on_batch_end(pierdere)
        if s.congestion_event():
            scaderi.append(pas)

    return scaderi


def citeste_range(cale):
    # din CSV ul range test ului am nevoie de lr, loss ul brut si cel netezit pe fiecare pas
    with open(cale, newline = "") as fisier:
        randuri = list(csv.DictReader(fisier))
    lrs = np.array([float(r["lr"]) for r in randuri])
    brut = np.array([float(r["loss_brut"]) for r in randuri])
    netezit = np.array([float(r["loss_netezit"]) for r in randuri])
    return lrs, brut, netezit


def pas_explozie(brut, i_minim):
    # explozia = primul pas dupa minim in care loss ul brut cel putin se dubleaza fata de pasul anterior
    # pe CIFAR asta e pasul 761: 3.469 -> 23.742 adica de ~6.8 ori
    for pas in range(i_minim + 1, len(brut)):
        if brut[pas] >= 2 * brut[pas - 1]:
            return pas
    return None


def cifre(valoare):
    # LR urile merg de la 1e-6 la 10 deci le pastrez cu 4 cifre semnificative, nu cu 4 zecimale
    # altfel 7e-6 ar aparea ca 0.0
    return float(f"{valoare:.4g}")


# graficul

def plot_comparatie(randuri, lr_explozie, cale):
    # x = LR ul primei scaderi dupa minim pe CIFAR, y = cele mai multe scaderi false pe epoca din cele 5 rulari
    # stanga jos e zona buna: putine alarme false si alarma devreme
    fig, ax = plt.subplots(figsize = (9.5, 4.5))

    # cate etichete am pus pana acum, ca sa le asez una sub alta si sa nu se suprapuna
    etichete = 0

    culori = {"relativ": "tab:blue", "zscore": "tab:orange"}
    markere = {1: "o", 2: "s", 3: "^"}

    for r in randuri:
        if r["cifar_lr_prima_dupa_minim"] == "":
            continue

        # plin pt ema 0.98, gol pt ema 0.99
        plin = r["ema"] == 0.98
        ax.scatter(r["cifar_lr_prima_dupa_minim"], r["scaderi_false_max"], marker = markere[r["confirmari"]], s = 45,
                   facecolors = culori[r["detector"]] if plin else "none", edgecolors = culori[r["detector"]])

        # configuratiile care trec ambele criterii primesc o eticheta
        if r["ambele_criterii"]:
            ax.annotate(f"{r['detector']} {r['prag']} c{r['confirmari']} e{r['ema']}", (r["cifar_lr_prima_dupa_minim"], r["scaderi_false_max"]),
                        fontsize = 6, xytext = (6, 14 - 10 * etichete), textcoords = "offset points")
            etichete += 1

    # liniile criteriilor si explozia
    ax.axhline(MAX_SCADERI_FALSE, color = "gray", ls = "--", lw = 0.8)
    ax.axvline(MAX_LR_ALARMA_CIFAR, color = "gray", ls = "--", lw = 0.8)
    ax.axvline(lr_explozie, color = "red", ls = ":", lw = 0.8, label = f"explozie CIFAR (LR {lr_explozie:.3f})")

    # legenda facuta de mana pt ca altfel ar avea 36 de intrari
    for detector, culoare in culori.items():
        ax.scatter([], [], color = culoare, label = detector)
    for c, marker in markere.items():
        ax.scatter([], [], marker = marker, color = "gray", label = f"confirmari {c}")
    ax.scatter([], [], facecolors = "none", edgecolors = "gray", label = "gol = ema 0.99")

    ax.set_yscale("symlog", linthresh = 0.1)
    ax.set_xlabel("LR-ul primei scaderi dupa minim, range test CIFAR-10")
    ax.set_ylabel("scaderi false pe epoca (maximul pe 5 rulari)")
    ax.set_title("detector v1 vs v2 (cooldown 50)", fontsize = 10)
    # legenda in afara graficului ca sa nu acopere punctele
    ax.legend(fontsize = 7, loc = "upper left", bbox_to_anchor = (1.01, 1))
    fig.tight_layout()

    # png pt vizualizare si pdf pt overleaf
    fig.savefig(f"{cale}.png", dpi = 120)
    fig.savefig(f"{cale}.pdf")
    plt.close(fig)


# comparatia efectiva

def main():
    os.makedirs(OUT, exist_ok = True)

    # incarc rularile cu LR constant din B5 fara sa afisez cate un rand pt fiecare fisier
    with contextlib.redirect_stdout(io.StringIO()):
        rulari = {(d, lr, s): obtine_rulare(d, lr, s, ep)[:2] for d, lr, ep in RULARI for s in SEEDURI}

    # range test ul CIFAR: minimul netezit si explozia
    lrs_c, brut_c, netezit_c = citeste_range(RANGE_CIFAR)
    i_minim = int(np.argmin(netezit_c))
    i_explozie = pas_explozie(brut_c, i_minim)
    print(f"CIFAR range test: minim netezit la pasul {i_minim} (LR {lrs_c[i_minim]:.4f}), explozie la pasul {i_explozie} (LR {lrs_c[i_explozie]:.4f})")

    range_sentiment = {nume: citeste_range(cale) for nume, cale in RANGE_SENTIMENT.items()}

    randuri = []
    for detector, praguri in PRAGURI.items():
        for prag in praguri:
            for confirmari in CONFIRMARI:
                for ema in EMAURI:
                    r = dict(detector = detector, prag = prag, confirmari = confirmari, ema = ema)

                    # (a) scaderi false pe epoca, medie pe 3 seed uri, pt fiecare din cele 5 rulari
                    # de ex 12 scaderi in 20 de epoci = 0.6 pe epoca
                    false = []
                    for dataset, lr, _ in RULARI:
                        pe_epoca = [len(simuleaza(rulari[(dataset, lr, s)][0], detector, prag, confirmari, ema)) / rulari[(dataset, lr, s)][1] for s in SEEDURI]
                        r[f"false_{dataset}_{lr}"] = round(float(np.mean(pe_epoca)), 3)
                        false.append(np.mean(pe_epoca))
                    r["scaderi_false_max"] = round(float(max(false)), 3)

                    # (b) range test ul CIFAR
                    scaderi = simuleaza(brut_c, detector, prag, confirmari, ema)
                    r["cifar_scaderi_inainte_de_minim"] = sum(1 for pas in scaderi if pas <= i_minim)
                    dupa = [pas for pas in scaderi if pas > i_minim]
                    if dupa:
                        prima = dupa[0]
                        r["cifar_pas_prima_dupa_minim"] = prima
                        r["cifar_lr_prima_dupa_minim"] = cifre(lrs_c[prima])
                        # de ex alarma la 0.169 si explozia la 0.215: 0.215 / 0.169 = ~1.27
                        r["cifar_raport_lr_explozie_alarma"] = round(float(lrs_c[i_explozie] / lrs_c[prima]), 3)
                        # pozitiv = alarma inainte de explozie
                        r["cifar_pasi_pana_la_explozie"] = i_explozie - prima
                    else:
                        r["cifar_pas_prima_dupa_minim"] = r["cifar_lr_prima_dupa_minim"] = ""
                        r["cifar_raport_lr_explozie_alarma"] = r["cifar_pasi_pana_la_explozie"] = ""

                    # (c) range test urile de sentiment: LR ul primei scaderi oricand
                    for nume, (lrs_s, brut_s, _) in range_sentiment.items():
                        scaderi_s = simuleaza(brut_s, detector, prag, confirmari, ema)
                        r[f"{nume}_lr_prima_scadere"] = cifre(lrs_s[scaderi_s[0]]) if scaderi_s else ""

                    # criteriile
                    r["criteriu_1"] = r["scaderi_false_max"] <= MAX_SCADERI_FALSE
                    r["criteriu_2"] = bool(dupa) and r["cifar_lr_prima_dupa_minim"] <= MAX_LR_ALARMA_CIFAR and r["cifar_pasi_pana_la_explozie"] >= MIN_PASI_INAINTE
                    r["ambele_criterii"] = r["criteriu_1"] and r["criteriu_2"]

                    randuri.append(r)

    # tabelul in terminal
    print("\n  * = trece ambele criterii")
    print(f"  {'detector':8s} {'prag':>5s} {'conf':>4s} {'ema':>5s} | {'digits':>6s} {'tw.05':>6s} {'tw.2':>6s} {'im.05':>6s} {'im.2':>6s} {'max':>6s} | {'cif<min':>7s} {'cif LR':>7s} {'pasi':>5s} {'raport':>6s} | {'tw LR':>6s} {'im LR':>6s}")
    for r in randuri:
        semn = "*" if r["ambele_criterii"] else " "
        print(f"{semn} {r['detector']:8s} {r['prag']:>5} {r['confirmari']:>4} {r['ema']:>5} | "
              + " ".join(f"{r[f'false_{d}_{lr}']:>6.2f}" for d, lr, _ in RULARI)
              + f" {r['scaderi_false_max']:>6.2f} | {r['cifar_scaderi_inainte_de_minim']:>7} {str(r['cifar_lr_prima_dupa_minim']):>7} {str(r['cifar_pasi_pana_la_explozie']):>5} {str(r['cifar_raport_lr_explozie_alarma']):>6} | {str(r['tweet_lr_prima_scadere']):>6} {str(r['imdb_lr_prima_scadere']):>6}")

    print(f"\n  criteriul 1 (<= {MAX_SCADERI_FALSE} scaderi false pe epoca pe toate rularile): {sum(r['criteriu_1'] for r in randuri)} din {len(randuri)}")
    print(f"  criteriul 2 (CIFAR: LR <= {MAX_LR_ALARMA_CIFAR} si >= {MIN_PASI_INAINTE} pasi inainte de explozie): {sum(r['criteriu_2'] for r in randuri)} din {len(randuri)}")
    print(f"  ambele: {sum(r['ambele_criterii'] for r in randuri)} din {len(randuri)}")

    salvare_tabel(randuri, f"{OUT}/comparatie_detectoare.csv")
    plot_comparatie(randuri, float(lrs_c[i_explozie]), f"{OUT}/comparatie_detectoare")
    print(f"\ntabel si grafic salvate in {OUT}/")


if __name__ == "__main__":
    main()
