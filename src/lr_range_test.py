# LR range test dupa Smith 2017 (Cyclical Learning Rates for Training Neural Networks)
# vreau sa aflu pana unde pot urca lr ul inainte ca antrenarea sa explodeze
# valoarea asta devine lr_max adica plafonul pt AIMD & co si max_lr pt OneCycle (acelasi pt toti ca sa fie corect)

# cum functioneaza
# pornesc cu un lr foarte mic si il inmultesc la fiecare pas cu acelasi factor deci creste exponential
# la inceput loss ul aproape nu se misca, apoi incepe sa scada repede, apoi la un moment dat explodeaza
# lr_max il aleg eu uitandu ma la grafic, putin inainte de explozie
# pe grafic marchez doi candidati: minimul loss ului netezit si locul unde loss ul scade cel mai abrupt

# rulare din radacina proiectului
#   python -m src.lr_range_test --dataset tweet
#   python -m src.lr_range_test --dataset imdb
#   python -m src.lr_range_test --dataset cifar10     (pe Colab cu GPU, descarca ~170 MB)
#   python -m src.lr_range_test --dataset tweet --nr_pasi 1000
# implicit se face o singura epoca adica atatia pasi cati batch uri are train ul
# cu --nr_pasi pot face mai multi pasi (loader ul o ia de la capat) ca sa aiba EMA ul timp sa urmareasca loss ul
# cu netezire 0.98 EMA ul ramane in urma cu ~50 de pasi deci la putini pasi candidatii ies mutati spre dreapta
# rezultatele ajung in rezultate/lr_range/<dataset>_s<seed>.csv si .png (cu _p<nr_pasi> in nume daca dau --nr_pasi)

import argparse
import csv
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn

from src.experiment_digits import set_seed

# setez parametrii pt range test
OUT = "rezultate/lr_range"

# de la 1e-6 la 10 adica 7 ordine de marime
LR_START = 1e-6
LR_END = 10.0

# EMA ul pt netezirea loss ului, ca la detectorul de congestie
NETEZIRE = 0.98

# ma opresc cand loss ul netezit trece de 4 ori peste minimul vazut pana atunci
OPRIRE = 4.0

# optimizerul din setup ul comun din PLAN.md
MOMENTUM = 0.9
WEIGHT_DECAY = 5e-4

# batch ul implicit pt fiecare set de date
# trebuie sa fie acelasi cu cel din antrenarea reala pt ca lr_max depinde de batch
BATCH_IMPLICIT = {"cifar10": 128, "tweet": 64, "imdb": 64}

# cate clase are fiecare set
NR_CLASE = {"cifar10": 10, "tweet": 3, "imdb": 2}


# MODELE TEMPORARE!!!!
# P3 inca nu a urcat src/models.py asa ca le definesc aici dupa descrierea din P3_pipeline_baseline.md
# cand apare models.py le sterg pe astea si folosesc construieste_model de acolo
# altfel range test ul s ar face pe alt model decat cel antrenat si lr_max n ar mai fi valabil

class MLPTemporar(nn.Module):
    # TEMPORAR pana la models.py
    # pt sentiment: embedding ul de 384 de dimensiuni de la MiniLM -> 256 neuroni ascunsi cu relu -> nr de clase

    def __init__(self, nr_clase, intrare = 384, ascuns = 256):
        super().__init__()
        self.retea = nn.Sequential(nn.Linear(intrare, ascuns), nn.ReLU(), nn.Linear(ascuns, nr_clase))

    def forward(self, x):
        return self.retea(x)


class SmallCNNTemporar(nn.Module):
    # TEMPORAR pana la models.py
    # pt cifar: 3 blocuri conv cu 32 -> 64 -> 128 de canale fiecare cu relu si maxpool
    # fiecare maxpool injumatateste imaginea deci 32x32 -> 16x16 -> 8x8 -> 4x4

    def __init__(self, nr_clase = 10):
        super().__init__()

        # padding 1 la kernel 3 pastreaza dimensiunea, doar maxpool ul o micsoreaza
        def bloc(intrare, iesire):
            return nn.Sequential(nn.Conv2d(intrare, iesire, 3, padding = 1), nn.ReLU(), nn.MaxPool2d(2))

        self.trasaturi = nn.Sequential(bloc(3, 32), bloc(32, 64), bloc(64, 128))

        # la final am 128 de canale pe 4x4 deci 128 * 4 * 4 = 2048 de valori
        self.clasificator = nn.Linear(128 * 4 * 4, nr_clase)

    def forward(self, x):
        return self.clasificator(self.trasaturi(x).flatten(1))


# fac functiile necesare

def lr_range_test(model, loader, optimizer, lr_start = LR_START, lr_end = LR_END, nr_pasi = None, netezire = NETEZIRE, device = "cpu"):
    # antrenez modelul cu un lr care creste exponential la fiecare pas
    # intorc 3 liste de aceeasi lungime: lr ul folosit la fiecare pas, loss ul brut si loss ul netezit

    # implicit fac o epoca adica atatia pasi cati batch uri are loader ul
    if nr_pasi is None:
        nr_pasi = len(loader)

    # factorul cu care inmultesc lr ul la fiecare pas ca sa ajung exact la lr_end in nr_pasi
    # de ex de la 1e-6 la 10 in 352 de pasi: (10 / 1e-6) ** (1 / 351) = 1e7 ** (1 / 351) = ~1.047 adica +4.7% pe pas
    factor = (lr_end / lr_start) ** (1 / max(nr_pasi - 1, 1))

    pierdere_fn = nn.CrossEntropyLoss()
    model.to(device)
    model.train()

    lrs, brut, netezit = [], [], []
    medie = 0.0
    minim = math.inf

    # daca vreau mai multi pasi decat are o epoca iau loader ul de la capat
    iterator = iter(loader)

    for pas in range(nr_pasi):
        try:
            x, y = next(iterator)
        except StopIteration:
            iterator = iter(loader)
            x, y = next(iterator)

        x, y = x.to(device), y.to(device)

        # lr ul pt pasul asta, scris direct in optimizer
        lr = lr_start * factor ** pas
        for grup in optimizer.param_groups:
            grup["lr"] = lr

        # pasul normal de antrenare in aceeasi ordine ca in experiment_digits
        pierdere = pierdere_fn(model(x), y)
        optimizer.zero_grad()
        pierdere.backward()
        optimizer.step()

        valoare = pierdere.item()

        # daca a explodat de tot nu mai are rost sa continui
        if math.isnan(valoare) or math.isinf(valoare):
            break

        # EMA ul loss ului ca la detectorul de congestie
        medie = netezire * medie + (1 - netezire) * valoare

        # corectia de bias: medie porneste de la 0 deci la primii pasi e mult prea mica
        # o impart la 1 - 0.98 ** (pas + 1), de ex la primul pas 1 - 0.98 = 0.02 deci 0.02 * loss / 0.02 = loss
        valoare_netezita = medie / (1 - netezire ** (pas + 1))

        lrs.append(lr)
        brut.append(valoare)
        netezit.append(valoare_netezita)

        # ma opresc cand loss ul netezit trece de 4 ori peste cel mai bun de pana acum
        # dupa punctul asta curba nu mai spune nimic util si doar pierd timp
        minim = min(minim, valoare_netezita)
        if valoare_netezita > OPRIRE * minim:
            break

    return lrs, brut, netezit


def candidati(lrs, netezit):
    # intorc cei doi candidati pt lr_max fara sa aleg intre ei
    # (1) lr ul la care loss ul netezit e minim
    # (2) lr ul la care loss ul netezit scade cel mai abrupt

    lrs = np.array(lrs)
    netezit = np.array(netezit)

    # (1) minimul
    i_minim = int(np.argmin(netezit))

    # (2) panta fata de log10(lr) pt ca axa e logaritmica
    # caut doar pana la minim pt ca dupa el loss ul creste si nu ma intereseaza
    if i_minim >= 2:
        panta = np.gradient(netezit[:i_minim + 1], np.log10(lrs[:i_minim + 1]))
        # panta cea mai negativa adica scaderea cea mai abrupta
        i_abrupt = int(np.argmin(panta))
    else:
        # prea putine puncte ca sa calculez o panta
        i_abrupt = i_minim

    return float(lrs[i_minim]), float(lrs[i_abrupt])


# incarc datele

def get_loader(dataset, batch, seed):
    # importul e aici si nu sus pt ca src/data.py importa torchvision
    # asa pot folosi lr_range_test si fara torchvision instalat, de ex pe date false
    from src.data import get_cifar10_loaders, get_embedding_loaders

    if dataset == "cifar10":
        train_loader, _, _ = get_cifar10_loaders(batch_size = batch)
    else:
        # dau seed ul rularii ca ordinea batch urilor sa depinda de el
        train_loader, _, _ = get_embedding_loaders(dataset, batch_size = batch, seed = seed)

    # range test ul il fac doar pe train ca sa nu ating validarea si testul
    return train_loader


# salvez si fac graficul

def salvare_csv(lrs, brut, netezit, cale):
    with open(cale, "w", newline="") as fisier:
        w = csv.writer(fisier)
        w.writerow(["lr", "loss_brut", "loss_netezit"])
        w.writerows(zip(lrs, brut, netezit))


def plot_range(lrs, brut, netezit, lr_minim, lr_abrupt, titlu, cale):
    fig, ax = plt.subplots(figsize = (7, 4))

    # loss ul brut e foarte zgomotos deci il pun deschis in spate
    ax.plot(lrs, brut, lw = 0.5, alpha = 0.3, label = "loss brut")
    ax.plot(lrs, netezit, lw = 1.5, label = "loss netezit")

    # cei doi candidati ca linii verticale
    ax.axvline(lr_minim, color = "red", ls = "--", label = f"(1) minim netezit: {lr_minim:.2e}")
    ax.axvline(lr_abrupt, color = "green", ls = "--", label = f"(2) panta maxima: {lr_abrupt:.2e}")

    ax.set_xscale("log")

    # tai axa y ca explozia de la final sa nu striveasca restul curbei
    # sus las loss ul de la inceput plus o margine, jos putin sub minim
    sus = max(netezit[0], min(netezit)) * 1.3
    jos = min(netezit) * 0.9
    ax.set_ylim(jos, sus)

    ax.set_xlabel("learning rate (log)")
    ax.set_ylabel("loss pe train")
    ax.set_title(titlu)
    ax.legend(fontsize = 8)
    fig.tight_layout()
    fig.savefig(cale, dpi = 120)
    plt.close(fig)


# experimentul efectiv

def main():
    parser = argparse.ArgumentParser(description = "LR range test (Smith 2017)")
    parser.add_argument("--dataset", choices = ["tweet", "imdb", "cifar10"], required = True)
    parser.add_argument("--batch", type = int, default = None, help = "implicit 128 pt cifar10 si 64 pt sentiment")
    parser.add_argument("--seed", type = int, default = 0)
    parser.add_argument("--nr_pasi", type = int, default = None, help = "implicit o epoca; de ex 1000 pt o curba mai precisa")
    args = parser.parse_args()

    batch = args.batch or BATCH_IMPLICIT[args.dataset]
    device = "cuda" if torch.cuda.is_available() else "cpu"
    os.makedirs(OUT, exist_ok = True)

    set_seed(args.seed)
    loader = get_loader(args.dataset, batch, args.seed)

    # modelul temporar potrivit pt setul de date
    if args.dataset == "cifar10":
        model = SmallCNNTemporar(NR_CLASE["cifar10"])
    else:
        model = MLPTemporar(NR_CLASE[args.dataset])

    # SGD cu momentum si weight decay ca in setup ul comun
    # lr ul de aici nu conteaza pt ca il suprascrie range test ul la fiecare pas
    opt = torch.optim.SGD(model.parameters(), lr = LR_START, momentum = MOMENTUM, weight_decay = WEIGHT_DECAY)

    # cati pasi fac in total: implicit o epoca
    nr_pasi = args.nr_pasi or len(loader)

    print(f"range test pe {args.dataset} | batch {batch} | seed {args.seed} | {len(loader)} pasi pe epoca | {nr_pasi} pasi in total | {device}")
    lrs, brut, netezit = lr_range_test(model, loader, opt, nr_pasi = nr_pasi, device = device)

    lr_minim, lr_abrupt = candidati(lrs, netezit)
    print(f"oprit dupa {len(lrs)} pasi la lr = {lrs[-1]:.2e}")
    print(f"candidat (1) minimul loss ului netezit: lr = {lr_minim:.2e} (loss {min(netezit):.4f})")
    print(f"candidat (2) panta cea mai abrupta:     lr = {lr_abrupt:.2e}")

    # daca dau --nr_pasi pun asta si in nume ca sa nu suprascriu rularea de o epoca
    nume = f"{OUT}/{args.dataset}_s{args.seed}"
    if args.nr_pasi:
        nume += f"_p{args.nr_pasi}"

    salvare_csv(lrs, brut, netezit, f"{nume}.csv")
    plot_range(lrs, brut, netezit, lr_minim, lr_abrupt, f"LR range test - {args.dataset} (batch {batch}, seed {args.seed}, {nr_pasi} pasi)", f"{nume}.png")
    print(f"salvat in {nume}.csv si {nume}.png")


if __name__ == "__main__":
    main()
