# analiza alarmelor false ale detectorului de congestie
# intrebarea: intr o antrenare normala cu LR CONSTANT de cate ori s ar declansa detectorul doar din cauza zgomotului dintre batch uri
# la LR constant nu exista congestie adevarata provocata de scheduler deci orice alarma de aici e falsa
# e echivalentul pierderilor din retelele wireless: pachete pierdute din interferente nu din congestie

# ce face scriptul
# 1. antrenez cu LR constant (fara scheduler) pe digits, tweet si imdb, cu 3 seed uri, si salvez loss ul brut pe fiecare pas
# 2. pe loss urile salvate simulez detectorul pt fiecare thr x ema din grila
#    a) fara cooldown: rata de alarme in procente din pasi
#    b) cu cooldown 50: cate scaderi efective ar face AIMD pe epoca
# 3. salvez tabelele ca CSV si un grafic in rezultate/alarme/
# 4. compar cu congestiile AIMD de pe digits din rezultate/toy/aimd_lr0.01_s0.csv

# rulare din radacina proiectului (embedding urile trebuie sa fie in date/embeddings/)
#   python -m src.analiza_alarme
# rularile deja salvate in rezultate/alarme/rulari/ nu se mai refac, doar se recitesc
# ca sa le refac de la zero sterg folderul rulari/

import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

from src.experiment_digits import executa, salvare_csv, set_seed
from src.lr_range_test import MLPTemporar
from src.schedulers.congestion import AIMD

# setez parametrii pt analiza
OUT = "rezultate/alarme"
SEEDURI = [0, 1, 2]

# ce rulari fac: (set de date, lr constant, nr de epoci)
# pe digits lr ul din experimentul de jucarie
# pe sentiment lr0* = 0.05 si lr_sigur = 0.2 din D8
RULARI = [
    ("digits", 0.01, 30),
    ("tweet", 0.05, 20),
    ("tweet", 0.2, 20),
    ("imdb", 0.05, 20),
    ("imdb", 0.2, 20),
]

# batch ul pt sentiment fixat de range test (D8)
BATCH_SENTIMENT = 64
NR_CLASE = {"tweet": 3, "imdb": 2}

# optimizerul din setup ul comun din PLAN.md
MOMENTUM = 0.9
WEIGHT_DECAY = 5e-4

# grila pt detector
PRAGURI = [0.1, 0.15, 0.25, 0.5]
EMAURI = [0.9, 0.98, 0.99]

# warmup ul si cooldown ul din semnalul de congestie v1 (D2)
WARMUP = 20
COOLDOWN = 50


# fac functiile necesare

# antrenarea cu LR constant pe embedding uri

def executa_embedding(dataset, lr, seed, epoci):
    # antrenez MLP ul temporar cu LR constant si intorc randurile in formatul comun din PLAN.md
    # la fel ca executa() din experiment_digits doar ca pe embedding uri si cu validarea separata

    # importul e aici pt ca src/data.py are nevoie de torchvision si de embedding urile descarcate
    from src.data import get_embedding_loaders

    set_seed(seed)

    # dau seed ul rularii la loader ca ordinea batch urilor sa difere intre seed uri
    train_loader, val_loader, _ = get_embedding_loaders(dataset, batch_size = BATCH_SENTIMENT, seed = seed)

    model = MLPTemporar(NR_CLASE[dataset])
    opt = torch.optim.SGD(model.parameters(), lr = lr, momentum = MOMENTUM, weight_decay = WEIGHT_DECAY)
    pierdere_fn = nn.CrossEntropyLoss()

    randuri, pas = [], 0

    for epoca in range(epoci):
        model.train()

        for x, y in train_loader:
            # pasul normal de antrenare, fara niciun scheduler
            pierdere = pierdere_fn(model(x), y)
            opt.zero_grad()
            pierdere.backward()
            opt.step()

            # congestion e mereu 0 pt ca nu exista scheduler, alarmele le simulez dupa
            randuri.append(dict(method = "constant", dataset = dataset, model = "mlp", seed = seed, lr0 = lr, step = pas, epoch = epoca, lr = lr, train_loss = pierdere.item(), val_loss = "", val_acc = "", congestion = 0))
            pas += 1

        # evaluarea pe validare la final de epoca, nu pe test
        model.eval()
        total_pierdere, corecte, n = 0.0, 0, 0
        with torch.no_grad():
            for x, y in val_loader:
                out = model(x)
                # inmultesc cu nr de exemple ca ultimul batch e mai mic
                total_pierdere += pierdere_fn(out, y).item() * len(y)
                corecte += (out.argmax(1) == y).sum().item()
                n += len(y)

        randuri[-1]["val_loss"], randuri[-1]["val_acc"] = total_pierdere / n, corecte / n

    return randuri


def obtine_rulare(dataset, lr, seed, epoci):
    # daca rularea e deja salvata o recitesc, altfel o fac si o salvez
    # asa pot schimba grila detectorului fara sa reantrenez nimic

    cale = f"{OUT}/rulari/{dataset}/constant_lr{lr}_s{seed}.csv"

    if os.path.exists(cale):
        with open(cale, newline = "") as fisier:
            randuri = list(csv.DictReader(fisier))
        print(f"  recitit {cale}")
    else:
        if dataset == "digits":
            # refolosesc exact bucla din experiment_digits
            randuri = executa("constant", lr, seed = seed, epoci = epoci)
        else:
            randuri = executa_embedding(dataset, lr, seed, epoci)

        os.makedirs(os.path.dirname(cale), exist_ok = True)
        salvare_csv(randuri, cale)
        print(f"  antrenat si salvat {cale}")

    # pt simulare am nevoie doar de loss ul brut si de nr de epoci
    pierderi = [float(r["train_loss"]) for r in randuri]
    nr_epoci = int(randuri[-1]["epoch"]) + 1

    # acuratetea pe validare la ultima epoca, ca verificare ca antrenarea a mers
    acuratete = float([r["val_acc"] for r in randuri if r["val_acc"] != ""][-1])

    return pierderi, nr_epoci, acuratete


# simularea detectorului

def simuleaza_detector(pierderi, thr, ema, cooldown):
    # ca sa am EXACT aceeasi logica ca in congestion.py folosesc direct clasa AIMD
    # ii dau loss urile unul cate unul si numar de cate ori a scazut lr ul
    # alpha = 0 ca lr ul sa nu conteze, ma intereseaza doar cand ar fi scazut

    # optimizer fals pt un singur parametru, ca in teste/test_congestion.py
    p = torch.nn.Parameter(torch.zeros(1))
    opt = torch.optim.SGD([p], lr = 0.01)

    s = AIMD(opt, lr0 = 0.01, alpha = 0.0, beta = 0.5, thr = thr, ema = ema, cooldown = cooldown, warmup = WARMUP, lr_min = 1e-12)

    alarme = 0
    for pierdere in pierderi:
        s.on_batch_end(pierdere)
        # congestion_event e True doar daca la pasul asta lr ul chiar a scazut
        # fara cooldown asta inseamna orice alarma, cu cooldown doar scaderile efective
        alarme += int(s.congestion_event())

    return alarme


# salvez tabelele si graficul

def salvare_tabel(randuri, cale):
    with open(cale, "w", newline = "") as fisier:
        w = csv.DictWriter(fisier, fieldnames = list(randuri[0].keys()))
        w.writeheader()
        w.writerows(randuri)


def afiseaza_tabel(randuri, coloana_medie, coloana_std, titlu, format_valoare):
    # afisez in terminal un tabel thr x ema pt fiecare rulare
    print(f"\n{titlu}")
    for dataset, lr, _ in RULARI:
        print(f"\n  {dataset} lr = {lr}")
        print("  thr \\ ema " + "".join(f"{ema:>16}" for ema in EMAURI))
        for thr in PRAGURI:
            celule = []
            for ema in EMAURI:
                r = next(r for r in randuri if r["dataset"] == dataset and r["lr"] == lr and r["thr"] == thr and r["ema"] == ema)
                celule.append(f"{format_valoare(r[coloana_medie])} +- {format_valoare(r[coloana_std])}")
            print(f"  {thr:<10}" + "".join(f"{c:>16}" for c in celule))


def plot_rata(randuri, cale):
    # rata de alarme vs thr, cate o linie pe ema, cate un panou pe rulare (set de date + lr)
    fig, axes = plt.subplots(1, len(RULARI), figsize = (3.2 * len(RULARI), 3.2), sharey = True)

    for ax, (dataset, lr, _) in zip(axes, RULARI):
        for ema in EMAURI:
            rand = [next(r for r in randuri if r["dataset"] == dataset and r["lr"] == lr and r["thr"] == thr and r["ema"] == ema) for thr in PRAGURI]
            ax.errorbar(PRAGURI, [r["rata_medie_pct"] for r in rand], yerr = [r["rata_std_pct"] for r in rand], marker = "o", capsize = 3, label = f"ema {ema}")

        ax.set_title(f"{dataset}, lr = {lr}", fontsize = 9)
        ax.set_xlabel("thr")

    axes[0].set_ylabel("alarme false (% din pasi)")
    axes[0].legend(fontsize = 8)
    fig.suptitle("rata de alarme false la LR constant (fara cooldown, 3 seed-uri)", fontsize = 10)
    fig.tight_layout()

    # png pt vizualizare si pdf pt overleaf
    fig.savefig(f"{cale}.png", dpi = 120)
    fig.savefig(f"{cale}.pdf")
    plt.close(fig)


# comparatia cu AIMD pe digits

def congestii_aimd_digits():
    # cate congestii a avut AIMD in experimentul de jucarie (lr0 0.01, seed 0, thr 0.15, ema 0.98, cooldown 50)
    with open("rezultate/toy/aimd_lr0.01_s0.csv", newline = "") as fisier:
        randuri = list(csv.DictReader(fisier))
    congestii = sum(int(r["congestion"]) for r in randuri)
    nr_epoci = int(randuri[-1]["epoch"]) + 1
    return congestii, nr_epoci, len(randuri)


# analiza efectiva

def main():
    os.makedirs(OUT, exist_ok = True)

    # PASUL 1!!!!
    # rularile cu LR constant
    print("RULARI CU LR CONSTANT")
    rulari = {}
    for dataset, lr, epoci in RULARI:
        for seed in SEEDURI:
            rulari[(dataset, lr, seed)] = obtine_rulare(dataset, lr, seed, epoci)

    for dataset, lr, _ in RULARI:
        acurateti = [rulari[(dataset, lr, s)][2] for s in SEEDURI]
        pasi = len(rulari[(dataset, lr, 0)][0])
        print(f"  {dataset:6s} lr = {lr:<5} {pasi} pasi | acuratete validare la final {np.mean(acurateti):.3f} +- {np.std(acurateti):.3f}")

    # PASUL 2!!!!
    # simulez detectorul pe fiecare combinatie, fara cooldown si cu cooldown 50
    rata, scaderi = [], []

    for dataset, lr, _ in RULARI:
        for thr in PRAGURI:
            for ema in EMAURI:
                procente, pe_epoca, totaluri = [], [], []

                for seed in SEEDURI:
                    pierderi, nr_epoci, _ = rulari[(dataset, lr, seed)]

                    # a) fara cooldown: orice alarma conteaza
                    # de ex 50 de alarme din 1350 de pasi = 50 / 1350 * 100 = ~3.7%
                    alarme = simuleaza_detector(pierderi, thr, ema, cooldown = 0)
                    procente.append(100 * alarme / len(pierderi))

                    # b) cu cooldown 50: doar scaderile pe care AIMD le ar face efectiv
                    # de ex 30 de scaderi in 20 de epoci = 1.5 pe epoca
                    efective = simuleaza_detector(pierderi, thr, ema, cooldown = COOLDOWN)
                    pe_epoca.append(efective / nr_epoci)
                    totaluri.append(efective)

                rata.append(dict(dataset = dataset, lr = lr, thr = thr, ema = ema, pasi = len(pierderi), rata_medie_pct = round(float(np.mean(procente)), 3), rata_std_pct = round(float(np.std(procente)), 3)))
                scaderi.append(dict(dataset = dataset, lr = lr, thr = thr, ema = ema, cooldown = COOLDOWN, epoci = nr_epoci, scaderi_pe_epoca_medie = round(float(np.mean(pe_epoca)), 3), scaderi_pe_epoca_std = round(float(np.std(pe_epoca)), 3), scaderi_total_medie = round(float(np.mean(totaluri)), 2)))

    # PASUL 3!!!!
    # tabelele in terminal si in CSV, plus graficul
    afiseaza_tabel(rata, "rata_medie_pct", "rata_std_pct", "a) ALARME FALSE FARA COOLDOWN (% din pasi, medie +- std pe 3 seed-uri)", lambda v: f"{v:.2f}")
    afiseaza_tabel(scaderi, "scaderi_pe_epoca_medie", "scaderi_pe_epoca_std", f"b) SCADERI EFECTIVE PE EPOCA CU COOLDOWN {COOLDOWN} (medie +- std pe 3 seed-uri)", lambda v: f"{v:.2f}")

    salvare_tabel(rata, f"{OUT}/rata_alarme_fara_cooldown.csv")
    salvare_tabel(scaderi, f"{OUT}/scaderi_cooldown{COOLDOWN}.csv")
    plot_rata(rata, f"{OUT}/rata_alarme")

    # PASUL 4!!!!
    # compar cu AIMD de pe digits care a rulat cu thr 0.15, ema 0.98, cooldown 50
    congestii, nr_epoci, pasi = congestii_aimd_digits()
    fals = next(r for r in scaderi if r["dataset"] == "digits" and r["thr"] == 0.15 and r["ema"] == 0.98)
    print(f"\nCOMPARATIE DIGITS (thr 0.15, ema 0.98, cooldown {COOLDOWN})")
    print(f"  AIMD din rezultate/toy/: {congestii} congestii in {nr_epoci} epoci = {congestii / nr_epoci:.2f} pe epoca ({pasi} pasi)")
    print(f"  LR constant 0.01 (alarme false): {fals['scaderi_pe_epoca_medie']:.2f} +- {fals['scaderi_pe_epoca_std']:.2f} pe epoca")

    print(f"\ntabele si grafice salvate in {OUT}/")


if __name__ == "__main__":
    main()
