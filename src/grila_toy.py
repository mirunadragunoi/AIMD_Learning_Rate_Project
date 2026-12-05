# rulez grila completa pe digits si salvez CSV-urile (experiment_digits.py nu le salveaza pt sensibilitate)
# 6 metode x 5 lr0 x 3 seed-uri = 90 de rulari, fiecare in formatul comun din PLAN.md
# nu modific experiment_digits.py (e al lui P4), doar ii import functiile
#
# rulare: python -m src.grila_toy [--out rezultate/toy_grila]

import argparse
import os

import numpy as np

from src.experiment_digits import METODE, acuratete_finala, executa, salvare_csv

LR0URI = [1e-4, 1e-3, 1e-2, 1e-1, 1.0]
SEEDURI = [0, 1, 2]


def main():
    parser = argparse.ArgumentParser(description="grila toy pe digits: metode x lr0 x seed-uri")
    parser.add_argument("--out", default="rezultate/toy_grila")
    args = parser.parse_args()
    os.makedirs(args.out, exist_ok=True)

    # la fel ca in experiment_digits.py: media si std (np.std, ddof=0) pe cele 3 seed-uri
    print("metoda    " + " ".join(f"{lr0:>13g}" for lr0 in LR0URI))
    for metoda in METODE:
        celule = []
        for lr0 in LR0URI:
            acurateti = []
            for seed in SEEDURI:
                randuri = executa(metoda, lr0, seed=seed)
                salvare_csv(randuri, f"{args.out}/{metoda}_lr{lr0}_s{seed}.csv")
                acurateti.append(acuratete_finala(randuri))
            celule.append(f"{np.mean(acurateti):.3f}+-{np.std(acurateti):.3f}")
        print(f"{metoda:9s} " + " ".join(f"{c:>13s}" for c in celule), flush=True)

    print(f"\nCSV-uri salvate in {args.out}/")


if __name__ == "__main__":
    main()
