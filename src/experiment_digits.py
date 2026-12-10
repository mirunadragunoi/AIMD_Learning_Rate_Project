# fac un experiment pt schedulere --->>> un MLP pe setul digits din sklearn adica cele 1797 imagini cu cifre
# momentan vreau sa vad doar ca schedulerele se comporta ok

import argparse
import csv
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  
import numpy as np
import torch
import torch.nn as nn
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

from src.schedulers.congestion import make_scheduler

# setez parametrii pt experiment
OUT = "rezultate/toy"
EPOCI = 30
BATCH = 32
LR_MAX = 1.0
LR_MIN = 1e-4

# detectorul de congestie folosit de metodele TCP
# v1 = valorile implicite din congestion.py (D2) adica exact ce era pana acum, cu rezultatele in rezultate/toy
# v2 = D9 din decizii.md, cu rezultatele in rezultate/toy_v2 ca sa nu suprascriu v1 si sa le pot compara
# se alege cu --detector v1 sau v2, implicit v1
DETECTOARE = {
    "v1": {},
    "v2": dict(detector = "zscore", k = 3.0, confirmari = 2, ema = 0.98, cooldown = 50),
}
FOLDERE = {"v1": OUT, "v2": "rezultate/toy_v2"}


# parametrii pe care o sa i folosim pt fiecare metoda
# pe astia trebuie sa ii schimbam ca sa vedem ce se intampla

METODE = {
    "constant": {},
    "aimd": dict(alpha=2e-3, beta=0.5),
    "mimd": dict(gamma=1.02, beta=0.5),
    "aiad": dict(alpha=2e-3, delta=0.05),
    "reno": dict(alpha=2e-3, beta=0.5, ss_factor=1.1),
    "cubic": dict(beta=0.7, K=100, alpha=2e-3),
}


# fac functiile necesare

# seed ul 
def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

# incarc setul de date de la digits
def get_data(seed):
    x, y = load_digits(return_X_y=True)

    # am doar pixeli de la 0 la 16 deci ii aduc in 0 1
    x = x / 16.0

    # impart setul de date pt train si test
    x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, stratify=y, random_state=seed)

    # transform array ul numpy in tensor cum cere crossentropyloss
    t = lambda a, dt: torch.tensor(a, dtype=dt)

    return t(x_train, torch.float32), t(y_train, torch.long), t(x_test, torch.float32), t(y_test, torch.long)


# definesc clasa pt baseline ul in care LR e constant
class LRConstant:
    # o sa am aceeasi interfata aproximativ ca celelalte schedulere din congestion.py

    def __init__(self, optimizer, lr0):
        self.lr = lr0

    def on_batch_end(self, loss):
        # nu fac nimic aici pt ca lr ul ramane constant
        pass 

    # parametrul se numeste val_loss ca in interfata comuna din PLAN.md
    def on_epoch_end(self, val_loss):
        pass

    def get_lr(self):
        return self.lr

    def congestion_event(self):
        # un LR constant nu are niciodata congestie
        return False


# antrenarea modelului
def executa(metoda, lr0, seed=0, epoci = EPOCI, detector = "v1"):
    # antrenez un MLP de la zero cu schedulerul metoda si pornesc de la lr ul lr0
    # vreau la sf o lista de dictionare ca sa am unul pe pas de antrenare

    set_seed(seed)
    x_train, y_train, x_test, y_test = get_data(seed)

    # am 64 de intrari de la pixeli, 128 neuroni ascunzi cu relu si 10 iesiri (cate una per cifra)
    model = nn.Sequential(nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 10))

    # folosesc SGD cu momentum 0.9
    # lr e lr0 val de start iar schedulerul o s o suprascrie la fiecare pas
    opt = torch.optim.SGD(model.parameters(), lr=lr0, momentum=0.9)

    # aici o sa aleg schedulerul din METODE

    if metoda == "constant":
        scheduler = LRConstant(opt, lr0)
    else:
        scheduler = make_scheduler(metoda, opt, lr0, lr_min = LR_MIN, lr_max = LR_MAX, **METODE[metoda], **DETECTOARE[detector])

    # cross entropy ul --->> pierderea standard pt clasificarea cu mai multe clase
    pierdere_fn = nn.CrossEntropyLoss()

    # pt log uri si contorul de pasi
    randuri, pas = [], 0

    n = len(x_train)

    for epoca in range(epoci):
        # incep antrenarea pe o epoca
        model.train() 

        # mai amestec exemplele pt fiecare epoca ca sa am batch urile dif
        perm = torch.randperm(n)

        # parcurg datele de cate BATCH exemple adica 32
        for i in range(0, n, BATCH):
            index = perm[i:i + BATCH]

            # forward ul
            pierdere = pierdere_fn(model(x_train[index]), y_train[index])

            # sterg gradientii de la pasul anterior
            opt.zero_grad()

            # backward ul ca sa calculez gradientii
            pierdere.backward()

            # actualizez greutatile cu lr ul curent
            opt.step()

            # aici intervine abia schedulerul si primeste pierderea batch ului curent
            # tot el decide si lr ul pt pasul urmator adica creste sau scade daca vede congestie
            scheduler.on_batch_end(pierdere.item())

            # salvez in log uri pt pasul asta
            randuri.append(dict(method = metoda, dataset = "digits", model = "mlp", seed = seed, lr0 = lr0, step = pas, epoch = epoca, lr = scheduler.get_lr(), train_loss = pierdere.item(), val_loss = "", val_acc = "", congestion = int(scheduler.congestion_event())))

            pas += 1


        # fac evaluarea la final de epoca
        # aici setul de test este folosit ca validare
        model.eval()

        # nu mai calculez gradientii la evaluare
        with torch.no_grad():
            # predictiile pe tot setul
            out = model(x_test)

            valoare_pierdere = pierdere_fn(out, y_test).item()

            # clasa cu scorul cel mai mare
            valoare_acuratete = (out.argmax(1) == y_test).float().mean().item()

        # schedulerele noastre nu folosesc inca asta dar interfata o cere
        scheduler.on_epoch_end(valoare_pierdere)

        # completez valorile de validare pt ultimul rand al epocii
        randuri[-1]["val_loss"], randuri[-1]["val_acc"] = valoare_pierdere, valoare_acuratete

    return randuri


# salvez si fac graficele
def salvare_csv(randuri, cale):
    # scriu log ul intr un csv
    # numele coloanelor sunt cheile dictionarelor
    with open(cale, "w", newline="") as fisier:
        w = csv.DictWriter(fisier, fieldnames=list(randuri[0].keys()))
        w.writeheader()
        w.writerows(randuri)


def acuratete_finala(randuri):
    # calculez acuratetea de la ultima epoca
    # adica doar randurile unde acuratetea a fost completata --->> ultimul pas din fiecare epoca
    acurateti = [r["val_acc"] for r in randuri if r["val_acc"] != ""]
    acuratete = acurateti[-1]

    # daca antrenarea a explodat o consider 0
    return acuratete if acuratete == acuratete else 0.0

def plot_traiectorii(toate_randurile, cale):
    # fac cate un rand de grafice pt fiecare metoda

    fig, axes = plt.subplots(len(toate_randurile), 2, figsize=(12, 2.2 * len(toate_randurile)), sharex=True)
    for ax_row, (metoda, randuri) in zip(axes, toate_randurile.items()):
        pasi = [r["step"] for r in randuri]
        lrs = [r["lr"] for r in randuri]
        pierderi = [r["train_loss"] for r in randuri]

        # pasii la care a fost congestie
        eveniment = [r["step"] for r in randuri if r["congestion"]]   
 
        # in stanga pun lr ul si punctele pt congestii
        ax_row[0].plot(pasi, lrs, lw=1)
        ax_row[0].scatter(eveniment, [randuri[s]["lr"] for s in eveniment], s=8, c="red", zorder=3, label="congestie")
        ax_row[0].set_ylabel(f"{metoda}\nLR")
 
        # in dreapta pun loss ul
        ax_row[1].plot(pasi, pierderi, lw=0.5, alpha=0.7)
        ax_row[1].set_yscale("log")
        ax_row[1].set_ylabel("pierdere train")
        ax_row[1].set_title(f"acuratete finala = {acuratete_finala(randuri):.3f}, congestii = {len(eveniment)}", fontsize=9)
 
    axes[0][0].legend(loc="upper right", fontsize=8)
    axes[-1][0].set_xlabel("pas")
    axes[-1][1].set_xlabel("pas")
    fig.tight_layout()
    fig.savefig(cale, dpi=120)
    plt.close(fig)            


# experimentele efective

def main():

    # aleg detectorul din linia de comanda, implicit v1 ca pana acum
    parser = argparse.ArgumentParser(description = "experimentul de jucarie pe digits")
    parser.add_argument("--detector", choices = list(DETECTOARE), default = "v1")
    args = parser.parse_args()
    detector = args.detector
    OUT = FOLDERE[detector]

    os.makedirs(OUT, exist_ok=True)

    # EXPERIMENTUL 1!!!!
    # cum arata lr ul in timp pt fiecare metoda
    # toate metodele o sa porneasca de la acelasi lr0=0.01 si acelasi seed ca sa le pot compara

    print(" TRAIECTORII LA LR0 = 0.01")
    toate_randurile = {}

    for metoda in METODE:
        randuri = executa(metoda, lr0 = 0.01, detector = detector)
        salvare_csv(randuri, f"{OUT}/{metoda}_lr0.01_s0.csv")

        toate_randurile[metoda] = randuri
        print(f"{metoda:9s} acuratete = {acuratete_finala(randuri):.3f} congestii = {sum(r['congestion'] for r in randuri)}")

    plot_traiectorii(toate_randurile, f"{OUT}/traiectorii.png")


    # EXPERIMENTUL 2!!!!!!!!
    # sa observam sensibilitatea la lr ul initial
    # pornim adica de la un lr prost ales ca sa vedem cat de mult pierdem la fiecare metoda
    # pt fiecare metoda si fiecare lr9 rulez 3 seed uri si fac media cu deviatia standard

    print(" SENSIBILITATEA LA LR0 CU 3 SEED URI")
    lr0uri = [1e-4, 1e-3, 1e-2, 1e-1, 1.0]

    # pt fiecare metoda vr sa salvez media si std ul pt fiecare lr0
    sens = {}

    for metoda in METODE:
        sens[metoda] = []
        for lr0 in lr0uri:
            acurateti = [acuratete_finala(executa(metoda, lr0, seed=s, detector = detector)) for s in range(3)]
            sens[metoda].append((np.mean(acurateti), np.std(acurateti)))

        print(f"{metoda:9s} " + " ".join(f"{mu:.3f}+-{sd:.3f}" for mu, sd in sens[metoda]))

    # salvez si tabelul de sensibilitate ca CSV ca sa pot compara v1 cu v2 fara sa ma uit doar la grafic
    with open(f"{OUT}/sensibilitate.csv", "w", newline="") as fisier:
        w = csv.writer(fisier)
        w.writerow(["metoda", "lr0", "acuratete_medie", "acuratete_std"])
        for metoda, valori in sens.items():
            for lr0, (mu, sd) in zip(lr0uri, valori):
                w.writerow([metoda, lr0, round(float(mu), 4), round(float(sd), 4)])


    # fac si graficul de sensibilitate
    # sa am o linie pe metoda cu o banda +- std in jurul ei 
    fig, ax = plt.subplots(figsize=(7, 4))
    for metoda, valori in sens.items():
        mu = np.array([v[0] for v in valori])
        sd = np.array([v[1] for v in valori])
        ax.plot(lr0uri, mu, marker="o", label=metoda)
        ax.fill_between(lr0uri, mu - sd, mu + sd, alpha=0.15)
    ax.set_xscale("log")      
    ax.set_xlabel("lr0")
    ax.set_ylabel("acuratetea pe test")
    # la v2 scriu si detectorul in titlu, la v1 titlul ramane cel de pana acum
    titlu = "sensibilitate la LR-ul initial - digits cu MLP si 3 seed-uri"
    ax.set_title(titlu if detector == "v1" else titlu + " (detector v2)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(f"{OUT}/sensibilitate.png", dpi=120)
    print(f"\ngrafice salvate in {OUT}/")



if __name__ == "__main__":
    main()