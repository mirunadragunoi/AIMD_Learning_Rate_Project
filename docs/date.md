# Documentatia Seturilor de Date

## 1. CIFAR-10 (Clasificare de imagini)

* **Descriere generala:** Set standard de Computer Vision compus din 60.000 de imagini color RGB cu rezolutia de 32×32 pixeli, impartite uniform in 10 clase (`airplane`, `automobile`, `bird`, `cat`, `deer`, `dog`, `frog`, `horse`, `ship`, `truck`).
* **Impartirea datelor (Train / Val / Test):**
  * **Train:** 45.000 imagini (extrase din cele 50.000 de antrenare originale)
  * **Validare:** 5.000 imagini (extrase fix cu `split_seed=12345`, folosite pentru selectia modelelor si reglarea hiperparametrilor)
  * **Test:** 10.000 imagini (1.000/clasa, folosite doar la evaluarea finala)
* **Normalizare (calculata doar pe cele 45.000 de imagini de train):**
  * `CIFAR10_MEAN = (0.4911, 0.482, 0.4463)`
  * `CIFAR10_STD  = (0.247, 0.2434, 0.2615)`
* **Augmentari (aplicate doar pe setul de train, cand `augment=True`):**
  * `RandomCrop(32, padding=4)` — decupare aleatorie cu bordura de 4 pixeli pentru invarianta la translatie.
  * `RandomHorizontalFlip(p=0.5)` — oglindire orizontala cu probabilitate 50%.
  * Seturile de validare si test nu primesc augmentari, doar `ToTensor()` si `Normalize(CIFAR10_MEAN, CIFAR10_STD)`.
* **Observatii din EDA (`notebooks/eda_cifar.ipynb`):**
  * Setul este echilibrat (~4.500 imagini/clasa in train, ~500 in val, exact 1.000 in test), nefiind necesara ponderarea claselor.
  * Rezolutia mica (32×32) estompeaza detaliile fine, generand suprapuneri vizuale intre perechi precum `cat`/`dog`, `deer`/`horse`, `automobile`/`truck` si `airplane`/`ship` (principalele surse asteptate de eroare in matricea de confuzie).

* **Cine l-a creat si cand:** Alex Krizhevsky, Vinod Nair si Geoffrey Hinton; raportul tehnic Krizhevsky (2009), *Learning Multiple Layers of Features from Tiny Images*.
* **De unde vin imaginile:** Subset din *80 Million Tiny Images*, adunat automat de pe motoare de cautare dupa substantive din WordNet. Pentru CIFAR-10, etichetarea s-a facut manual de catre studenti platiti, care au filtrat imaginile pastrand doar cadrele in care obiectul din clasa tinta era clar vizibil, nu era taiat excesiv si nu apareau obiecte din alte clase.
* **Validitate – probleme cunoscute:**
  * Setul-parinte *80 Million Tiny Images* a fost retras in 2020 dupa ce s-au gasit etichete ofensatoare (Birhane & Prabhu, *Large image datasets: A pyrrhic win for computer vision?*).
  * Erori de etichetare in setul de test (Northcutt et al., 2021, *Pervasive Label Errors in Test Sets Destabilize Machine Learning Benchmarks*).
  * Imagini aproape duplicate intre train si test (Barz & Denzler, 2020, *Do We Train on Test Data? Purging CIFAR of Near-Duplicates* – setul „ciFAIR”).
* **La ce a fost folosit:** Benchmark standard pentru clasificare de imagini; apare in lucrarile care au introdus multe dintre metodele pe care le comparam (de ex. ResNet, SGDR, Cyclical LR, super-convergence).
* **Ce inseamna pentru noi:** Datele sunt potrivite pentru a compara schedulere: toti folosim aceleasi date, deci erorile afecteaza toate metodele la fel.


## 2. Seturile de Sentiment MTEB (TweetSentimentExtraction & IMDB)

* **Contrast structural:**
  * **TweetSentimentExtraction:** texte foarte scurte (medie ~13 cuvinte), 3 clase (`negative`, `neutral`, `positive`), distributie usor neuniforma (~40% `neutral`, ~31% `positive`, ~28% `negative`).
  * **IMDB:** recenzii lungi (medie ~234 cuvinte), 2 clase (`negative`, `positive`), perfect echilibrat (50% / 50%).
* **Calitatea datelor:** Nu exista texte goale sau duplicate exacte in niciunul dintre seturile de date.
* **Limitarea modelului de embedding (`sentence-transformers/all-MiniLM-L6-v2`, max 256 tokeni):**
  * Pe **TweetSentimentExtraction**, **0%** dintre texte depasesc 256 de tokeni (niciun text nu este trunchiat).
  * Pe **IMDB**, **44.3%** dintre recenziile din Train si **43.4%** dintre recenziile din Test depasesc limita de 256 de tokeni, ceea ce inseamna ca finalul recenziilor lungi este pierdut la calculul embedding-urilor.


### 2.1. `mteb/tweet_sentiment_extraction` (Tweet Sentiment Extraction)

* **Cine a adunat datele si de unde provin:**
  * Setul provine din competitia Kaggle *Tweet Sentiment Extraction* (organizata in anul 2020), care a preluat mesajele Twitter si etichetele dintr-un set public al platformei Figure Eight (fosta CrowdFlower).
* **Cum s-a realizat etichetarea:**
  * Utilizatori platiti de pe platforma Figure Eight au citit fiecare tweet si l-au incadrat intr-una din cele 3 clase (`negative`, `neutral`, `positive`), marcand si cuvintele cheie care arata acel sentiment. In varianta MTEB se pastreaza doar tweet-ul intreg (`text`) si eticheta finala (`0 = negative`, `1 = neutral`, `2 = positive`).
* **Lucrarea / sursa in care au aparut:**
  * Competitia Kaggle *Tweet Sentiment Extraction* (2020), iar ulterior setul a fost inclus in benchmark-ul MTEB de catre Muennighoff et al. (2023).
* **Dimensiuni si distributia claselor (versiunea MTEB):**
  * `train`: 26.732 exemple si `test`: 3.432 exemple (fata de setul brut Kaggle de 27.481 / 3.534, versiunea MTEB elimina exemplele cu valori lipsa/problematice).
  * **Echilibru:** Distributie usor neuniforma pe 3 clase (~40% `neutral`, ~31% `positive`, ~28% `negative`), fara texte goale sau duplicate exacte.
  * **Lungimea textelor:** Medie ~13 cuvinte; **0%** dintre texte depasesc limita de 256 de tokeni a modelului de embedding.

---

### 2.2. `mteb/imdb` (IMDB)

* **Cine a adunat datele si de unde provin:**
  * Datele au fost colectate de **Andrew L. Maas, Raymond E. Daly, Peter T. Pham, Dan Huang, Andrew Y. Ng si Christopher Potts** (Universitatea Stanford) direct din arhiva publica de recenzii de filme a platformei **IMDb (Internet Movie Database)**, limitand colectarea la cel mult 30 de recenzii per film pentru a evita corelatiile puternice pe acelasi film.
* **Cum s-a realizat etichetarea:**
  * Etichetele au fost luate automat din nota (de la 1 la 10) data de utilizator pe IMDb:
    * **Recenzie negativa (`0 = negative`):** scor $\le 4$ din 10;
    * **Recenzie pozitiva (`1 = positive`):** scor $\ge 7$ din 10;
    * Recenziile neutre (scor 5 sau 6) au fost excluse din seturile etichetate pentru a pastra doar pareri clare.
* **Lucrarea in care au aparut:**
  * Andrew L. Maas, Raymond E. Daly, Peter T. Pham, Dan Huang, Andrew Y. Ng, & Christopher Potts (2011). *"Learning Word Vectors for Sentiment Analysis"*, Proceedings of the 49th Annual Meeting of the Association for Computational Linguistics (ACL-HLT 2011), pp. 142–150.
* **Dimensiuni si distributia claselor (versiunea MTEB):**
  * Setul original (Maas et al. - 2011) avea 25.000 de recenzii in `train` si 25.000 in `test`. Versiunea curatata **`mteb/imdb`** elimina duplicatele si are **24.904** recenzii in `train` si **24.678** in `test`.
  * **Echilibru:** Este perfect echilibrat (50% `negative`, 50% `positive`).
  * **Lungimea textelor si limitarea modelului de embedding:** Medie ~234 cuvinte (cu lungimi maxime de peste 2200 de cuvinte). Deoarece modelul de embedding folosit (`sentence-transformers/all-MiniLM-L6-v2`) are o fereastra maxima de **256 tokeni**, aproximativ **~44%** dintre recenziile IMDB sunt trunchiate la final, ceea ce reprezinta o limitare structurala a reprezentarii prin embedding-uri fixe.

---

### 2.3. Cum foloseste MTEB aceste seturi de date

* **In benchmark-ul oficial MTEB (Muennighoff et al., 2023):**
  1. Fiecare text din `train` si `test` este transformat intr-un vector numeric (ex. 384 dimensiuni pentru all-MiniLM-L6-v2) folosind un model pre-antrenat, fara a modifica modelul.
  2. Peste embedding-urile din `train` se antreneaza un clasificator liniar (**Logistic Regression**).
  3. Performanta este raportata pe setul `test` folosind **Accuracy** ca metrica principala (si F1 macro ca metrica secundara).
* **Adaptarea in proiectul nostru:**
  * Pasul 1 (extragerea embedding-urilor cu `sentence-transformers/all-MiniLM-L6-v2`) ramane identic cu protocolul MTEB.
  * Pentru pasul 2, in loc de Logistic Regression, antrenam un clasificator neuronal cu PyTorch folosind acelasi splitter determinist (`split_seed=12345`) pentru a obtine `train / val / test` si pentru a **compara schedulerele de learning rate**.

---

### 2.4. Embedding-uri precalculate (`all-MiniLM-L6-v2`)
* **Link Google Drive:** [embedding-urile (.npy + info.json)] -> https://drive.google.com/file/d/1on9jKvre3knJffrWxtBWWZq1GR8E11Di/view?usp=drive_link
* **Structura:** Contine folderele `tweet_sentiment_extraction/` si `imdb/`, fiecare cu `X_train.npy`, `y_train.npy`, `X_val.npy`, `y_val.npy`, `X_test.npy`, `y_test.npy` si `info.json`.
* **Unde se pun local:** dezarhiveaza in `date/embeddings/` (acest folder este ignorat de git).

---

### 2.5. Validarea embedding-urilor
Ca sa ne asiguram ca embedding-urile calculate cu `all-MiniLM-L6-v2` (vectori de dimensiune 384, normalizati la lungimea 1.0) sunt corecte, am antrenat un model simplu de Logistic Regression (`LogisticRegression(max_iter=100)`) pe acesti vectori si am comparat acuratetea obtinuta pe setul de test cu scorurile oficiale MTEB:

| Dataset | Test Accuracy (antrenat pe 90% train) | Test Accuracy (antrenat pe 100% train) | Scor Oficial MTEB | Explicatie |
| :--- | :---: | :---: | :---: | :--- |
| **`tweet_sentiment_extraction`** | **70.34%** (F1: 70.74%) | **70.19%** (F1: 70.63%) | 56.21% | Scor mai bun la noi deoarece antrenam pe tot setul train (26.732 exemple), nu doar pe o parte mica ca in MTEB. |
| **`imdb`** | **81.10%** (F1: 81.10%) | **81.12%** (F1: 81.12%) | 77.93% | Foarte apropiat de scorul oficial MTEB, ceea ce confirma ca datele si etichetele sunt salvate corect. |

Aceste rezultate sunt salvate in `rezultate/verificare_embeddings_mteb.json` si vor fi folosite ca baseline pentru a vedea cat de bine performeaza retelele noastre neuronale.