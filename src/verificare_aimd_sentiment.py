# verificare: cum se comporta AIMD real pe sentiment cu detectorul D9
# din range test si din compara_detectoare stiu ca detectorul D9 nu semnaleaza sub LR 1.0 pe sentiment
# intrebarea e ce face AIMD intr o antrenare adevarata: urca pana la plafonul 1.0 si ramane acolo? si cat pierde din acuratete?

# ce rulez (tweet si imdb, 20 de epoci, 3 seed uri, MLPTemporar, batch 64, SGD momentum 0.9 si wd 5e-4)
# - AIMD cu D9, lr0 = 0.05, plafon lr_max = 1.0, alpha_epoca = 0.2 (D8)
# - ablatia: acelasi AIMD dar cu plafonul lr_max = lr_sigur = 0.2
# - pt comparatie rularile cu LR constant 0.05 si 0.2 din B5 (din rezultate/alarme/rulari/, nu le refac)

# ce raportez pt fiecare
# - acuratetea pe validare la ultima epoca (medie +- std pe 3 seed uri)
# - congestii pe epoca
# - LR ul mediu din ultimele 5 epoci
# - procentul de pasi petrecuti la plafon

# rulare din radacina proiectului (embedding urile trebuie sa fie in date/embeddings/)
#   python -m src.verificare_aimd_sentiment
# rularile deja salvate in rezultate/verificare_sentiment/ nu se mai refac, doar se recitesc

import csv
import os

import numpy as np
import torch
import torch.nn as nn

from src.analiza_alarme import salvare_tabel
from src.experiment_digits import DETECTOARE, salvare_csv, set_seed
from src.lr_range_test import MLPTemporar
from src.schedulers.congestion import make_scheduler, parametri_pe_pas

# setez parametrii pt verificare
OUT = "rezultate/verificare_sentiment"
SETURI = ["tweet", "imdb"]
SEEDURI = [0, 1, 2]
EPOCI = 20
BATCH = 64
NR_CLASE = {"tweet": 3, "imdb": 2}

# optimizerul din setup ul comun din PLAN.md
MOMENTUM = 0.9
WEIGHT_DECAY = 5e-4

# valorile din D8 pt sentiment
LR0 = 0.05
ALPHA_EPOCA = 0.2

# variantele de AIMD: numele din coloana method si plafonul
# aimd = plafon 1.0 (D8), aimd_plafon_sigur = ablatia cu plafonul la lr_sigur
VARIANTE = {"aimd": 1.0, "aimd_plafon_sigur": 0.2}

# rularile cu LR constant din B5 cu care compar
CONSTANTE = [0.05, 0.2]

# cate epoci de la final iau pt LR ul mediu
ULTIMELE_EPOCI = 5


# fac functiile necesare

def executa_aimd(dataset, metoda, seed):
    # antrenez MLP ul temporar cu AIMD si detectorul D9 si intorc randurile in formatul comun din PLAN.md
    # bucla e la fel ca executa_embedding din analiza_alarme.py, doar ca are scheduler

    # importul e aici pt ca src/data.py are nevoie de torchvision si de embedding urile descarcate
    from src.data import get_embedding_loaders

    set_seed(seed)

    # dau seed ul rularii la loader ca ordinea batch urilor sa difere intre seed uri
    train_loader, val_loader, _ = get_embedding_loaders(dataset, batch_size = BATCH, seed = seed)

    model = MLPTemporar(NR_CLASE[dataset])
    opt = torch.optim.SGD(model.parameters(), lr = LR0, momentum = MOMENTUM, weight_decay = WEIGHT_DECAY)

    # alpha_epoca convertit pe pas cu nr de pasi din epoca
    # de ex pe tweet 376 de pasi: 0.2 / 376 = ~5.3e-4 pe pas
    parametri = parametri_pe_pas({"alpha_epoca": ALPHA_EPOCA}, len(train_loader))

    # AIMD cu plafonul variantei si detectorul D9
    scheduler = make_scheduler("aimd", opt, LR0, lr_max = VARIANTE[metoda], **parametri, **DETECTOARE["v2"])

    pierdere_fn = nn.CrossEntropyLoss()
    randuri, pas = [], 0

    for epoca in range(EPOCI):
        model.train()

        for x, y in train_loader:
            # ordinea din PLAN.md: zero_grad, backward, step, apoi schedulerul
            pierdere = pierdere_fn(model(x), y)
            opt.zero_grad()
            pierdere.backward()
            opt.step()
            scheduler.on_batch_end(pierdere.item())

            randuri.append(dict(method = metoda, dataset = dataset, model = "mlp", seed = seed, lr0 = LR0, step = pas, epoch = epoca, lr = scheduler.get_lr(), train_loss = pierdere.item(), val_loss = "", val_acc = "", congestion = int(scheduler.congestion_event())))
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

        scheduler.on_epoch_end(total_pierdere / n)
        randuri[-1]["val_loss"], randuri[-1]["val_acc"] = total_pierdere / n, corecte / n

    return randuri


def obtine_aimd(dataset, metoda, seed):
    # daca rularea e deja salvata o recitesc, altfel o fac si o salvez
    cale = f"{OUT}/{dataset}/{metoda}_lr{LR0}_s{seed}.csv"

    if os.path.exists(cale):
        with open(cale, newline = "") as fisier:
            randuri = list(csv.DictReader(fisier))
        print(f"  recitit {cale}")
    else:
        randuri = executa_aimd(dataset, metoda, seed)
        os.makedirs(os.path.dirname(cale), exist_ok = True)
        salvare_csv(randuri, cale)
        print(f"  antrenat si salvat {cale}")

    return randuri


def masuri(randuri, plafon):
    # din randurile unei rulari scot cele 4 masuri

    lrs = np.array([float(r["lr"]) for r in randuri])
    epoci = np.array([int(r["epoch"]) for r in randuri])
    nr_epoci = epoci.max() + 1

    # acuratetea pe validare la ultima epoca
    acuratete = float([r["val_acc"] for r in randuri if r["val_acc"] != ""][-1])

    # congestii pe epoca, de ex 40 in 20 de epoci = 2 pe epoca
    congestii = sum(int(r["congestion"]) for r in randuri) / nr_epoci

    # LR ul mediu din ultimele 5 epoci adica epocile 15-19
    lr_final = float(lrs[epoci >= nr_epoci - ULTIMELE_EPOCI].mean())

    # procentul de pasi la plafon, cu o toleranta mica pt erorile de rotunjire
    la_plafon = 100 * float((lrs >= plafon - 1e-9).mean())

    return acuratete, congestii, lr_final, la_plafon


# verificarea efectiva

def main():
    os.makedirs(OUT, exist_ok = True)

    print("RULARI AIMD CU DETECTORUL D9")
    tabel = []

    for dataset in SETURI:
        # 1. AIMD cu plafon 1.0 si ablatia cu plafon 0.2
        for metoda, plafon in VARIANTE.items():
            valori = [masuri(obtine_aimd(dataset, metoda, s), plafon) for s in SEEDURI]
            tabel.append((dataset, metoda, plafon, valori))

        # 2. LR constant din B5, recitit din rezultate/alarme/rulari/ (trebuie sa existe, vezi analiza_alarme.py)
        for lr in CONSTANTE:
            valori = []
            for s in SEEDURI:
                with open(f"rezultate/alarme/rulari/{dataset}/constant_lr{lr}_s{s}.csv", newline = "") as fisier:
                    randuri = list(csv.DictReader(fisier))
                # la LR constant LR ul e mereu chiar plafonul lui
                valori.append(masuri(randuri, lr))
            tabel.append((dataset, f"constant_{lr}", lr, valori))

    # tabelul in terminal si in CSV
    print(f"\n  {'set':6s} {'metoda':18s} {'plafon':>6s} | {'acuratete val':>15s} | {'congestii/ep':>13s} | {'LR mediu ult. 5 ep':>19s} | {'% pasi la plafon':>17s}")
    randuri_csv = []
    for dataset, metoda, plafon, valori in tabel:
        v = np.array(valori)
        medie, std = v.mean(axis = 0), v.std(axis = 0)
        print(f"  {dataset:6s} {metoda:18s} {plafon:>6} | {medie[0]:.3f} +- {std[0]:.3f}   | {medie[1]:5.2f} +- {std[1]:4.2f} | {medie[2]:7.3f} +- {std[2]:6.3f}  | {medie[3]:6.1f} +- {std[3]:5.1f}")
        randuri_csv.append(dict(dataset = dataset, metoda = metoda, plafon = plafon,
                                acuratete_medie = round(float(medie[0]), 4), acuratete_std = round(float(std[0]), 4),
                                congestii_pe_epoca_medie = round(float(medie[1]), 3), congestii_pe_epoca_std = round(float(std[1]), 3),
                                lr_mediu_ultimele_5_epoci = round(float(medie[2]), 4), lr_mediu_std = round(float(std[2]), 4),
                                procent_pasi_la_plafon = round(float(medie[3]), 2), procent_pasi_la_plafon_std = round(float(std[3]), 2)))

    salvare_tabel(randuri_csv, f"{OUT}/rezumat.csv")
    print(f"\nrezumat salvat in {OUT}/rezumat.csv")


if __name__ == "__main__":
    main()
