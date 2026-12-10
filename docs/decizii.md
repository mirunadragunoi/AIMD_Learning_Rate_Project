# Jurnal de decizii

Orice decizie luată sau schimbată, cu data, valorile și statusul.
Status: **aprobat** (decis în echipă, intră în PLAN.md) · **propunere** (de confirmat cu echipa) · **înlocuit** (nu mai e valabil; se trece decizia nouă dedesubt).

Regula: nu ștergem rânduri. Dacă o decizie se schimbă, o marcăm „înlocuit” și adăugăm una nouă.

---

## Rezumat

| # | Data | Decizie | Cine | Status |
|---|---|---|---|---|
| D1 | 4 dec | Interfața comună de scheduler | echipa | aprobat |
| D2 | 4 dec | Semnalul de congestie v1 | echipa | aprobat |
| D3 | 4 dec | Formatul CSV de log | echipa | aprobat |
| D4 | 4 dec | Split de validare fix pentru CIFAR-10 | echipa | aprobat |
| D5 | 4 dec | Setup experimental (optimizer, seed-uri, grila lr0, lr_max comun) | echipa | aprobat |
| D6 | 8 dec | NaN/inf trece peste cooldown | P4 | propunere |
| D7 | 8 dec | În `train.py`, rularea se oprește la primul NaN și e marcată divergentă | P4 | propunere |

---

## Decizii preluate din PLAN.md

### D1 – Interfața comună de scheduler (4 dec, echipa, aprobat)

```python
class Scheduler:
    def __init__(self, optimizer, **params): ...
    def on_batch_end(self, loss: float): ...     # după fiecare optimizer.step()
    def on_epoch_end(self, val_loss: float): ... # după evaluarea pe validare
    def get_lr(self) -> float: ...
    def congestion_event(self) -> bool: ...      # True dacă la ultimul pas LR-ul a fost scăzut
```
- Construire după nume: `make_scheduler(name, optimizer, lr0, **params)`.
- Numele interfeței și parametrii constructorilor rămân în engleză: `alpha, beta, gamma, delta, thr, ema, cooldown, warmup, ss_factor, K, lr_min, lr_max`.

### D2 – Semnalul de congestie v1 (4 dec, echipa, aprobat)

| Parametru | Valoare |
|---|---|
| condiție | `batch_loss > EMA(loss) * (1 + thr)` sau loss NaN/inf |
| `thr` | 0.15 |
| `ema` | 0.98 |
| `cooldown` | 50 de pași după fiecare scădere |
| `warmup` | 20 de pași fără detectare |

### D3 – Formatul CSV de log (4 dec, echipa, aprobat)

- Un CSV per rulare: `rezultate/<dataset>/<method>_lr<lr0>_s<seed>.csv`
- Coloane: `method,dataset,model,seed,lr0,step,epoch,lr,train_loss,val_loss,val_acc,congestion`
- `val_loss`, `val_acc` doar pe ultimul rând al fiecărei epoci; `congestion` = 0/1.
- Coloane noi doar de comun acord, trecute în PLAN.md.

### D4 – Split de validare CIFAR-10 (4 dec, echipa, aprobat)

- 5.000 de imagini scoase din train-ul CIFAR-10 (rămân 45.000 pentru antrenare).
- Același split pentru toate rulările, cu seed separat de seed-ul rulării (`split_seed=12345` în `src/data.py`).
- Testul (10.000) se folosește doar pentru numerele finale.

### D5 – Setup experimental (4 dec, echipa, aprobat)

| Ce | Valoare |
|---|---|
| optimizer principal | SGD, momentum 0.9, weight decay 5e-4 |
| optimizer secundar | Adam (doar experiment secundar) |
| seed-uri | 0, 1, 2 |
| grila de sensibilitate | lr0 ∈ {1e-4, 1e-3, 1e-2, 1e-1, 1} |
| plafon | același `lr_max` (din LR range test) pentru AIMD & co. și OneCycle |

---

## Propuneri P4 (de confirmat cu echipa)

### D6 – NaN/inf trece peste cooldown (8 dec, P4, propunere)

- Comportament actual (`congestion.py`): un loss NaN/inf în timpul cooldown-ului e ignorat, iar LR-ul crește.
- Propunere: un loss NaN/inf produce întotdeauna o scădere, chiar și în cooldown; după scădere, cooldown-ul repornește.
- Implementat în `congestion.py` pe 8 dec (test: `test_nan_in_cooldown_scade_iar`). Dacă echipa nu aprobă, se revine.
- Motivare: *(de completat de P4)*

### D7 – Oprire la primul NaN în `train.py` (8 dec, P4, propunere)

- Propunere: la primul loss NaN/inf, `train.py` oprește rularea și o marchează ca divergentă.
- Afectează: `train.py` (P3), metrica „rulări divergente” din evaluare (P1).
- De stabilit cu P3 și P1: cum se marchează divergența în CSV (de ex. o coloană nouă, deci intră și în D3).
- Motivare: *(de completat de P4)*

---

## Rezultate pentru decizii (se completează pe parcurs)

### LR range test – sentiment (10 dec, P4, candidați; lr_max neales)

Setup: `python -m src.lr_range_test`, MLP temporar 384 → 256 → nr. clase, SGD (momentum 0.9, weight decay 5e-4), batch 64, seed 0, LR de la 1e-6 la 10 (exponențial), netezire EMA 0.98, oprire la NaN sau la loss netezit > 4 × minim.

| Set | Pași | (1) minim loss netezit | (2) panta maximă | loss netezit: start / minim / maxim | oprit înainte de LR = 10? | Grafic |
|---|---|---|---|---|---|---|
| tweet | 376 (1 epocă) | 1.79 | 1.02 | 1.090 / 0.952 / 1.453 | nu | `rezultate/lr_range/tweet_s0.png` |
| tweet | 1000 | 0.403 | 0.156 | 1.090 / 0.841 / 1.909 | nu | `rezultate/lr_range/tweet_s0_p1000.png` |
| imdb | 351 (1 epocă) | 1.38 | 0.417 | 0.691 / 0.593 / 1.015 | nu | `rezultate/lr_range/imdb_s0.png` |
| imdb | 1000 | 0.604 | 0.135 | 0.691 / 0.498 / 1.518 | nu | `rezultate/lr_range/imdb_s0_p1000.png` |

- Niciuna dintre rulări nu a atins condiția de oprire (raport maxim / minim: 1.53–3.05 < 4); toate au mers până la LR = 10.
- La 1000 de pași, ambii candidați ies mai mici decât la o epocă (tweet: 1.79 → 0.403 și 1.02 → 0.156; imdb: 1.38 → 0.604 și 0.417 → 0.135).
- lr_max pentru sentiment: *(de ales de P4)*

### LR range test – CIFAR-10

- *(de rulat pe Colab)*

<!-- B4: LR range test – valori candidate -->
<!-- B5: rata de alarme false -->
<!-- B6: reglarea cu buget egal -->
