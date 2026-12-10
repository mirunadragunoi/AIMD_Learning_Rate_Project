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
| D8 | 10 dec | `lr_sigur`, `lr0*` și `alpha_epoca` (CIFAR-10 0.1, sentiment 0.2) din LR range test; plafon: `lr_sigur` pentru OneCycle, 1.0 pentru schedulerele TCP (înlocuiește plafonul comun din D5) | P4 | decis de P4, de anunțat echipei |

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
| plafon | ~~același `lr_max` (din LR range test) pentru AIMD & co. și OneCycle~~ – **înlocuit** de D8 (10 dec) |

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

### LR range test – sentiment (10 dec, P4)

Setup: `python -m src.lr_range_test`, MLP temporar 384 → 256 → nr. clase, SGD (momentum 0.9, weight decay 5e-4), batch 64, seed 0, LR de la 1e-6 la 10 (exponențial), netezire EMA 0.98, oprire la NaN sau la loss netezit > 4 × minim.

| Set | Pași | (1) minim loss netezit | (2) panta maximă | loss netezit: start / minim / maxim | oprit înainte de LR = 10? | Grafic |
|---|---|---|---|---|---|---|
| tweet | 376 (1 epocă) | 1.79 | 1.02 | 1.090 / 0.952 / 1.453 | nu | `rezultate/lr_range/tweet_s0.png` |
| tweet | 1000 | 0.403 | 0.156 | 1.090 / 0.841 / 1.909 | nu | `rezultate/lr_range/tweet_s0_p1000.png` |
| imdb | 351 (1 epocă) | 1.38 | 0.417 | 0.691 / 0.593 / 1.015 | nu | `rezultate/lr_range/imdb_s0.png` |
| imdb | 1000 | 0.604 | 0.135 | 0.691 / 0.498 / 1.518 | nu | `rezultate/lr_range/imdb_s0_p1000.png` |

- Niciuna dintre rulări nu a atins condiția de oprire (raport maxim / minim: 1.53–3.05 < 4); toate au mers până la LR = 10.
- La 1000 de pași, ambii candidați ies mai mici decât la o epocă (tweet: 1.79 → 0.403 și 1.02 → 0.156; imdb: 1.38 → 0.604 și 0.417 → 0.135).
**Decizie (10 dec, decis de P4):**
- `lr_sigur` = 0.2 (tweet și imdb): minimul netezit e la 0.40 (tweet) și 0.60 (imdb), dar EMA-ul 0.98 întârzie ~50 de pași ≈ 0.35 ordine de mărime ≈ factor 2, deci minimul real e pe la 0.2–0.3; instabilitatea începe pe la ~1, treptat.
- `lr0*` = 0.05 (~1/4 din `lr_sigur`, recomandarea Smith 2017 pentru LR-ul de bază).

**Detectorul simulat pe sentiment (10 dec, P4):** aceeași simulare ca la CIFAR-10 (EMA 0.98 pornit de la primul loss, comparare cu EMA-ul de dinainte de pas, `thr` = 0.15, `warmup` = 20, fără cooldown), pe loss-ul brut din `tweet_s0_p1000.csv` și `imdb_s0_p1000.csv` (LR ×1.0163 pe pas).

| | tweet | imdb |
|---|---|---|
| minimul loss-ului netezit | pasul 800, LR 0.403 | pasul 825, LR 0.604 |
| alarme în total (1000 de pași) | 78 | 82 |
| alarme înainte de minim (alarme false) | 2 din 781 de pași verificați: pașii 771 (LR 0.253), 791 (LR 0.349) | 7 din 806: pașii 766, 770, 772, 776, 791, 811, 813 (LR 0.233–0.497) |
| prima alarmă oricând | pasul 771, LR 0.253 | pasul 766, LR 0.233 |
| prima alarmă după minim | pasul 801, LR 0.410 (loss brut 1.006) | pasul 826, LR 0.613 (loss brut 0.652) |
| primul loss brut peste nivelul ghicitului după minim | pasul 821, LR 0.566 (> ln 3 = 1.099) | pasul 846, LR 0.847 (> ln 2 = 0.693) |

Densitatea alarmelor pe benzi de LR (procent din pașii benzii; în paranteză: nr. de pași):

| Bandă de LR | tweet | imdb |
|---|---|---|
| [0.01, 0.1) | 0% (143) | 0% (143) |
| [0.1, 0.3) | 1.5% (68) | 5.9% (68) |
| [0.3, 0.5) | 12.5% (32) | 9.4% (32) |
| [0.5, 0.7) | 33.3% (21) | 23.8% (21) |
| [0.7, 1.0) | 22.7% (22) | 40.9% (22) |
| [1.0, 1.5) | 12.0% (25) | 20.0% (25) |
| [1.5, 2.0) | 44.4% (18) | 33.3% (18) |
| **[0.3, 2.0) total** | **22.9%** (27 din 118) | **23.7%** (28 din 118) |
| [2.0, 5.0) | 29.8% (57) | 43.9% (57) |
| [5.0, 10] | 76.7% (43) | 58.1% (43) |

- Sub LR 0.23 nu apare nicio alarmă pe niciunul dintre seturi (pașii 20–765).
- Spre deosebire de CIFAR-10 (0 alarme înainte de minim, apoi aproape fiecare pas), pe sentiment alarmele încep înainte de minim, la LR ≈ 0.23–0.25, și cresc treptat ca densitate.
- Simularea e pe un LR care crește exponențial, fără scăderi; într-o rulare AIMD reală, după o scădere loss-ul și EMA-ul arată altfel.

### LR range test – CIFAR-10 (10 dec, P4)

Setup: rulat pe Colab (GPU), SmallCNN temporar (32 → 64 → 128 canale, apoi 2048 → 10), SGD (momentum 0.9, weight decay 5e-4), batch 128, seed 0, `--nr_pasi 1000` (LR ×1.0163 pe pas), netezire EMA 0.98. Oprit după 763 de pași (pașii 0–762), la LR = 0.218, pentru că loss-ul netezit (12.31) a depășit 4 × minim (4 × 1.761 = 7.04). Fișiere: `rezultate/lr_range/cifar10_s0_p1000.csv`, `.png`.

Puncte citite din CSV:

| Punct | Pas | LR | Loss brut | Loss netezit |
|---|---|---|---|---|
| (2) panta maximă | 606 | 0.0176 | 1.723 | 1.971 |
| (1) minimul loss-ului netezit | 710 | 0.0944 | 1.705 | 1.761 |
| primul loss brut > 2.0 după minim | 746 | 0.169 | 2.074 | 1.784 |
| primul loss brut > ln(10) = 2.303 (nivelul ghicitului la 10 clase) | 752 | 0.186 | 2.507 | 1.836 |
| saltul brusc (loss brut ×6.8 într-un pas) | 761 | 0.215 | 23.74 | 2.372 |
| ultimul pas | 762 | 0.218 | 499.1 | 12.31 |

- Între pașii 710 și 745 (LR 0.094–0.166), loss-ul brut rămâne între 1.60 și 1.97, iar cel netezit între 1.761 și 1.781.

Detectorul din `congestion.py` simulat pe loss-ul brut (EMA 0.98 pornit de la primul loss, comparare cu EMA-ul de dinainte de pas, `thr` = 0.15, `warmup` = 20, fără cooldown):

- 12 alarme în total, **0 înainte de minim** (pașii 20–710).
- Prima alarmă: pasul 746, LR = 0.169 (loss 2.074 > prag 2.045 = 1.778 × 1.15), adică primul pas cu loss brut > 2.0.
- Asta e cu **15 pași înaintea saltului brusc** (pasul 761, LR 0.215); LR-ul a crescut între ele cu un factor de 0.215 / 0.169 ≈ 1.27.
- După prima alarmă, detectorul semnalează 11 din cei 16 pași rămași (746–749, 752, 753, 755, 757, 759–762).

**Decizie (10 dec, decis de P4):**
- `lr_sigur` = 0.1: zona de învățare e ~2e-3 – 5e-2, platoul ~5e-2 – 0.17, limita abruptă la ~0.17, explozia la ~0.21; 0.1 e sub limită cu un factor de ~1.7 (0.17 / 0.1).
- `lr0*` = 0.03 (~1/3 din `lr_sigur`).
- Detectorul v1 (D2) semnalează prima congestie la LR ≈ 0.17, înaintea exploziei (vezi mai sus).

### D8 – Plafonul și parametrii comuni pentru schedulere (10 dec, P4, decis de P4, de anunțat echipei)

| Set | `lr_sigur` | `lr0*` | `alpha_epoca` |
|---|---|---|---|
| CIFAR-10 (SmallCNN) | 0.1 | 0.03 | 0.1 |
| tweet, imdb (MLP) | 0.2 | 0.05 | 0.2 (decis 10 dec, vezi mai jos) |

- `lr_sigur` se folosește ca `max_lr` la OneCycle.
- Pentru schedulerele TCP, plafonul `lr_max` din `congestion.py` rămâne 1.0, deci PESTE limita de instabilitate, ca AIMD să găsească singur limita prin congestii, ca în TCP. Un plafon sub limită ar face din AIMD un LR constant.
- Ablație propusă: AIMD cu `lr_max` = `lr_sigur`.
- `alpha_epoca` = 0.1 (după o înjumătățire, LR-ul revine la valoarea dinainte în ~1 epocă).
- Regula: `alpha_epoca` ≈ limita / 2 (revenire în ~1 epocă după înjumătățire). Pe CIFAR-10 dă 0.1.
- `alpha_epoca` pentru sentiment = 0.2 (10 dec, decis de P4): detectorul vede limita la ~0.3–0.5, deci limita / 2 ≈ 0.15–0.25; ales 0.2. Pe CIFAR-10 rămâne 0.1.
- Riscul: limita poate coborî în timpul antrenării; atunci apare NaN și rularea se oprește și e marcată divergentă (vezi D7, încă propunere).
- Înlocuiește rândul „plafon” din D5; în `PLAN.md`, la „Setup experimental”, regula e marcată „schimbat de P4, de anunțat echipei”.

---

## În așteptare (de decis / de confirmat)

| Data | Ce | Cine decide | Status |
|---|---|---|---|
| 10 dec | batch fixat la valorile din range test: 128 CIFAR, 64 sentiment (implicitele din `data.py`) | P3 | de confirmat |
| 10 dec | propunere pentru P3: `SmallCNNTemporar` din `lr_range_test.py` devine `SmallCNN` în `models.py`, ca range test-ul să rămână valabil | P3 | propunere |

<!-- B4: LR range test – valori candidate -->
<!-- B5: rata de alarme false -->
<!-- B6: reglarea cu buget egal -->
