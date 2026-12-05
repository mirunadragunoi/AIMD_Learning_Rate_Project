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
  * Setul provine din competitia Kaggle *Tweet Sentiment Extraction* (organizata in aprilie–iunie 2020), care la randul ei a extras mesajele Twitter si adnotarile din platforma **Figure Eight – Data for Everyone** (fosta CrowdFlower).
* **Cum s-a realizat etichetarea:**
  * Annotatori umani (crowdworkers pe platforma Figure Eight) au etichetat fiecare tweet la nivel global in una dintre cele 3 categorii de sentiment (`negative`, `neutral`, `positive`) si au selectat secventa exacta de cuvinte (`selected_text`) care justifica eticheta atribuita. In varianta MTEB se pastreaza doar textul integral al tweet-ului (`text`) si eticheta globala de sentiment (`label`: `0 = negative`, `1 = neutral`, `2 = positive`).
* **Lucrarea / sursa in care au aparut:**
  * Competitia Kaggle *Tweet Sentiment Extraction* (2020) si integrarea in benchmark-ul MTEB de catre Muennighoff et al. (EACL 2023).
* **Dimensiuni si distributia claselor (versiunea MTEB):**
  * **Train:** 26.732 exemple | **Test:** 3.432 exemple (fata de setul brut Kaggle de 27.481 / 3.534, versiunea MTEB elimina exemplele cu valori lipsa/problematice).
  * **Echilibru:** Distributie usor neuniforma pe 3 clase (~40% `neutral`, ~31% `positive`, ~28% `negative`), fara texte goale.
  * **Lungimea textelor:** Medie ~13 cuvinte; **0%** dintre texte depasesc limita de 256 de tokeni a modelului de embedding.

---

### 2.2. `mteb/imdb` (Large Movie Review Dataset)

* **Cine a adunat datele si de unde provin:**
  * Datele au fost colectate de **Andrew L. Maas, Raymond E. Daly, Peter T. Pham, Dan Huang, Andrew Y. Ng si Christopher Potts** (Universitatea Stanford) direct din arhiva publica de recenzii de filme a platformei **IMDb (Internet Movie Database)**, limitand colectarea la cel mult 30 de recenzii per film pentru a evita corelatiile puternice pe acelasi film.
* **Cum s-a realizat etichetarea:**
  * Etichetarea a fost derivata automat (distant supervision) din nota numerica acordata de utilizator pe scara de la 1 la 10:
    * **Recenzie negativa (`0 = negative`):** scor $\le 4$ din 10;
    * **Recenzie pozitiva (`1 = positive`):** scor $\ge 7$ din 10;
    * Recenziile neutre (scor 5 sau 6) au fost excluse din seturile etichetate pentru a pastra doar cazurile puternic polarizate.
* **Lucrarea in care au aparut:**
  * Andrew L. Maas, Raymond E. Daly, Peter T. Pham, Dan Huang, Andrew Y. Ng, & Christopher Potts (2011). *"Learning Word Vectors for Sentiment Analysis"*, Proceedings of the 49th Annual Meeting of the Association for Computational Linguistics (ACL-HLT 2011), pp. 142–150.
* **Dimensiuni si distributia claselor (versiunea MTEB):**
  * Setul original Maas et al. (2011) contine 25.000 recenzii in `train` si 25.000 in `test` (plus 50.000 recenzii neetichetate). Versiunea curatata **`mteb/imdb`** elimina duplicatele exacte si contine **24.904** exemple in `train` si **24.678** in `test`.
  * **Echilibru:** Perfect echilibrat (~50% `negative`, ~50% `positive`).
  * **Lungimea textelor si limitarea modelului de embedding:** Medie ~234 cuvinte (cu recenzii ce depasesc 1.000 de cuvinte). Deoarece modelul de embedding folosit (`sentence-transformers/all-MiniLM-L6-v2`) are o fereastra maxima de **256 tokeni**, aproximativ **52%** dintre recenziile IMDB sunt trunchiate (se pastreaza doar inceputul recenziei), ceea ce reprezinta o limitare structurala a reprezentarii prin embedding-uri fixe.

---

### 2.3. Cum foloseste MTEB aceste seturi de date

* **Sarcina (Task):** Ambele seturi fac parte din categoria **Classification** a benchmark-ului **MTEB** (Muennighoff et al., *EACL 2023*).
* **Protocolul oficial de evaluare MTEB:**
  1. Textele din `train` si `test` sunt trecute printr-un model de embedding inghetat (*frozen*), obtinandu-se cate un vector dens de dimensiune fixa (de ex. 384 dimensiuni pentru `all-MiniLM-L6-v2`).
  2. Peste embedding-urile din `train` se antreneaza un clasificator liniar (**Logistic Regression**, cu maxim 100 de iteratii).
  3. Performanta este raportata pe setul `test` folosind **Accuracy** ca metrica principala (si F1 macro ca metrica secundara).
* **Adaptarea in proiectul nostru:**
  * Pasul 1 (extragerea embedding-urilor cu `sentence-transformers/all-MiniLM-L6-v2`) ramane identic cu protocolul MTEB.
  * Pentru pasul 2, in loc de Logistic Regression cu L-BFGS, antrenam un clasificator neuronal (MLP / strat liniar) cu PyTorch folosind acelasi splitter determinist (`split_seed=12345`) pentru a obtine `train / val / test` si pentru a compara schedulerele de learning rate.

---