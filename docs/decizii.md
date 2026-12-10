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
### B5 – Alarme false la LR constant (10 dec, P4)

Setup: `python -m src.analiza_alarme` (~3.5 min pe CPU). Antrenare cu LR **constant**, fără scheduler, SGD (momentum 0.9, weight decay 5e-4), seed-uri 0, 1, 2:
- digits: MLP din `experiment_digits.py`, lr 0.01, 30 de epoci, batch 32 (45 de pași/epocă, 1.350 în total);
- tweet: `MLPTemporar`, batch 64, lr 0.05 și 0.2, 20 de epoci (376 de pași/epocă, 7.520 în total);
- imdb: `MLPTemporar`, batch 64, lr 0.05 și 0.2, 20 de epoci (351 de pași/epocă, 7.020 în total).

Pe loss-ul brut salvat, detectorul e simulat cu clasa `AIMD` din `congestion.py` (`alpha` = 0, `warmup` = 20), deci logica e identică cu cea din antrenare. La LR constant, orice alarmă e falsă.

Acuratețea pe validare la ultima epocă (medie ± std): digits 0.969 ± 0.002; tweet 0.683 ± 0.011 (lr 0.05), 0.665 ± 0.009 (lr 0.2); imdb 0.812 ± 0.004 (lr 0.05), 0.800 ± 0.011 (lr 0.2).

Fișiere: `rezultate/alarme/rata_alarme_fara_cooldown.csv`, `rezultate/alarme/scaderi_cooldown50.csv`, `rezultate/alarme/rata_alarme.png` / `.pdf`. Rulările brute (15 CSV-uri în formatul comun, 5.4 MB): în `.gitignore`, pe Drive: *(link de completat)*.

**a) Alarme false fără cooldown (% din pași, medie ± std pe 3 seed-uri)**

| Set, LR | thr | ema 0.9 | ema 0.98 | ema 0.99 |
|---|---|---|---|---|
| digits, 0.01 | 0.1 | 27.93 ± 0.67 | 21.31 ± 0.27 | 15.70 ± 0.40 |
| digits, 0.01 | 0.15 | 24.84 ± 0.21 | 19.23 ± 0.55 | 13.85 ± 0.38 |
| digits, 0.01 | 0.25 | 19.83 ± 0.15 | 15.36 ± 0.70 | 11.26 ± 0.06 |
| digits, 0.01 | 0.5 | 11.46 ± 0.75 | 8.96 ± 0.58 | 6.30 ± 0.37 |
| tweet, 0.05 | 0.1 | 20.30 ± 0.30 | 19.35 ± 0.31 | 18.94 ± 0.15 |
| tweet, 0.05 | 0.15 | 11.63 ± 0.18 | 10.86 ± 0.16 | 10.52 ± 0.16 |
| tweet, 0.05 | 0.25 | 2.91 ± 0.09 | 2.56 ± 0.14 | 2.45 ± 0.14 |
| tweet, 0.05 | 0.5 | 0.04 ± 0.02 | 0.01 ± 0.01 | 0.01 ± 0.01 |
| tweet, 0.2 | 0.1 | 20.50 ± 0.05 | 19.53 ± 0.24 | 19.09 ± 0.13 |
| tweet, 0.2 | 0.15 | 11.96 ± 0.03 | 11.29 ± 0.09 | 10.90 ± 0.09 |
| tweet, 0.2 | 0.25 | 3.30 ± 0.11 | 2.85 ± 0.10 | 2.79 ± 0.10 |
| tweet, 0.2 | 0.5 | 0.05 ± 0.03 | 0.04 ± 0.01 | 0.05 ± 0.01 |
| imdb, 0.05 | 0.1 | 26.32 ± 0.54 | 25.42 ± 0.55 | 24.74 ± 0.61 |
| imdb, 0.05 | 0.15 | 18.69 ± 0.66 | 17.83 ± 0.59 | 17.34 ± 0.55 |
| imdb, 0.05 | 0.25 | 8.29 ± 0.21 | 7.80 ± 0.17 | 7.49 ± 0.19 |
| imdb, 0.05 | 0.5 | 0.76 ± 0.03 | 0.61 ± 0.04 | 0.59 ± 0.02 |
| imdb, 0.2 | 0.1 | 26.45 ± 0.16 | 25.54 ± 0.28 | 25.12 ± 0.25 |
| imdb, 0.2 | 0.15 | 18.84 ± 0.28 | 17.98 ± 0.27 | 17.65 ± 0.29 |
| imdb, 0.2 | 0.25 | 9.05 ± 0.38 | 8.53 ± 0.30 | 8.29 ± 0.33 |
| imdb, 0.2 | 0.5 | 1.08 ± 0.04 | 0.94 ± 0.03 | 0.95 ± 0.04 |

**b) Scăderi efective pe epocă cu cooldown 50 de pași (medie ± std pe 3 seed-uri)**

| Set, LR | thr | ema 0.9 | ema 0.98 | ema 0.99 |
|---|---|---|---|---|
| digits, 0.01 | 0.1 | 0.78 ± 0.02 | 0.69 ± 0.02 | 0.59 ± 0.02 |
| digits, 0.01 | 0.15 | 0.77 ± 0.03 | 0.69 ± 0.02 | 0.57 ± 0.03 |
| digits, 0.01 | 0.25 | 0.73 ± 0.00 | 0.64 ± 0.02 | 0.53 ± 0.03 |
| digits, 0.01 | 0.5 | 0.67 ± 0.00 | 0.58 ± 0.02 | 0.47 ± 0.03 |
| tweet, 0.05 | 0.1 | 6.75 ± 0.00 | 6.62 ± 0.06 | 6.55 ± 0.04 |
| tweet, 0.05 | 0.15 | 6.38 ± 0.05 | 6.20 ± 0.00 | 6.08 ± 0.05 |
| tweet, 0.05 | 0.25 | 4.40 ± 0.11 | 3.98 ± 0.10 | 3.85 ± 0.04 |
| tweet, 0.05 | 0.5 | 0.17 ± 0.06 | 0.03 ± 0.02 | 0.03 ± 0.02 |
| tweet, 0.2 | 0.1 | 6.83 ± 0.02 | 6.68 ± 0.02 | 6.67 ± 0.02 |
| tweet, 0.2 | 0.15 | 6.48 ± 0.09 | 6.28 ± 0.06 | 6.17 ± 0.10 |
| tweet, 0.2 | 0.25 | 4.80 ± 0.11 | 4.32 ± 0.06 | 4.23 ± 0.12 |
| tweet, 0.2 | 0.5 | 0.18 ± 0.09 | 0.17 ± 0.05 | 0.18 ± 0.02 |
| imdb, 0.05 | 0.1 | 6.43 ± 0.02 | 6.35 ± 0.00 | 6.30 ± 0.00 |
| imdb, 0.05 | 0.15 | 6.23 ± 0.06 | 6.13 ± 0.02 | 6.07 ± 0.05 |
| imdb, 0.05 | 0.25 | 5.65 ± 0.04 | 5.55 ± 0.04 | 5.42 ± 0.02 |
| imdb, 0.05 | 0.5 | 2.00 ± 0.11 | 1.63 ± 0.09 | 1.60 ± 0.00 |
| imdb, 0.2 | 0.1 | 6.50 ± 0.00 | 6.45 ± 0.00 | 6.40 ± 0.00 |
| imdb, 0.2 | 0.15 | 6.35 ± 0.04 | 6.30 ± 0.04 | 6.17 ± 0.05 |
| imdb, 0.2 | 0.25 | 5.67 ± 0.06 | 5.48 ± 0.09 | 5.42 ± 0.05 |
| imdb, 0.2 | 0.5 | 2.53 ± 0.17 | 2.17 ± 0.12 | 2.10 ± 0.08 |

Maximul posibil cu cooldown 50 (o scădere la cel mult 51 de pași): digits 45 / 51 = 0.88 pe epocă; tweet 376 / 51 = 7.37; imdb 351 / 51 = 6.88.

**Fapte:**
- Cu `thr` 0.15 și `ema` 0.98 (D2), scăderile efective din zgomot sunt la 78% din maximul permis de cooldown pe digits (0.69 / 0.88), 84–85% pe tweet (6.20–6.28 / 7.37) și 89–92% pe imdb (6.13–6.30 / 6.88).
- Pe sentiment, `ema` schimbă rata cu cel mult ~1.6 puncte procentuale; `thr` o schimbă de la ~19–26% (0.1) la 0.01–1.08% (0.5). Pe digits, și `ema` contează (de ex. la `thr` 0.15: 24.8% cu `ema` 0.9 vs. 13.9% cu 0.99).
- LR-ul (0.05 vs. 0.2) schimbă puțin rata pe sentiment (cel mult ~0.8 puncte procentuale).
- Rata de alarme crește pe parcursul antrenării (seed 0, `thr` 0.15, `ema` 0.98, fără cooldown):

  | Set, LR | epoca 0 | epocile 1–2 | epocile 3–7 | ultimele 5 epoci |
  |---|---|---|---|---|
  | digits, 0.01 | 0.0% | 0.0% | 1.8% | 27.6% |
  | tweet, 0.05 | 1.1% | 7.2% | 11.0% | 12.1% |
  | tweet, 0.2 | 5.1% | 10.1% | 11.0% | 12.1% |
  | imdb, 0.05 | 3.7% | 16.8% | 17.0% | 18.7% |
  | imdb, 0.2 | 7.7% | 17.9% | 17.5% | 19.1% |

  Pe digits, raportul std / medie al loss-ului pe batch crește de la 0.05 (epoca 0, loss 2.18) la 0.53 (ultimele 5 epoci, loss 0.085). Pe sentiment rămâne 0.11–0.21.

**Comparație cu ce știam:**
- digits: AIMD din `rezultate/toy/aimd_lr0.01_s0.csv` (`thr` 0.15, `ema` 0.98, cooldown 50): 22 de congestii în 30 de epoci = 0.73 pe epocă. La LR constant 0.01, aceeași setare dă 0.69 ± 0.02 scăderi false pe epocă.
- CIFAR-10 (range test, D8): 0 alarme înainte de minim, prima la LR 0.169. Range test-ul acoperă ~2 epoci (763 de pași, 352 pe epocă), adică faza de început; nu există încă o rulare CIFAR la LR constant pe mai multe epoci.
- sentiment (range test): 0 alarme sub LR 0.23 în pașii 20–765 (~2 epoci). La LR constant, alarmele false sunt rare în epoca 0 (1.1–7.7%) și ajung la 11–19% din epoca 1–2 încolo.

<!-- B5: rata de alarme false -->
<!-- B6: reglarea cu buget egal -->
