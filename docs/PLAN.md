# AIMD Learning Rate – plan de lucru

**Mid-term:** vineri, 18 decembrie
**Linkuri:** Overleaf: [`<link>`](https://www.overleaf.com/project/6b0f30fee3d2d1efc3ac8880/share#f4227967e599452ad396552f787bd95aeb96182615cfaf8a) · Drive (date, embedding-uri, rezultate): [`<link>`](https://drive.google.com/drive/folders/1jgYNpgGXZ4SbS7mKPF5zJGs3xW8m3BVw?usp=drive_link) · Formular raport: https://forms.gle/RDScb7Ja9EBKvMW98

## Documentele echipei (în `docs/`)

| Fișier                       | Ce conține                                                                        |
| ---------------------------- | --------------------------------------------------------------------------------- |
| `PLAN.md`                    | acest fișier: întrebarea de cercetare, deciziile comune, structura, calendarul    |
| `P1_literatura_evaluare.md`  | sarcinile detaliate pentru P1 (`<nume>`)                                          |
| `P2_date_eda.md`             | sarcinile detaliate pentru P2 (`<nume>`)                                          |
| `P3_pipeline_baseline.md`    | sarcinile detaliate pentru P3 (`<nume>`)                                          |
| `P4_schedulere_congestie.md` | sarcinile detaliate pentru P4 (`<nume>`)                                          |
| `OVERLEAF_SCHITA.md`         | structura raportului, cine scrie ce, checklist-ul de barem                        |
| `DUPA_MIDTERM.md`            | direcția proiectului după 18 decembrie                                            |
| `decizii.md`                 | orice decizie luată sau schimbată, cu data și motivul (se completează pe parcurs) |

## Întrebarea de cercetare

Poate un controller de learning rate inspirat din congestion control-ul TCP (AIMD și variantele lui) să ajusteze singur LR-ul la fel de bine ca schedulerele clasice? Și este mai puțin sensibil la LR-ul inițial?

## Ce cere baremul pentru raportul preliminar

- minim 5 articole + ce s-a făcut până acum
- datele: sursă, validitate, la ce au fost folosite + EDA (dimensiune, varietate, câte surse, cine a colectat, metodologie)
- minim 4 modele pentru comparație
- minim 2 metode de evaluare și comparație
- raport scris + cod care rulează + date + rezultate
- textul scris de noi, fără LLM-uri

Detalii și cine acoperă fiecare punct: `OVERLEAF_SCHITA.md`.

## Decizii comune (nu se schimbă fără discuție în echipă)

### 1. Interfața de scheduler

Toate schedulerele, și cele clasice, și cele „de rețea”, au aceeași interfață. **Numele rămân în engleză.**

```python
class Scheduler:
    def __init__(self, optimizer, **params): ...
    def on_batch_end(self, loss: float): ...     # apelat după fiecare optimizer.step()
    def on_epoch_end(self, val_loss: float): ... # apelat după evaluarea pe validare
    def get_lr(self) -> float: ...
    def congestion_event(self) -> bool: ...      # True dacă la ultimul pas LR-ul a fost scăzut
```

Construire după nume: `make_scheduler(name, optimizer, lr0, **params)`.

### 2. Semnalul de congestie (v1)

Congestie = `batch_loss > EMA(loss) * (1 + 0.15)` sau loss NaN/inf. EMA cu factor 0.98. Cooldown de 50 de pași după fiecare scădere. Warmup de 20 de pași fără detectare.
Variantele (norma gradientului, val_loss) – vezi `P4_schedulere_congestie.md` și `DUPA_MIDTERM.md`.

### 3. Formatul de log

Un CSV per rulare, în `rezultate/<dataset>/<method>_lr<lr0>_s<seed>.csv`:

```
method,dataset,model,seed,lr0,step,epoch,lr,train_loss,val_loss,val_acc,congestion
```

`val_loss` și `val_acc` se completează doar la final de epocă. `congestion` = 0/1.
Coloane noi (de ex. `test_acc`, `timp_epoca`) se adaugă doar de comun acord, și se trec aici.

### 4. Setup experimental

- Optimizer principal: SGD, momentum 0.9, weight decay 5e-4. Adam doar ca experiment secundar.
- Seed-uri: 0, 1, 2.
- Sensibilitate: lr0 ∈ {1e-4, 1e-3, 1e-2, 1e-1, 1}.
- Split de validare fix: 5.000 de imagini scoase din train-ul CIFAR, același pentru toate rulările. Testul se folosește doar pentru numerele finale.
- Plafonul LR-ului (**schimbat de P4 pe 10 dec, de anunțat echipei**; detalii în `decizii.md`, D8):
  - OneCycle: `max_lr` = `lr_sigur` din LR range test (CIFAR-10: 0.1; tweet și imdb: 0.2);
  - schedulerele TCP (AIMD & co.): plafonul `lr_max` din `congestion.py` rămâne 1.0, peste limita de instabilitate, ca AIMD să găsească singur limita prin congestii;
  - înlocuiește regula veche „același `lr_max` pentru toate metodele cu plafon”.

## Structura repo-ului

```
src/
  experiment_digits.py   # P4: experimentul de verificare pe digits        ✅
  schedulers/
    congestion.py        # P4: AIMD, MIMD, AIAD, Reno, CUBIC (+ Vegas)       ✅
    baseline.py          # P3: constant, step, cosine, onecycle, plateau
  data.py                # P2: loadere CIFAR + embedding-uri
  calculeaza_embeddings.py  # P2
  models.py              # P3: SmallCNN, ResNet18, MLP
  train.py               # P3: bucla de antrenare + logare CSV
  run_grid.py            # P3: rulează grila, cu sharding pe 4 oameni
  lr_range_test.py       # P4
  analiza_alarme.py      # P4
  analyze.py             # P1: tabele, grafice, teste statistice
teste/
  test_congestion.py     # P4  ✅ (9 teste)
  test_baseline.py       # P3
notebooks/
  eda_cifar.ipynb        # P2
  eda_sentiment.ipynb    # P2
  colab_runner.ipynb     # P3
configs/                 # P3 + P4: grilele de experimente și parametrii
rezultate/               # CSV-uri și figuri (dacă devin mari -> Drive)
docs/                    # documentele de mai sus + literatura.md, date.md, metode.md, evaluare.md, decizii.md
```

În `.gitignore`: `.venv/`, `data/`, `*.npy`, `*.pt`, `__pycache__/`.

## Dependențe între oameni (rezumat)

```
P4 ──make_scheduler()────────────► P3         ✅ gata
P2 ──medie/std, data.py (CIFAR)───► P3         până Dum 6 dec
P4 ──lr_max, alpha pentru CIFAR───► P3         până Lun 7 dec
P3 ──train.py + run_grid.py───────► TOȚI       până Lun 7 dec   ⚠ drumul critic
P2 ──embedding-uri sentiment──────► P3         până Mie 9 dec
P3 ──CSV-uri reale────────────────► P1         Mar 8 – Dum 13 dec
P1 ──analyze.py, Overleaf, refs───► TOȚI       Overleaf până Mie 9 dec, analyze.py până Dum 13 dec
```

## Calendar

| Când                | Ce                                                                                                                                                                                             |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Joi 3 dec           | P4: schedulere + teste + experiment digits ✅ · împărțirea sarcinilor                                                                                                                          |
| Vin 4 – Dum 6 dec   | P3: `models.py`, `train.py` minimal · P2: CIFAR (statistici, EDA, `data.py`) · P4: reglare MIMD/AIAD, alarme false · P1: articolele obligatorii, căutarea de lucrări directe                   |
| **Lun 7 dec**       | **Integrare:** prima rulare reală CIFAR, constant vs AIMD (P3 + P4) · P4 dă lui P3 `lr_max` și `alpha`                                                                                         |
| Mar 8 – Dum 13 dec  | Grila de experimente, împărțită pe toți 4 (Colab/Kaggle) · P2: embedding-uri (până Mie 9) · P4: Vegas · P1: `analyze.py`, Overleaf (până Mie 9) · toți: secțiunile care nu depind de rezultate |
| Lun 14 – Mar 15 dec | Tabele + figuri finale · secțiunea de rezultate                                                                                                                                                |
| Mie 16 dec          | Probleme/blocaje, concluzii, rezumat · fiecare citește tot raportul                                                                                                                            |
| Joi 17 dec          | Slide-uri, repetiție, verificare checklist, trimitere formular                                                                                                                                 |
| **Vin 18 dec**      | **Mid-term**                                                                                                                                                                                   |

## Prezentarea de mid-term (propunere, ~12 slide-uri)

| #   | Slide                                   | Cine    |
| --- | --------------------------------------- | ------- |
| 1   | Titlu + întrebarea de cercetare         | P1      |
| 2   | Analogia TCP ↔ learning rate            | P4      |
| 3   | Ce s-a mai făcut + cronologia 1988–2021 | P1      |
| 4   | Date: CIFAR-10                          | P2      |
| 5   | Date: sentiment (MTEB)                  | P2      |
| 6   | Schedulerele noastre                    | P4      |
| 7   | Setup experimental + baseline-uri       | P3      |
| 8   | Cum evaluăm                             | P1      |
| 9   | Rezultate principale                    | P3      |
| 10  | Sensibilitatea la lr0                   | P1 + P4 |
| 11  | Cum arată LR-ul în practică             | P4      |
| 12  | Probleme, blocaje, pașii următori       | toți    |

Durata și formatul exact: de confirmat cu profesorii.

## Întâlniri

Scurt, 15 minute, de 2 ori pe săptămână (propunere: luni și joi). Fiecare spune ce a terminat, ce urmează și unde s-a blocat.

## Probleme / blocaje

(scriem aici pe parcurs; intră în raport la secțiunea „Întrebări, probleme și blocaje”)

- Pe digits, MIMD și AIAD diverg cu parametrii actuali; după divergență, detectorul cu EMA nu mai vede congestia (P4, 3 dec).
-
