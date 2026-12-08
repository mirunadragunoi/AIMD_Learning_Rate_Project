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

<!-- B4: LR range test – valori candidate -->
<!-- B5: rata de alarme false -->
<!-- B6: reglarea cu buget egal -->
