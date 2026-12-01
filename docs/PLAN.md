# AIMD Learning Rate – plan de lucru

## Întrebarea de cercetare

Poate un controller de learning rate inspirat din congestion control-ul TCP (AIMD și variantele lui) să ajusteze singur LR-ul la fel de bine ca schedulerele clasice? Și este mai puțin sensibil la LR-ul inițial?

## Decizii comune (nu se schimbă fără discuție în echipă)

### 1. Interfața de scheduler

Toate schedulerele, și cele clasice, și cele „de rețea”, au aceeași interfață:

```python
class Scheduler:
    def __init__(self, optimizer, **params): ...
    def on_batch_end(self, loss: float): ...     # apelat după fiecare optimizer.step()
    def on_epoch_end(self, val_loss: float): ... # apelat după evaluarea pe validare
    def get_lr(self) -> float: ...
    def congestion_event(self) -> bool: ...      # True dacă la ultimul pas LR-ul a fost scăzut
```

Bucla de antrenare nu știe ce scheduler rulează; doar apelează hook-urile. Baseline-urile din `torch.optim.lr_scheduler` sunt împachetate în clase cu aceeași interfață.

### 2. Semnalul de congestie (v1)

Congestie = `batch_loss > EMA(loss) * (1 + 0.15)` sau loss NaN/inf. EMA cu factor 0.98. Cooldown de 50 de pași după fiecare scădere.
Variante de încercat mai târziu: spike în norma gradientului, val_loss crescut la nivel de epocă.

### 3. Formatul de log

Un CSV per rulare, salvat în `results/<dataset>/<method>_lr<lr0>_s<seed>.csv`:

```
method,dataset,model,seed,lr0,step,epoch,lr,train_loss,val_loss,val_acc,congestion
```

`val_loss` și `val_acc` se completează doar la final de epocă (altfel goale). `congestion` = 0/1.

### 4. Setup experimental

- Optimizer principal: SGD, momentum 0.9, weight decay 5e-4. Adam doar ca experiment secundar.
- Seed-uri: 0, 1, 2 (și 3, 4 dacă e timp).
- Pentru sensibilitate: lr0 ∈ {1e-4, 1e-3, 1e-2, 1e-1, 1}.
- Split de validare: 5.000 de imagini scoase din train-ul CIFAR. Test set-ul îl folosim doar pentru numerele finale.

## Structura repo-ului

```
src/
  data.py            # P2: loadere CIFAR + embedding-uri text
  models.py          # P3: SmallCNN, ResNet18, MLP
  train.py           # P3: bucla de antrenare + logare CSV
  schedulers/
    baselines.py     # P3: constant, step, cosine, onecycle, plateau
    congestion.py    # P4: AIMD, MIMD, AIAD, Reno, (CUBIC, Vegas)
  analyze.py         # P1: tabele, grafice, teste statistice
notebooks/
  eda_cifar.ipynb      # P2
  eda_sentiment.ipynb  # P2
  toy_schedulers.ipynb # P4
configs/             # grile de experimente
results/             # CSV-uri (dacă devin mari -> Drive)
docs/
  literature.md      # P1: note pe articole
  data.md            # P2: descrierea datelor
  methods.md         # P4: fiecare scheduler + originea lui din TCP
  decisions.md       # orice decizie schimbată, cu data și motivul
```

`data/` și fișierele mari (`.npy`, checkpoint-uri) sunt în `.gitignore`.

## Cine ce face

### P1 – Literatură + evaluare (`<nume>`)

- [ ] Note în `docs/literature.md`, câte 3–5 propoziții pe articol, scrise cu cuvintele noastre: ce propune, ce legătură are cu noi
  - [ ] Jacobson 1988 – Congestion Avoidance and Control
  - [ ] Chiu & Jain 1989 – Analysis of the Increase and Decrease Algorithms...
  - [ ] Vogl et al. 1988 / Battiti 1989 – bold driver
  - [ ] Jacobs 1988 – delta-bar-delta
  - [ ] Smith 2017 – Cyclical Learning Rates
  - [ ] Loshchilov & Hutter 2017 – SGDR
  - [ ] Goyal et al. 2017 – warmup
  - [ ] Ha, Rhee, Xu 2008 – CUBIC; Brakmo & Peterson 1995 – Vegas
- [ ] `analyze.py` testat pe un CSV fals (generat de mână, în formatul de mai sus):
  - [ ] acuratețe finală și maximă, medie ± std pe seed-uri
  - [ ] time-to-accuracy (prima epocă la care val_acc ≥ prag)
  - [ ] grafic de sensibilitate: acuratețe vs lr0, câte o linie per metodă
  - [ ] test Wilcoxon / t-test pereche între metode
  - [ ] grafic LR în timp + evenimentele de congestie marcate
- **Gata când:** `python src/analyze.py results/fake/` scoate tabelul și graficele.

### P2 – Date + EDA (`<nume>`)

- [ ] CIFAR-10: descărcare prin torchvision, split train/val/test
- [ ] Media și deviația standard pe canal, calculate pe train → le dă lui P3 pentru normalizare
- [ ] `eda_cifar.ipynb`: număr de imagini pe clasă, grilă cu exemple pe clasă, statistici de pixeli
- [ ] Sentiment: 2 seturi din MTEB (ex. TweetSentimentExtraction + IMDB sau AmazonPolarity cu subset)
- [ ] `eda_sentiment.ipynb`: distribuția claselor, histograma lungimii textelor, duplicate, exemple
- [ ] Embedding-uri precalculate cu `sentence-transformers/all-MiniLM-L6-v2` → `X_train.npy, y_train.npy, X_val.npy, y_val.npy, X_test.npy, y_test.npy`, urcate pe Drive
- [ ] `docs/data.md`: cine a colectat datele, metodologia, cum s-a etichetat, mărime, probleme cunoscute (Tiny Images retras în 2020, erori de etichetare – Northcutt et al. 2021, duplicate train/test – ciFAIR)
- **Gata când:** notebook-urile rulează de la zero, iar `data.py` returnează DataLoader-e pentru ambele taskuri.

### P3 – Pipeline + baseline-uri (`<nume>`)

- [ ] `train.py` minimal: SmallCNN pe CIFAR-10, SGD cu LR constant, 5 epoci, afișează acuratețea pe test
- [ ] Augmentare standard: RandomCrop(32, padding=4) + RandomHorizontalFlip
- [ ] Argumente din linia de comandă: `--dataset --model --method --lr0 --seed --epochs`
- [ ] Seed-uri fixate (torch, numpy, random)
- [ ] Logare CSV în formatul comun
- [ ] Baseline-uri împachetate în interfața comună: constant, step, cosine, onecycle, plateau
- [ ] ResNet-18 adaptat pentru 32×32 + MLP pentru embedding-uri
- [ ] Script care rulează o grilă din `configs/` și sare peste rulările care au deja CSV (ca să poată fi reluat pe Colab)
- **Gata când:** `python src/train.py --method cosine --lr0 0.1 --seed 0` produce un CSV valid.

### P4 – Schedulere „de rețea” (`<nume>`)

- [ ] AIMD în `congestion.py`, cu interfața comună
- [ ] `toy_schedulers.ipynb`: AIMD pe o problemă mică (MLP pe MNIST sau regresie cu zgomot); graficul LR în timp trebuie să arate ca un fierăstrău
- [ ] Test simplu: un loss fals cu spike forțat → LR-ul se înjumătățește exact o dată (datorită cooldown-ului)
- [ ] MIMD (bold driver), AIAD, Reno (slow start exponențial până la `ssthresh`, apoi AIMD; după congestie `ssthresh = lr/2`)
- [ ] Dacă e timp: CUBIC, Vegas (reacționează la panta loss-ului)
- [ ] `docs/methods.md`: pentru fiecare scheduler – formula, parametrii, mecanismul TCP din care vine
- **Gata când:** toate schedulerele au grafic pe toy + trec testul cu spike-ul.

## Calendar

| Când                | Ce                                                                                           |
| ------------------- | -------------------------------------------------------------------------------------------- |
| Mie 2 – Joi 3 dec   | P3: `train.py` minimal funcțional · P4: AIMD pe toy · P2: CIFAR EDA · P1: primele 3 articole |
| până Dum 7 dec      | Toți: partea proprie gata · **Integrare:** prima rulare reală CIFAR, constant vs AIMD        |
| Lun 8 – Dum 14 dec  | Experimente, împărțite pe conturile Colab/Kaggle ale tuturor (vezi tabelul de mai jos)       |
| Lun 15 – Mie 16 dec | P1: tabele + grafice · toți scriu în Overleaf                                                |
| Joi 17 dec          | Slide-uri, repetiție, trimitere formular                                                     |
| **Vin 18 dec**      | **Mid-term**                                                                                 |

## Împărțirea experimentelor (completat în săptămâna 2)

| Experiment                                    | Cine rulează | Status |
| --------------------------------------------- | ------------ | ------ |
| CIFAR · SmallCNN · toate metodele · seed 0–2  |              |        |
| CIFAR · ResNet-18 · toate metodele · seed 0–2 |              |        |
| CIFAR · SmallCNN · sensibilitate lr0 · seed 0 |              |        |
| Sentiment · MLP · toate metodele · seed 0–2   |              |        |
| Sentiment · MLP · sensibilitate lr0 · seed 0  |              |        |

## Întâlniri

Scurt, 15 minute, de 2 ori pe săptămână. Fiecare spune ce a terminat, ce urmează și unde s-a blocat.

## Probleme / blocaje

## (scriem aici pe parcurs; intră în raport la secțiunea „questions and bottlenecks”)
