# P3 – Pipeline de antrenare + baseline-uri

**Persoana:** `<nume>`
**Rol pe scurt:** construiești „motorul” proiectului: modelele, bucla de antrenare pe CIFAR-10 și pe sentiment, baseline-urile clasice (constant, step, cosine, OneCycle, ReduceLROnPlateau) și scriptul care rulează toată grila de experimente.

**Ești pe drumul critic:** în săptămâna 2 toată echipa rulează experimente cu codul tău. Dacă `train.py` întârzie, întârzie tot proiectul. Prioritatea zilelor Vin 4 – Lun 7 dec e un `train.py` care merge, chiar dacă nu e elegant.

## Actualizare de la P4 (10 dec)

Din LR range test (`src/lr_range_test.py`, rezultate în `rezultate/lr_range/`). Detalii și cifre: `docs/decizii.md`, D8.

- **Valorile pentru `configs/`:**

  | Parametru | CIFAR-10 (SmallCNN) | tweet, imdb (MLP) |
  |---|---|---|
  | batch | 128 | 64 |
  | `lr0*` (LR-ul de pornire principal) | 0.03 | 0.05 |
  | `lr_sigur` = `max_lr` la OneCycle | 0.1 | 0.2 |
  | `lr_max` (plafonul) pentru schedulerele TCP | 1.0 | 1.0 |
  | `alpha_epoca` | 0.1 | 0.2 |
  | `thr` / `ema` / `cooldown` | 0.15 / 0.98 / 50 de pași | 0.15 / 0.98 / 50 de pași |

  `thr`, `ema` și `cooldown` rămân cele din D2 până la rezultatele analizei de alarme false (P4, B5).
- **`alpha_epoca` se convertește în `train.py`:** `make_scheduler(name, opt, lr0, **parametri_pe_pas(params, len(train_loader)))`, cu `parametri_pe_pas` din `src/schedulers/congestion.py`. Funcția transformă `alpha_epoca` → `alpha` (și `cooldown_epoca`, `warmup_epoca`, `K_epoca`, dacă apar).
- **Două plafoane diferite (D8):** OneCycle primește un plafon sigur (`lr_sigur`), iar schedulerele TCP un plafon de 1.0, peste limita de instabilitate, ca AIMD să găsească singur limita prin congestii. Cu un plafon sub limită, AIMD ar deveni un LR constant.
- **`SmallCNNTemporar` din `src/lr_range_test.py` să devină `SmallCNN` în `models.py`** (3 blocuri conv 32 → 64 → 128, fiecare cu ReLU + MaxPool2d(2), apoi Linear 2048 → 10). Altfel range test-ul pe CIFAR trebuie refăcut.
- **Un run în plus în grilă, în E1 și E4:** ablația „AIMD cu `lr_max` = `lr_sigur`” (0.1 pe CIFAR, 0.2 pe tweet).
- **La NaN/inf, rularea se oprește și e marcată divergentă** (D7, propunere de confirmat cu tine și cu P1: cum se marchează în CSV).
- **Seed-ul rulării trebuie dat la `get_embedding_loaders(nume, batch_size, seed=seed)`.** Implicit e fix (12345), deci toate seed-urile ar avea aceeași ordine a batch-urilor.
- **Dacă se schimbă batch-ul sau modelul, valorile de mai sus nu mai sunt valabile:** spune-mi și refac range test-ul (pe CPU, sentiment durează < 1 minut; CIFAR pe Colab).
- **Parametrii detectorului pentru `configs/` (D9, 10 dec), pentru toate schedulerele TCP:** `detector="zscore"`, `k=3`, `confirmari=2`, `ema=0.98`, `cooldown=50` (în pași, nu se convertește). Se dau explicit la `make_scheduler(...)`; valorile implicite din `congestion.py` rămân cele vechi (D2), deci fără ei se folosește detectorul v1. Înlocuiesc `thr` / `ema` / `cooldown` din tabelul de mai sus.

---

## 1. Ce e deja făcut ✅

- `src/schedulers/congestion.py` (de la P4): schedulerele de tip TCP + `make_scheduler()`. **Le poți folosi direct.**
- `src/experiment_digits.py` (de la P4): **e un șablon bun pentru `train.py`**. Funcția `executa()` are deja:
  - bucla de antrenare cu hook-urile de scheduler, în ordinea corectă;
  - clasa `LRConstant` cu interfața comună;
  - logarea în CSV, exact în formatul din `PLAN.md`;
  - fixarea seed-urilor.
  Tu trebuie să schimbi datele (CIFAR în loc de digits), modelele, să adaugi GPU, validare separată și argumente din linia de comandă.

Din partea ta încă nu e nimic făcut.

---

## 2. Dependențe și ordine

```
P4 ──make_scheduler()──► tu                        ✅ gata
P2 ──data.py (CIFAR) + medie/std──► tu             până Dum 6 dec  (până atunci: loader temporar)
P2 ──embedding-uri .npy (sentiment)──► tu          până Mie 9 dec
P4 ──lr_max, alpha pentru CIFAR──► tu              până Lun 7 dec
tu ──train.py + run_grid.py──► TOȚI                până Lun 7 dec  ⚠ blochează săptămâna 2
tu ──CSV-uri în formatul comun──► P1 (analyze.py)
```

**Cum nu te blochezi:** nu aștepta `data.py` de la P2. Scrie un loader temporar direct cu `torchvision.datasets.CIFAR10` și valorile standard de normalizare din literatură, apoi îl înlocuiești cu funcția lui P2 când e gata. Valorile exacte le confirmă P2 din EDA.

---

## 3. Sarcini până la mid-term (în ordinea recomandată)

### Sarcina 1 – `src/models.py` (Vin 4 dec)

Trei modele:
1. **SmallCNN** pentru CIFAR: 3 blocuri conv (32 → 64 → 128 de canale, fiecare cu ReLU + MaxPool), apoi un strat liniar la 10 clase. Rapid, pentru grilele mari.
2. **ResNet-18 adaptat pentru 32×32:** `torchvision.models.resnet18(num_classes=10)`, apoi:
   - primul strat conv înlocuit cu unul 3×3, stride 1;
   - `maxpool` înlocuit cu `nn.Identity()`.
   (Varianta originală e făcută pentru imagini 224×224 și micșorează prea mult imaginile mici.)
3. **MLP** pentru sentiment: 384 (dimensiunea embedding-urilor MiniLM) → 256 → ReLU → număr de clase.

O funcție `construieste_model(nume, nr_clase)`.

**Gata când:** fiecare model primește un batch fals de forma corectă și scoate forma corectă.

### Sarcina 2 – `src/train.py` minimal (Vin 4 – Sâm 5 dec) ⚠ prioritate

1. Pornește de la `executa()` din `experiment_digits.py`.
2. Date: CIFAR-10 prin torchvision, cu augmentare pe train: `RandomCrop(32, padding=4)` + `RandomHorizontalFlip()` + `Normalize`.
3. **Split de validare fix:** 45.000 train / 5.000 validare, **același split pentru toate rulările** (generat cu un seed fix, separat de seed-ul rulării). Testul (10.000) se folosește doar pentru numerele finale.
4. GPU: `device = "cuda" if torch.cuda.is_available() else "cpu"`, modelul și batch-urile mutate pe device.
5. Prima versiune: SmallCNN, LR constant, 5 epoci, afișează acuratețea pe validare.

**Gata când:** pe Colab, SmallCNN cu LR constant ajunge la o acuratețe rezonabilă (zeci de procente, nu ~10%) în câteva epoci, fără erori.

### Sarcina 3 – argumente, seed-uri, logare (Sâm 5 – Dum 6 dec)

1. Argumente din linia de comandă (`argparse`):
   `--dataset {cifar10, tweet, imdb}  --model {smallcnn, resnet18, mlp}  --method  --lr0  --seed  --epochs  --batch  --out  --config`
2. Parametrii schedulerului se citesc dintr-un fișier de config (YAML sau JSON) din `configs/`, ca să nu fie scriși de mână în linia de comandă.
3. Seed-uri: `random`, `numpy`, `torch` + `torch.cuda.manual_seed_all`. Notează în raport că pe GPU rezultatele pot varia puțin chiar cu același seed.
4. Logare CSV **exact** în formatul din `PLAN.md`:
   `method,dataset,model,seed,lr0,step,epoch,lr,train_loss,val_loss,val_acc,congestion`
   - Recomandare: adăugați, de comun acord cu P1, o coloană `test_acc` (completată doar la final) și `timp_epoca` (secunde). Orice coloană nouă se anunță și se adaugă în `PLAN.md`.
5. Măsoară cât durează o epocă pentru SmallCNN și ResNet-18 pe GPU-ul din Colab/Kaggle. Cu cifrele astea calculăm cât din grilă putem rula.

**Gata când:** `python -m src.train --dataset cifar10 --model smallcnn --method aimd --lr0 0.01 --seed 0` produce un CSV corect în `rezultate/`.

### Sarcina 4 – baseline-urile în `src/schedulers/baseline.py` (Dum 6 – Lun 7 dec)

Fiecare împachetat în interfața comună (`on_batch_end`, `on_epoch_end`, `get_lr`, `congestion_event` → mereu `False`):

| Baseline | Clasa PyTorch | Când se apelează `step()` | Setări propuse |
|---|---|---|---|
| constant | – | – | LR fix |
| step decay | `MultiStepLR` | la final de epocă | ×0.1 la 50% și 75% din epoci |
| cosine | `CosineAnnealingLR` | la fiecare pas | `T_max` = nr. total de pași |
| OneCycle | `OneCycleLR` | la fiecare pas | `max_lr` = `lr_max` de la P4 (același plafon ca AIMD) |
| ReduceLROnPlateau | `ReduceLROnPlateau` | la final de epocă, cu `val_loss` | `factor=0.5`, `patience=2` |

Atenție la diferențele de ritm: OneCycle și cosine se actualizează pe batch (`on_batch_end`), step și plateau pe epocă (`on_epoch_end`). Interfața cu două hook-uri există exact pentru asta.

Adaugă în `make_scheduler()` (sau într-o funcție comună) și numele baseline-urilor, ca `train.py` să construiască orice metodă după nume.

Teste mici în `teste/test_baseline.py`: de exemplu, cosine ajunge aproape de 0 la ultimul pas; plateau scade LR-ul după `patience` epoci fără îmbunătățire.

**Gata când:** toate cele 5 baseline-uri + cele 5–6 de la P4 rulează prin același `train.py`.

### Sarcina 5 – prima rulare comună (Lun 7 dec, cu P4)

CIFAR, SmallCNN, constant vs AIMD, 10 epoci, 1 seed. Verificați:
- CSV-ul e corect și îl citește `analyze.py` al lui P1;
- traiectoria LR-ului la AIMD arată plauzibil;
- timpul pe epocă.

### Sarcina 6 – `src/run_grid.py` + notebook de Colab (Lun 7 – Mar 8 dec)

1. Citește o grilă din `configs/grila_midterm.yaml` (metode × modele × seed-uri × lr0).
2. **Sare peste rulările care au deja CSV complet** → poți opri și relua pe Colab fără să pierzi nimic.
3. **Împărțire pe 4 oameni:** `--shard k --num-shards 4` rulează doar rulările cu `index % 4 == k`.
4. `notebooks/colab_runner.ipynb`: clonează repo-ul, instalează `requirements.txt`, montează Google Drive, rulează shard-ul și salvează CSV-urile direct pe Drive (ca să nu se piardă dacă se închide sesiunea).

### Sarcina 7 – sentiment (Mie 9 – Joi 10 dec, după ce P2 dă embedding-urile)

- `--dataset tweet` / `imdb` încarcă fișierele `.npy` de la P2 și antrenează MLP-ul.
- E foarte rapid, deci aici putem rula grila completă cu 3 seed-uri.

### Sarcina 8 – rularea grilei (Mar 8 – Dum 13 dec, toată echipa)

Grila propusă pentru mid-term (ajustați după timpul pe epocă măsurat la sarcina 3):

| Exp. | Date · model | Metode | Seed-uri | lr0 | Epoci |
|---|---|---|---|---|---|
| E1 | CIFAR · SmallCNN | toate (5 baseline + 5–6 TCP) | 3 | lr0* (din range test) | 30 |
| E2 | CIFAR · SmallCNN | toate | 1 | {1e-4, 1e-3, 1e-2, 1e-1, 1} | 30 |
| E3 | CIFAR · ResNet-18 | constant, cosine, OneCycle, AIMD, Reno | 3 (sau 1 dacă nu e timp) | lr0* | 30 |
| E4 | Tweet · MLP | toate | 3 | toate cele 5 | 50 |
| E5 | IMDB · MLP | toate | 3 | toate cele 5 | 50 |

ResNet-18 pe toate metodele rămâne pentru după mid-term (vezi `DUPA_MIDTERM.md`).

---

## 4. Ce scrii în Overleaf

| Secțiune | Ce conține | Lungime orientativă |
|---|---|---|
| **Setup experimental** | arhitecturile, optimizerul (SGD, momentum 0.9, weight decay 5e-4), augmentarea, batch, epoci, split-ul train/val/test, seed-uri, hardware (GPU Colab/Kaggle) | ~0.5 pagini |
| **Baseline-uri** | ce face fiecare + tabel cu setările | ~0.3 pagini |
| **Buget de calcul** | timp pe epocă, câte rulări, ce n-am putut rula și de ce | un paragraf + tabel mic |
| **Probleme și blocaje** | limitări de GPU, determinism, ce rămâne de rulat | bullet-uri |

Textul îl scrii tu, cu cuvintele tale (cerința profesorilor).

## 5. Ce prezinți la mid-term (propunere)

- **Slide „Setup experimental”:** modele, date, optimizer, grila de experimente.
- **Slide „Rezultate principale”** (împreună cu P1): tabelul E1.

## 6. Capcane de evitat

- **Nu folosi setul de test pentru nicio decizie** (early stopping, alegerea LR-ului etc.). Doar validarea.
- **`opt.zero_grad()` → `loss.backward()` → `opt.step()` → `sched.on_batch_end(loss.item())`** – în ordinea asta.
- **`model.eval()` + `torch.no_grad()`** la evaluare, apoi înapoi `model.train()`.
- **Același split de validare peste tot**, altfel rulările nu sunt comparabile.
- Pe Colab sesiunea se poate închide oricând: salvează pe Drive după fiecare rulare, nu la final.

## 7. Checklist

- [ ] `models.py`: SmallCNN, ResNet-18 (32×32), MLP
- [ ] `train.py` minimal pe CIFAR cu LR constant
- [ ] argumente, config, seed-uri, logare CSV, timp pe epocă
- [ ] 5 baseline-uri în interfața comună + teste
- [ ] prima rulare comună constant vs AIMD (cu P4)
- [ ] `run_grid.py` cu sharding + notebook Colab
- [ ] suport pentru sentiment (embedding-uri de la P2)
- [ ] bucata ta din grilă rulată
- [ ] secțiunile tale din Overleaf
- [ ] slide-urile tale
