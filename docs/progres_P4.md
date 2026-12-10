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
| B4 (sentiment) | range test pe tweet și imdb, cu o epocă și cu 1000 de pași | `rezultate/lr_range/` (tweet, imdb: 4 CSV + 4 PNG), `docs/decizii.md` | afc32e1 |
| B4 (CIFAR-10) | range test pe Colab (batch 128, 1000 de pași, oprit la pasul 762); puncte din CSV + simularea detectorului | `rezultate/lr_range/cifar10_s0_p1000.*`, `docs/decizii.md` | următorul commit |
| B4 (decizii) | D8: `lr_sigur` / `lr0*` (CIFAR 0.1 / 0.03; tweet, imdb 0.2 / 0.05), OneCycle `max_lr` = `lr_sigur`, plafon TCP 1.0, `alpha_epoca` = 0.1; regula de plafon din PLAN.md schimbată | `docs/decizii.md`, `docs/PLAN.md` | următorul commit |

Teste: `python teste/test_congestion.py` → 13 teste trecute.
`.venv`: instalat `torchvision 0.29.2+cpu` (torch rămâne 2.15.0+cpu); `python -c "import src.data"` merge.
Embedding-uri: în `date/embeddings/` (link Drive: https://drive.google.com/file/d/11lSYDL_iS1IpiHrkth8vjyIaKX-3zaZY/view). Dimensiuni train / val / test: tweet 24.058 / 2.674 / 3.432 (376 pași/epocă la batch 64), imdb 22.413 / 2.491 / 24.678 (351 pași/epocă).

**B4 e complet** (sentiment + CIFAR-10 + decizia D8).

## Fapte de reținut din B4

- Cu netezire 0.98 și puțini pași, candidații ies deplasați spre LR mai mare (digits, tweet, imdb). Pe sentiment, la 1000 de pași candidații sunt de 2–6 ori mai mici decât la o epocă.
- Pe sentiment, nicio rulare nu a atins oprirea la 4 × minim; toate au mers până la LR = 10.
- Pe CIFAR-10, detectorul v1 (EMA 0.98, thr 0.15, warmup 20, fără cooldown) simulat pe loss-ul brut: 0 alarme înainte de minim; prima alarmă la pasul 746 (LR 0.169), cu 15 pași înaintea saltului brusc de la pasul 761 (LR 0.215).

## Decizii care așteaptă răspuns

| Ce | De la cine | Unde |
|---|---|---|
| D8 – de anunțat echipei (mai ales P3: `max_lr` la OneCycle, plafon 1.0 pentru TCP, `alpha_epoca` = 0.1 în `configs/`) | echipa | `docs/decizii.md`, `docs/PLAN.md` |
| D6 – NaN trece peste cooldown (deja implementat; se revine dacă nu e aprobat) | echipa | `docs/decizii.md` |
| D7 – oprire la primul NaN în `train.py` + cum se marchează divergența în CSV (D8 se bazează pe ea) | P3, P1 | `docs/decizii.md` |
| motivările pentru D6, D7 | P4 | `docs/decizii.md` |
| batch-ul real de antrenare (range test-ul a folosit 128 CIFAR, 64 sentiment; `lr_sigur` e valabil doar pentru aceste batch-uri) | P3 | `src/lr_range_test.py`, `BATCH_IMPLICIT` |
| `pyyaml` rămâne în requirements doar dacă P3 alege YAML pentru `configs/` | P3 | `requirements.txt` |

Probleme găsite la colegi (raportate, nereparate):
- P2: validarea din `notebooks/eda_cifar.ipynb` (`random_split`, ultimele 5.000) ≠ validarea din `src/data.py` (primele 5.000); 0 imagini comune → media/std din `data.py` includ validarea reală.
- P2: `get_embedding_loaders` are seed de amestecare fix (12345) dacă nu i se dă seed-ul rulării (`lr_range_test.py` îl dă).

## Data viitoare

1. **B5** – `src/analiza_alarme.py` (digits, LR constant, grilă thr × ema). Nu depinde de nimeni.
2. **B6** – `src/reglare_digits.py` (buget egal, alegere pe validare; METODE nu se schimbă fără confirmare).
3. **B7** – Vegas în `congestion.py` + 3 teste + rulare digits (regenerează `rezultate/toy/`).
4. **B8** – `src/figuri_schedulere.py`.

Când apare `src/models.py` (P3): se șterg `MLPTemporar` și `SmallCNNTemporar` din `lr_range_test.py`; dacă SmallCNN-ul lui P3 diferă de cel temporar, range test-ul pe CIFAR se repetă.
