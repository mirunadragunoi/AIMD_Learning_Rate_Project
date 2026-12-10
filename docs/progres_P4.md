# Progres P4 – notă de predare între sesiuni

Notă internă (nu intră în raport). Ultima actualizare: 10 dec.

## Gata

| Sarcină | Ce | Fișiere | Commit |
|---|---|---|---|
| A1 | dependențe lipsă: torchvision, pandas, datasets, transformers, sentence-transformers, pyyaml | `requirements.txt` | 7831da6 |
| A2 | jurnal de decizii: D1–D5 din PLAN.md (aprobat), D6–D7 propuneri P4 | `docs/decizii.md` | 27d2d0c |
| B1 | `on_batch_end(self, loss)`, `LRConstant.on_epoch_end(self, val_loss)` | `src/schedulers/congestion.py`, `src/experiment_digits.py` | 99aa867 |
| B2 | NaN/inf scade LR-ul și în cooldown, cooldown-ul repornește; test `test_nan_in_cooldown_scade_iar` | `congestion.py`, `teste/test_congestion.py`, `docs/decizii.md` | b644c8d |
| B3 | `parametri_pe_pas(params, pasi_pe_epoca)`: `alpha_epoca` → /pași; `cooldown_epoca`, `warmup_epoca`, `K_epoca` → ×pași, min 1; 3 teste | `congestion.py`, `teste/test_congestion.py` | b644c8d |
| B4 (cod) | `lr_range_test.py`: funcția generică, 2 candidați, modele temporare MLP/SmallCNN, CSV + PNG; argument `--nr_pasi` | `src/lr_range_test.py` | 3c99f23, 6336737 |
| B4 (sentiment) | range test pe tweet și imdb, cu o epocă și cu 1000 de pași; candidații trecuți în `decizii.md` | `rezultate/lr_range/` (4 CSV + 4 PNG), `docs/decizii.md` | următorul commit |

Teste: `python teste/test_congestion.py` → 13 teste trecute.
`.venv`: instalat `torchvision 0.29.2+cpu` (torch rămâne 2.15.0+cpu); `python -c "import src.data"` merge.

## B4 – neterminat

- [x] tweet și imdb (10 dec): embedding-uri în `date/embeddings/` (link Drive nou: https://drive.google.com/file/d/11lSYDL_iS1IpiHrkth8vjyIaKX-3zaZY/view). Dimensiuni: tweet 24.058 / 2.674 / 3.432 (376 pași/epocă la batch 64), imdb 22.413 / 2.491 / 24.678 (351 pași/epocă). Candidații sunt în `docs/decizii.md`.
- [ ] alegerea lui lr_max pentru sentiment, după grafice (P4).
- [ ] CIFAR-10 pe Colab (celulele de rulare sunt în conversația din 8 dec; pe scurt: clone, `pip install -r requirements.txt`, `python -m src.lr_range_test --dataset cifar10 --seed 0`, descărcare `rezultate/lr_range/`), apoi candidații în `decizii.md`.

Comenzi rulate (din rădăcina proiectului, cu `.venv` activat), sub un minut în total pe CPU:
```
python -m src.lr_range_test --dataset tweet
python -m src.lr_range_test --dataset imdb
python -m src.lr_range_test --dataset tweet --nr_pasi 1000
python -m src.lr_range_test --dataset imdb --nr_pasi 1000
```
Rezultate: `rezultate/lr_range/<dataset>_s0.csv/.png`, respectiv `<dataset>_s0_p1000.csv/.png`.

Fapt observat pe sentiment: nicio rulare nu a atins oprirea la 4 × minim (raport maxim/minim 1.53–3.05), deci toate au mers până la LR = 10.

Fapt observat pe digits (MLP, seed 0): cu netezire 0.98 și puțini pași, candidații ies deplasați spre LR mai mare.

| netezire | pași | (1) minim | (2) panta maximă |
|---|---|---|---|
| 0.98 | 300 | 0.93 | 0.11 |
| 0.98 | 1000 | 0.33 | 0.015 |
| 0.9 | 300 | 0.42 | 0.067 |
| 0.9 | 1000 | 0.31 | 0.015 |

## Decizii care așteaptă răspuns

| Ce | De la cine | Unde |
|---|---|---|
| D6 – NaN trece peste cooldown (deja implementat; se revine dacă nu e aprobat) | echipa | `docs/decizii.md` |
| D7 – oprire la primul NaN în `train.py` + cum se marchează divergența în CSV | P3, P1 | `docs/decizii.md` |
| motivările pentru D6, D7 | P4 | `docs/decizii.md` |
| batch-ul real de antrenare (range test-ul presupune 128 CIFAR, 64 sentiment) | P3 | `src/lr_range_test.py`, `BATCH_IMPLICIT` |
| lr_max final pentru tweet și imdb (candidații sunt deja în tabel) și pentru CIFAR (după Colab) | P4 | `docs/decizii.md` |
| `pyyaml` rămâne în requirements doar dacă P3 alege YAML pentru `configs/` | P3 | `requirements.txt` |

Probleme găsite la colegi (raportate, nereparate):
- P2: validarea din `notebooks/eda_cifar.ipynb` (`random_split`, ultimele 5.000) ≠ validarea din `src/data.py` (primele 5.000); 0 imagini comune → media/std din `data.py` includ validarea reală.
- P2: `get_embedding_loaders` are seed de amestecare fix (12345) dacă nu i se dă seed-ul rulării (`lr_range_test.py` îl dă).

## Data viitoare

1. **B5** – `src/analiza_alarme.py` (digits, LR constant, grilă thr × ema). Nu depinde de embedding-uri.
2. **B6** – `src/reglare_digits.py` (buget egal, alegere pe validare; METODE nu se schimbă fără confirmare).
3. **B7** – Vegas în `congestion.py` + 3 teste + rulare digits (regenerează `rezultate/toy/`).
4. **B8** – `src/figuri_schedulere.py`.
5. CIFAR-10 pe Colab + candidații în `decizii.md`; lr_max ales pentru toate trei seturile.

Când apare `src/models.py` (P3): se șterg `MLPTemporar` și `SmallCNNTemporar` din `lr_range_test.py` și se folosește modelul lui P3.
