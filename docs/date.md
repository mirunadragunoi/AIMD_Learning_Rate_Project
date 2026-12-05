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