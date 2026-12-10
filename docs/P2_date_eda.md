# P2 – Date + analiză exploratorie (EDA)

**Persoana:** `<nume>`
**Rol pe scurt:** te ocupi de tot ce ține de date: le descarci, le împarți, le analizezi, le documentezi (de unde vin, cine le-a adunat, cât de valide sunt) și pregătești embedding-urile pentru partea de sentiment.

Profesorii au cerut explicit în raportul preliminar: **prezentarea datelor, sursa lor, dacă sunt valide, la ce au fost folosite + EDA: dimensiunea, cât de variate sunt, câte surse, cine le-a colectat, metodologia**. Partea asta e integral a ta.

## Actualizare de la P4 (10 dec)

Detalii: `docs/decizii.md` (D8 și „În așteptare”).

- **Batch-urile implicite din `data.py` (128 CIFAR-10, 64 embedding-uri) sunt acum fixate de LR range test:** nu le schimba. Valorile de LR alese (`lr_sigur`, `lr0*`) sunt valabile doar pentru aceste batch-uri.
- **Probleme găsite la analiza de pe 8 dec, încă de rezolvat:**
  - **split-ul din `notebooks/eda_cifar.ipynb` diferă de cel din `src/data.py`.** Notebook-ul folosește `random_split(..., [45000, 5000])`, deci validarea = ultimii 5.000 de indici ai permutării; `data.py` ia validarea = primii 5.000. Cele două validări au 0 imagini comune. De recalculat pe split-ul din `data.py`: media/std (`CIFAR10_MEAN`, `CIFAR10_STD`) și cifrele pe clase din EDA.
  - **seed-ul de amestecare din `get_embedding_loaders` e fix (12345):** dacă nu primește seed-ul rulării, toate seed-urile au aceeași ordine a batch-urilor (de coordonat cu P3; `lr_range_test.py` îl dă deja).
  - **scorurile de referință MTEB** din `src/verifica_embeddings.py` (56.21% tweet, 77.93% imdb) și explicația diferenței de la tweet: de verificat în articolul / codul MTEB.
  - **linkul nou de Drive pentru embedding-uri** (https://drive.google.com/file/d/11lSYDL_iS1IpiHrkth8vjyIaKX-3zaZY/view) în `docs/date.md`, dacă nu e deja actualizat.
- **`requirements.txt` a fost completat** (torchvision, pandas, datasets, transformers, sentence-transformers, pyyaml), ca notebook-urile și scripturile tale să meargă pe Colab.

---

## 1. Ce e deja făcut ✅

Nimic din partea ta încă. Ce ai la dispoziție:
- `src/experiment_digits.py` – exemplu de încărcare și împărțire a unui set de date (funcția `get_data`).
- `docs/PLAN.md` – formatul comun și split-ul de validare stabilit (5.000 de imagini din train-ul CIFAR).

---

## 2. Dependențe și ordine

```
nimeni ──► tu                               nu ești blocat de nimeni
tu ──medie/std CIFAR──► P3                  cât mai repede (Vin 4 dec)
tu ──src/data.py (CIFAR)──► P3              până Dum 6 dec
tu ──embedding-uri .npy (sentiment)──► P3   până Mie 9 dec  ⚠ fără ele nu există experimente pe sentiment
tu ──secțiunea Date + figuri EDA──► raport
```

Ordinea recomandată: CIFAR întâi (P3 are nevoie de el primul), apoi sentiment.

---

## 3. Sarcini până la mid-term (în ordinea recomandată)

### Sarcina 1 – CIFAR-10: statistici rapide pentru P3 (Vin 4 dec)

1. Descarcă CIFAR-10 cu `torchvision.datasets.CIFAR10`.
2. Calculează **media și deviația standard pe fiecare canal (R, G, B)** pe setul de train, cu pixelii aduși în [0, 1].
3. Trimite-le lui P3 (și scrie-le în `docs/date.md`).

### Sarcina 2 – `notebooks/eda_cifar.ipynb` (Vin 4 – Sâm 5 dec)

Ce trebuie să conțină:
- **Dimensiune:** câte imagini, rezoluție, câte clase, împărțirea train/test.
- **Distribuția claselor** în train și test (grafic de bare). CIFAR-10 e echilibrat – confirmă cu cifre.
- **Exemple vizuale:** o grilă cu câteva imagini din fiecare clasă.
- **Statistici de pixeli:** histograma intensităților pe fiecare canal; eventual „imaginea medie” pe clasă.
- **Observații:** ce clase seamănă între ele (de ex. pisică/câine, automobil/camion) – le folosim mai târziu la analiza erorilor.

### Sarcina 3 – documentarea CIFAR-10 (Sâm 5 dec) → `docs/date.md`

Răspunde, cu surse, la întrebările din barem:
- **Cine l-a creat și când:** Krizhevsky, Nair, Hinton; raportul tehnic Krizhevsky (2009), *Learning Multiple Layers of Features from Tiny Images*.
- **De unde vin imaginile:** subset din *80 Million Tiny Images*, adunat automat de pe motoare de căutare după substantive din WordNet. Cum s-a făcut etichetarea pentru CIFAR (verifică în raportul tehnic).
- **Validitate – probleme cunoscute:**
  - setul-părinte 80 Million Tiny Images a fost retras în 2020 după ce s-au găsit etichete ofensatoare (Birhane & Prabhu, *Large image datasets: A pyrrhic win for computer vision?*);
  - erori de etichetare în setul de test (Northcutt et al. 2021, *Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks*);
  - imagini aproape duplicate între train și test (Barz & Denzler 2020, *Do We Train on Test Data? Purging CIFAR of Near-Duplicates* – setul „ciFAIR”).
- **La ce a fost folosit:** benchmark standard pentru clasificare de imagini; apare în lucrările care au introdus multe dintre metodele pe care le comparăm (de ex. ResNet, SGDR, Cyclical LR, super-convergence). P1 te poate ajuta cu exemplele.
- **Ce înseamnă pentru noi:** datele sunt potrivite pentru a compara schedulere (toți folosim aceleași date, deci erorile afectează toate metodele la fel), dar acuratețea absolută trebuie interpretată cu prudență.

Pentru fiecare cifră pe care o scrii, verifică sursa originală.

### Sarcina 4 – `src/data.py` pentru CIFAR (Dum 6 dec)

```python
def get_cifar10_loaders(batch_size, augment=True, val_size=5000, split_seed=12345, num_workers=2):
    """Întoarce (train_loader, val_loader, test_loader)."""
```
- **Split fix:** același `split_seed` pentru toate rulările, independent de seed-ul rulării.
- Augmentare doar pe train (`RandomCrop(32, padding=4)`, `RandomHorizontalFlip`), normalizare pe toate trei.
- Validarea se ia din train-ul original, **fără augmentare**.

Când e gata, anunță-l pe P3 să înlocuiască loader-ul lui temporar.

### Sarcina 5 – seturile de sentiment din MTEB (Dum 6 – Lun 7 dec)

**Ce alegem (propunere):**
- **TweetSentimentExtraction** – tweet-uri scurte, 3 clase (negativ / neutru / pozitiv).
- **IMDB** – recenzii de filme lungi, 2 clase.
Împreună dau contrastul „text scurt, 3 clase” vs „text lung, 2 clase”. AmazonPolarity e o a treia opțiune, dar e foarte mare (folosește un subset dacă îl alegeți).

**Cum le iei:** cu biblioteca `datasets` de pe Hugging Face. Numele exacte ale seturilor MTEB le verifici pe pagina MTEB sau în articolul MTEB (Muennighoff et al. 2023).

**`notebooks/eda_sentiment.ipynb`:**
- câte exemple în train/test, pe clasă (distribuția claselor – e echilibrat?);
- histograma lungimii textelor (în cuvinte);
- texte goale sau duplicate exacte;
- câteva exemple din fiecare clasă;
- câte texte depășesc lungimea maximă a modelului de embedding (vezi sarcina 6) – asta e o limitare de raportat.

**Documentare în `docs/date.md`**, la fel ca la CIFAR: cine a adunat datele, de unde, cum s-a etichetat, în ce lucrare au apărut, cum le folosește MTEB. Pentru IMDB, lucrarea originală e Maas et al. (2011); pentru tweet-uri, pagina competiției Kaggle de unde provin.

### Sarcina 6 – embedding-urile (Lun 7 – Mar 8 dec) ⚠ P3 așteaptă

1. Script `src/calculeaza_embeddings.py` (ca să fie reproductibil, nu doar un notebook):
   - model: `sentence-transformers/all-MiniLM-L6-v2` (vectori de 384 de dimensiuni);
   - calculează embedding-urile pentru train și test;
   - face split-ul de validare din train (fix, cu seed);
   - salvează `X_train.npy, y_train.npy, X_val.npy, y_val.npy, X_test.npy, y_test.npy` + un `info.json` (modelul folosit, data, numărul de exemple, lungimea maximă).
2. Rulează pe Colab cu GPU (pe CPU merge, dar mult mai încet la IMDB).
3. Urcă fișierele pe Drive și pune link-ul în `docs/date.md`. **Nu le urca pe GitHub** (sunt mari).
4. Adaugă în `data.py` o funcție `get_embedding_loaders(nume, batch_size)`.

### Sarcina 7 – verificarea embedding-urilor (Mar 8 dec)

O verificare simplă și convingătoare pentru raport:
- antrenează o **regresie logistică** (sklearn) pe embedding-uri și calculează acuratețea pe test;
- compară cu scorul raportat pe clasamentul MTEB pentru `all-MiniLM-L6-v2` pe același task.
Dacă sunt apropiate, știm că pipeline-ul de date e corect. Asta e și o „metodă de validare a datelor” bună de menționat.

### Sarcina 8 – rularea experimentelor (Mar 8 – Dum 13 dec)

Rulezi bucata ta din grilă (P3 o împarte în 4) și urci CSV-urile pe Drive.

---

## 4. Ce scrii în Overleaf

| Secțiune | Ce conține | Lungime orientativă |
|---|---|---|
| **Date – CIFAR-10** | sursă, creatori, metodologie, dimensiune, distribuție, probleme cunoscute (validitate), la ce a fost folosit | ~0.5 pagini |
| **Date – sentiment (MTEB)** | ce e MTEB, ce seturi am ales și de ce, aceleași întrebări ca la CIFAR | ~0.5 pagini |
| **EDA** | 2–4 figuri (distribuția claselor, exemple, lungimea textelor) + un tabel-sumar al seturilor | ~0.5–1 pagină |
| **Preprocesare** | split-uri, augmentare, normalizare, embedding-uri (model, trunchiere) | un paragraf |

Text scris de tine, cu cuvintele tale.

**Tabel-sumar sugerat:**

| Set | Tip | Nr. clase | Train | Val | Test | Echilibrat? | Sursă |
|---|---|---|---|---|---|---|---|
| CIFAR-10 | imagini 32×32 | 10 | 45.000 | 5.000 | 10.000 | da | Krizhevsky 2009 |
| Tweet | text scurt | 3 | … | … | … | … | Kaggle / MTEB |
| IMDB | text lung | 2 | … | … | … | … | Maas et al. 2011 / MTEB |

## 5. Ce prezinți la mid-term (propunere)

- **Slide „Date: CIFAR-10”:** cifre + grilă de exemple + probleme cunoscute.
- **Slide „Date: sentiment”:** cele două seturi, distribuția claselor, lungimea textelor, cum le transformăm în embedding-uri.

## 6. Capcane de evitat

- **Nu calcula statistici de normalizare pe setul de test.**
- **Split-ul de validare trebuie să fie identic** pentru toată lumea și pentru toate rulările.
- **Notează trunchierea:** modelul de embedding are o lungime maximă; recenziile IMDB lungi sunt tăiate. E o limitare, nu o greșeală – doar trebuie spusă.
- **Nu urca date sau `.npy` pe GitHub.** Doar scripturi și link-uri.

## 7. Checklist

- [ ] medie/std CIFAR → P3
- [ ] `eda_cifar.ipynb`
- [ ] `docs/date.md` – CIFAR (sursă, metodologie, validitate, utilizări)
- [ ] `src/data.py` – CIFAR cu split fix
- [ ] seturile de sentiment alese + `eda_sentiment.ipynb`
- [ ] `docs/date.md` – sentiment
- [ ] `calculeaza_embeddings.py` + `.npy` pe Drive + `get_embedding_loaders`
- [ ] verificarea cu regresie logistică vs MTEB
- [ ] bucata ta din grilă rulată
- [ ] secțiunile tale din Overleaf + tabelul-sumar
- [ ] slide-urile tale
