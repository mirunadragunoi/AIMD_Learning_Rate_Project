# Căutarea de lucrări directe: congestion control → learning rate

**Data căutării:** 2026-12-05
**Ce căutăm:** lucrări care aplică AIMD / congestion control TCP pentru a ajusta learning rate-ul la antrenarea rețelelor neuronale (direcția „CC→LR”).
**Ce nu căutăm, dar notăm pe scurt:** ML folosit pentru congestion control („ML→CC”).

Acest fișier e doar un jurnal de căutare (interogări + rezultate brute). Interpretarea și notițele se scriu de P1 în `docs/literatura.md`.

## 1. Motoarele de căutare și accesul

| Motor | Acces automat | Observație |
|---|---|---|
| Google Scholar | **refuzat / necăutat** | `scholar.google.com` a răspuns cu redirect JavaScript (`google.com/sgsync`), fără rezultate în HTML. **Nu am căutat pe Google Scholar.** De făcut manual din browser. |
| arXiv | da | API `export.arxiv.org/api/query`, câmpuri `abs:` (abstract), `ti:` (titlu), `all:` |
| Semantic Scholar | runda 1: refuzat; **runda 2: parțial** | Runda 1: HTTP 429 la toate încercările (secțiunea 2.3). Runda 2 (după-amiaza 5 dec.): 6 din 7 interogări au mers cu backoff exponențial; vezi secțiunea 5.1. |
| OpenAlex | da (runda 2), apoi rate-limit | API `api.openalex.org/works` (`filter=title_and_abstract.search:`, `search=`, `cites:`); ultimele 3 interogări au primit „Rate limit exceeded”. Secțiunile 5.2–5.4. |
| Crossref | da | folosit doar pentru verificarea metadatelor candidaților (`api.crossref.org/works/<DOI>`), nu pentru căutare |
| dblp | refuzat | pagină anti-bot („Making sure you're not a bot!”); folosit doar pentru verificarea referințelor, nu pentru căutare |
| Căutare web generală | da | unealta de căutare web a asistentului (nu Google Scholar); folosită ca înlocuitor parțial |

## 2. Interogările

### 2.1 arXiv (sintaxa API; „total” = numărul de rezultate raportat de arXiv, toate au fost citite)

| # | Interogare | Total | Rezultate relevante |
|---|---|---|---|
| 1 | `abs:"AIMD" AND abs:"learning rate"` | 1 | 2110.04753 (EIP-1559) |
| 2 | `abs:"additive increase multiplicative decrease" AND abs:"learning rate"` | 1 | 2110.04753 |
| 3 | `abs:"congestion control" AND abs:"learning rate" AND abs:"neural network"` | 0 | – |
| 4 | `abs:TCP AND abs:"learning rate schedule"` | 0 | – |
| 5 | `abs:"bold driver"` | 1 | niciunul (articol de fMRI din 2026) |
| 6 | `abs:"congestion control" AND abs:"learning rate"` | 1 | 1910.09314 (jocuri cu agenți) |
| 7 | `abs:"AIMD" AND abs:"step size"` | 1 | niciunul („AIMD” = ab initio molecular dynamics) |
| 8 | `abs:"AIMD" AND abs:"gradient descent"` | 0 | – |
| 9 | `abs:"AIMD" AND (abs:"federated" OR abs:"distributed training" OR abs:"batch size")` | 1 | 2104.12828 (AIMD în setări federate; RETRAS, nu se citează) |
| 10 | `abs:"congestion control" AND abs:"stochastic gradient"` | 1 | 1711.03963 (jocuri stocastice) |
| 11 | `ti:"learning rate" AND abs:"congestion"` | 1 | 2306.01032 (jocuri de congestie) |
| 12 | `abs:"sawtooth" AND abs:"learning rate"` | 1 | 2410.10056 (oscilații ale loss-ului la Adam) |
| 13 | `abs:"multiplicative decrease" AND abs:"learning rate"` | 1 | 2110.04753 |
| 14 | `all:AIMD AND all:"learning rate"` | 1 | 2110.04753 |
| 15 | `all:"congestion control" AND all:"learning rate" AND all:schedule` | 0 | – |
| 16 | `all:"TCP" AND all:"learning rate" AND all:"neural network" AND all:"inspired"` | 0 | – |
| 17 | `ti:"congestion control" AND (abs:"reinforcement learning" OR abs:"deep learning")` | 30 (25 afișate) | toate ML→CC; câteva în tabel |

Notă: căutarea arXiv pe fraze exacte e strictă (de ex. nu găsește „learning-rate” cu cratimă sau sinonime ca „step size”). Rezultatele zero nu exclud lucrări formulate altfel.

### 2.2 Căutare web generală (nu Google Scholar)

| # | Interogare | Rezultat |
|---|---|---|
| W1 | `AIMD "additive increase multiplicative decrease" learning rate scheduler neural network training` | nicio lucrare CC→LR; apare din nou 2110.04753 |
| W2 | `TCP congestion control inspired learning rate schedule deep learning paper` | doar ML→CC (DRL pentru TCP, MPTCP) |
| W3 | `"learning rate" "congestion control" analogy "loss spike" adaptive step size AIMD optimizer arXiv` | 2110.04753, ML→CC, lucrări despre AIMD în rețele (1404.5064) |

### 2.3 Semantic Scholar

Interogările încercate (cele 5 din `P1_literatura_evaluare.md`, Sarcina 2): `"AIMD" "learning rate"`, `congestion control learning rate neural network`, `TCP inspired learning rate schedule`, `"bold driver" learning rate`, `additive increase multiplicative decrease optimization`.

**Toate au eșuat:** API-ul a răspuns HTTP 429 (Too Many Requests) la toate cele 5 încercări per interogare, cu pauze de 15 s între ele. **Semantic Scholar nu a fost căutat efectiv** – de refăcut manual pe https://www.semanticscholar.org.

## 3. Tabel cu lucrările găsite

Doar lucrări a căror existență a fost confirmată pe o pagină descărcată (arXiv API / Crossref). Descrierea e luată din abstract.

| Titlu | Autori | An | Link | Ce face (din abstract) | Direcție |
|---|---|---|---|---|---|
| Transaction Fees on a Honeymoon: Ethereum's EIP-1559 One Month Later | Reijsbergen, Sridhar, Monnot, Leonardos, Skoulakis, Piliouras | 2021 | https://arxiv.org/abs/2110.04753 | Propune o regulă de ajustare a taxei de bază Ethereum în care „learning rate”-ul mecanismului variază după o schemă AIMD. | other/related (AIMD pentru un „learning rate”, dar nu la antrenarea rețelelor) |
| ~~Multi-resource allocation for federated settings: A non-homogeneous Markov chain model~~ **RETRAS (arXiv v2: „withdrawn due to their objection and due to authorship conflicts”; nu se citează — citation-verifier, 5 dec 2026)** | Alam, Wirth, Yu | 2021 | https://arxiv.org/abs/2104.12828 | Extinde un algoritm AIMD pentru optimizare în setări federate la mai multe resurse partajate. | other/related (AIMD ca algoritm de optimizare distribuită, nu LR) |
| Nonhomogeneous Place-Dependent Markov Chains, Unsynchronised AIMD, and Network Utility Maximization | Wirth, Stuedli, Yu, Corless, Shorten | 2014 | https://arxiv.org/abs/1404.5064 | Rezolvă o clasă de probleme NUM cu comunicare minimă, combinând algoritmul AIMD clasic cu o regulă probabilistă prin care agenții răspund la un semnal de capacitate. | other/related |
| Pricing Mechanism for Resource Sustainability in Competitive Online Learning Multi-Agent Systems | Tampubolon, Boche | 2019 | https://arxiv.org/abs/1910.09314 | Mecanism de preț pentru controlul congestiei resurselor între agenți care învață online (mirror ascent). | other/related |
| Chaos persists in large-scale multi-agent learning despite adaptive learning rates | Vlatakis-Gkaragkounis, Metaxas, Flokas, Piliouras | 2023 | https://arxiv.org/abs/2306.01032 | Arată că haosul persistă în jocuri de congestie cu populații mari chiar cu learning rate adaptiv (Multiplicative Weight Updates). | other/related („congestie” = jocuri de congestie) |
| The Epochal Sawtooth Phenomenon: Unveiling Training Loss Oscillations in Adam and Other Optimizers | Liu, Ma | 2024 | https://arxiv.org/abs/2410.10056 | Analizează un tipar de loss în formă de fierăstrău, pe epoci, la Adam și alte optimizere adaptive. | other/related (fără legătură cu TCP) |
| Internet Congestion Control via Deep Reinforcement Learning | Jay, Rotman, Godfrey, Schapira, Tamar | 2018 | https://arxiv.org/abs/1810.03259 | Formulează congestion control-ul pe Internet ca problemă de RL și antrenează rețele pentru el. | ML→CC |
| Reinforcement Learning for Datacenter Congestion Control | Tessler et al. | 2021 | https://arxiv.org/abs/2102.09337 | Congestion control în datacenter cu reinforcement learning. | ML→CC |
| LearningCC: An online learning approach for congestion control | Zhang | 2020 | https://arxiv.org/abs/2008.00086 | Congestion control ca problemă de bandit: fiecare opțiune de ajustare a ferestrei e un braț. | ML→CC |

## 4. Rezultat

Pe arXiv și prin căutarea web generală **nu am găsit nicio lucrare care să aplice AIMD sau alt algoritm de congestion control TCP pentru a ajusta learning rate-ul la antrenarea rețelelor neuronale**. Cel mai apropiat rezultat (2110.04753) folosește AIMD pentru „learning rate”-ul unui mecanism de taxe pe blockchain. Google Scholar și Semantic Scholar **nu** au fost căutate (runda 1; vezi §5.8) (acces automat refuzat) – de verificat manual înainte de a scrie în raport că nu există lucrări directe.

---

## 5. Runda 2 (2026-12-05, după-amiaza): Semantic Scholar, OpenAlex, urmărirea citărilor

Toate interogările sunt din 2026-12-05. „Hituri” = numărul raportat de motor. Am citit integral rezultatele la interogările de frază din OpenAlex. La Semantic Scholar și la căutările OpenAlex de relevanță, totalul e enorm (potrivire pe cuvinte separate), așa că am inspectat doar primele 50, respectiv primele 25 de rezultate. Datele brute nu sunt în repo.

### 5.1 Semantic Scholar (API `graph/v1/paper/search`, `limit=50`, backoff exponențial la HTTP 429: 5 s → 10 → 20 → 40, max. 5 încercări; în retry 10 s → 20 → 40 → 80)

| # | Interogare | Status (încercări) | Hituri (total S2) | Relevante în primele 50 |
|---|---|---|---|---|
| S1 | `"AIMD" "learning rate"` | 200 (4) | 419.918 | 2110.04753 (EIP-1559); restul: „AIMD” = ab initio MD sau ML→CC |
| S2 | `congestion control learning rate neural network` | 200 (1) | 165.326 | doar ML→CC (ATM cu rețele neuronale 1995–2004, DRL pentru TCP) și trafic rutier |
| S3 | `TCP inspired learning rate schedule` | runda 1: 429 (5); retry: 200 (2) | 225 (nereprodus (429) la verificare) | **DCP (Buratto, Levorato, Badia 2026)**, vezi 5.7 |
| S4 | `"bold driver" learning rate` | 200 (2) | 5.270 | Li & Lv 2019 (ICME), vezi 5.7 |
| S5 | `additive increase multiplicative decrease optimization` | 200 (1) | 5.055 | AIMD pentru alocare de resurse (EV, federated, wind farm); niciunul pentru LR |
| S6 | `additive increase multiplicative decrease learning rate` | runda 1: 429 (5); retry: 200 (2) | 33.530 | DCP 2026; 2110.04753 |
| S7 | `congestion control inspired optimizer deep learning` | 429 (5) în ambele runde | – | **necăutat** |

### 5.2 OpenAlex, căutare de frază în titlu + abstract (`filter=title_and_abstract.search:...`, toate rezultatele citite)

| # | Filtru | Hituri | Relevante |
|---|---|---|---|
| O1 | `"AIMD" "learning rate"` | 5 (reprodus la verificare, 5 dec) | 2110.04753; Leonardos et al. 2026 (EIP-1559, DLT); restul = seturi de date de dinamică moleculară, un protocol federated |
| O2 | `"additive increase" "learning rate"` | 2 | 2110.04753; Leonardos et al. 2026 |
| O3 | `"multiplicative decrease" "learning rate"` | 2 | aceleași două |
| O4 | `"congestion control" "learning rate" "neural network"` | 5 | toate ML→CC sau trafic (AQM cu PID neuronal etc.) |
| O5 | `"congestion control" "learning rate schedule"` | 0 | – |
| O6 | `"TCP" "learning rate schedule"` | 1 | nerelevant (predicție de congestie cu LSTM, SSRN 2026) |
| O7 | `"bold driver"` | 10 | Li & Lv 2019 (ICME); Bold driver + static restart (KAIS 2022); aplicații de backprop cu „adaptive learning rate” |
| O8 | `"bold driver" "learning rate"` | 6 | subset din O7 |
| O9 | `"congestion control" "step size" "gradient descent"` | 0 | – |
| O10 | `"TCP-inspired" "learning rate"` | 0 | – |
| O11 | `"slow start" "learning rate" "neural network"` | 1 | nerelevant (adversarial fine-tuning, 2012.13628) |
| O12 | `"AIMD" "neural network" "training"` | 37 | toate: AIMD = ab initio molecular dynamics |
| O13 | `"TCP" "additive increase multiplicative decrease" "machine learning"` | – | **eroare: rate limit OpenAlex** |
| O14 | `"inspired by TCP" "training"` | 1 | NIPAFed (Deng et al., IEEE IoT Journal), vezi 5.7 |
| O15 | `"Drift Control Protocol"` | – | **eroare: rate limit OpenAlex** |

### 5.3 OpenAlex, căutare de relevanță (`search=...`, primele 25 inspectate)

| # | Interogare | Hituri | Relevante în top 25 |
|---|---|---|---|
| R1 | `congestion control inspired learning rate neural network training` | 15.076 | doar ML→CC |
| R2 | `AIMD learning rate scheduler` | 1.038 | niciunul CC→LR; „AIMD-Inspired Switching Control of Computing Networks” (TCNS 2023), alocare de resurse |
| R3 | `additive increase multiplicative decrease learning rate deep learning` | 43.745 | niciunul (sondaje generale despre deep learning) |
| R4 | `TCP congestion control analogy learning rate schedule` | 522 | CONCUR (arXiv 2601.22705, ICML 2026 (OpenAlex), control al concurenței la inferență LLM, inspirat din congestion control) |
| R5 | `bold driver learning rate adaptation deep neural network` | 11.034 | niciunul |

### 5.4 Urmărirea citărilor (OpenAlex `filter=cites:<id>` + filtru de frază)

ID-uri OpenAlex, obținute prin `api.openalex.org/works/https://doi.org/<DOI>`:
- Chiu & Jain 1989 = W2158700277 (2.113 citări în OpenAlex)
- Vogl 1988 = W2033245860 (1.230)
- Smith 2017 = W2544860310 (4.144)
- Jacobson 1988 = W4231918747 (3.648) și W4248409180 (2.207), cele două DOI-uri
- Jacobs 1988 = W2160208155 (2.077)

| # | Filtru | Hituri | Relevante |
|---|---|---|---|
| C1 | cites Chiu&Jain + `"learning rate"` | 0 | – |
| C2 | cites Chiu&Jain + `"neural network" "training"` | 1 | nerelevant (selecție de date spectrală, 2026) |
| C3 | cites Chiu&Jain + `"gradient descent"` | 4 | Suen & Navlakha 2017 (Neural Computation); restul nerelevant (terahertz, sliding mode, fuzzing) |
| C4 | cites Jacobson (oricare DOI) + `"learning rate"` | 3 | toate ML→CC sau predicție de trafic |
| C5 | cites Vogl + `congestion` | 2 | nerelevant (trafic rutier) |
| C6 | cites Vogl + `TCP` | 1 | nerelevant (predicție de trafic TCP/IP cu ANN, 2015) |
| C7 | cites Vogl + `"additive increase"` | 0 | – |
| C8 | cites Smith + `congestion` | 8 | toate: congestie de trafic rutier / rețea ca aplicație; niciunul CC→LR |
| C9 | cites Smith + `TCP` | 0 | – |
| C10 | cites Smith + `AIMD` | 0 | – |
| C11 | cites Smith + `"additive increase"` | 0 | – |
| C12 | cites Smith + `"multiplicative decrease"` | 0 | – |
| C13 | cites Chiu&Jain **și** cites Smith | 0 | – |
| C14 | cites Chiu&Jain **și** cites Vogl | 0 | – |
| C15 | cites (Chiu&Jain sau Jacobson) **și** cites (Smith sau Vogl sau Jacobs) | 1 | nerelevant (rutare multipath eVLBI, 2009) |
| C16 | cites Vogl + `"learning rate" "deep"` | 2 | DALU (Zhu & Tang 2021); TSO-ALRA (IJCNN 2020), nerelevant |

Limită: acoperirea citărilor OpenAlex pentru articole din 1988–89 e incompletă (citările din cărți și din proceedings vechi lipsesc des). Rezultatul zero la C13/C14 înseamnă „zero în OpenAlex”, nu „zero în literatură”.

### 5.5 arXiv (API, interogări noi)

| # | Interogare | Total | Relevante |
|---|---|---|---|
| A18 | `abs:"congestion control" AND abs:"learning rate" AND abs:"training"` | 0 | – |
| A19 | `abs:"additive increase" AND abs:"learning rate"` | 1 | 2110.04753 |
| A20 | `abs:"AIMD" AND abs:"optimizer"` | 45 | niciunul CC→LR (alocare de resurse cu AIMD; ab initio MD) |
| A21 | `abs:"congestion" AND abs:"learning rate schedule"` | 0 | – |
| A22 | `abs:"bold driver" OR ti:"bold driver"` | 1 | nerelevant (fMRI, 2602.07233) |
| A23 | `abs:"loss spike" AND abs:"learning rate" AND abs:"multiplicative"` | 1 | nerelevant (2602.02472) |
| A24 | `abs:"TCP" AND abs:"learning rate" AND abs:"neural"` | 1 | nerelevant (detecție de intruziuni) |
| A25 | `abs:"slow start" AND abs:"learning rate"` | 2 | Akiba et al. 2017 (1711.04325, „slow-start learning rate schedule”, terminologie); 2012.13628 nerelevant |
| A26 | `abs:"TCP" AND abs:"additive increase" AND abs:"drift"` | 0 | – |
| A27 | `abs:"inspired by TCP" AND abs:"learning"` | 0 | – |
| A28 | `ti:"TCP-inspired"` | 0 | – |

### 5.6 Căutare web generală (unealta de căutare web a asistentului, nu Google Scholar)

| # | Interogare | Rezultat |
|---|---|---|
| W4 | `"AIMD" learning rate controller neural network training "congestion" inspired optimizer` | nicio lucrare CC→LR; Suen & Navlakha (1611.06937); optimizator PID (CVPR 2018, neverificat); ML→CC |
| W5 | `"additive increase" "multiplicative decrease" "learning rate" SGD deep network` | nicio lucrare CC→LR; SALERA (1709.01427) |
| W6 | `TCP Reno CUBIC inspired learning rate schedule deep learning` | MLCC/MLTCP (2402.09589, congestion control pentru joburi de antrenare); nicio lucrare CC→LR |
| W7 | `"congestion window" analogy "learning rate" neural network training adaptive AIMD paper` | 2110.04753; 1611.06937; 2402.09589 |
| W8 | `"bold driver" learning rate deep learning 2020..2026 arXiv` | nicio lucrare recentă despre bold driver; 2106.08767, 2507.01724 (controlul LR-ului, fără TCP) |
| W9 | `Buratto Levorato Badia "Drift Control Protocol" ...` | nimic despre DCP (lucrarea e confirmată doar prin S2 + Crossref) |
| W10 | `Jacobs 1988 "Increased rates of convergence through learning rate adaptation" pdf` | raportul tehnic UMass COINS 87-117 (folosit pentru notițe) |
| W11 | `Vogl Mangis Rigler Zink Alkon 1988 ... pdf` | Scholars' Mine (doar abstract); un proxy de bibliotecă cu PDF-ul Springer, **neutilizat** (acces neautorizat) |

### 5.7 Candidați noi (metadate verificate pe sursa din ultima coloană)

| Titlu | Autori | An | Venue | Link (verificat) | Ce face (din abstract) | Direcție |
|---|---|---|---|---|---|---|
| DCP: A TCP-Inspired Domain Adaptation in Dynamic Data Drift | Buratto, Levorato, Badia | 2026 | IEEE Trans. Network and Service Management 23:6707–6720 | https://doi.org/10.1109/TNSM.2026.3719234 (Crossref) | Tratează vârfurile erorii de clasificare drept congestie și folosește AIMD pentru frecvența de reantrenare a unui clasificator pe edge. | **CC → ML** (AIMD pe frecvența de reantrenare, nu pe LR) |
| Dynamics of Ethereum's EIP-1559 Transaction Fee Mechanism | Leonardos, Reijsbergen, Monnot, Piliouras | 2026 | Distributed Ledger Technologies: Research and Practice 5(4):1–29 | https://doi.org/10.1145/3773291 (Crossref) | Propune o regulă a taxei de bază cu un learning rate actualizat după o schemă AIMD. | loosely related (continuarea lui 2110.04753) |
| Momentum Based on Adaptive Bold Driver | Li, Lv | 2019 | IEEE ICME, pp. 1828–1833 | https://doi.org/10.1109/ICME.2019.00314 (Crossref) | Propune „adaptive bold driver” și o combină cu momentum pentru rețele de tip stacked attention (VQA). | loosely related (bold driver în deep learning, fără TCP) |
| Stochastic Gradient Descent: Going As Fast As Possible But Not Faster | Schoenauer-Sebag, Schoenauer, Sebag | 2017 | arXiv | https://arxiv.org/abs/1709.01427 (arXiv API) | Crește sau scade LR-ul SGD după un test statistic și detectează episoade catastrofale (explozia loss-ului) cu un test de change-point. | loosely related (LR reactiv la explozia loss-ului, fără TCP) |
| Using Inspiration from Synaptic Plasticity Rules to Optimize Traffic Flow in Distributed Engineered Networks | Suen, Navlakha | 2017 | Neural Computation 29(5):1204–1228 | https://doi.org/10.1162/neco_a_00945 (Crossref) | Formulează reguli de plasticitate sinaptică (LTP/LTD) drept coborâre distribuită pe gradient pentru controlul fluxului în rețele; citează Chiu & Jain. | neuro → CC (direcție inversă) |
| DALU: Adaptive Learning Rate Update in Distributed Deep Learning | Zhu, Tang | 2021 | IEEE SmartWorld/…, pp. 203–209 | https://doi.org/10.1109/SWC50871.2021.00036 (Crossref) | Ajustează LR-ul după fiecare epocă în funcție de acuratețea pe train față de epocile anterioare, în antrenare distribuită; citează Vogl. | loosely related (LR reactiv, fără TCP) |
| MLCC: A Congestion Control Technique to Accelerate ML Training (v1: „MLTCP”) | Zabreyko, Narang, Rajasekaran, Ghobadi | 2024 | arXiv | https://arxiv.org/abs/2402.09589 (arXiv API) | Modifică Reno/CUBIC/DCQCN ca joburile de antrenare DNN să-și intercaleze comunicarea în clustere GPU. | CC pentru joburi ML (nu LR) |
| Adaptive Federated Learning With Negative Inner Product Aggregation (NIPAFed) | Deng, Chen, Li, Zhao | 2024 (OpenAlex: 2023) | IEEE Internet of Things Journal 11(4):6570–6581 | https://doi.org/10.1109/JIOT.2023.3312059 (Crossref) | Folosește un algoritm de congestion control „inspired by TCP” pentru a prezice volumul de lucru al dispozitivelor în federated learning (problema stragglerilor). | CC → ML (volum de lucru per dispozitiv, nu LR) |
| CONCUR: High-Throughput Agentic Batch Inference of LLM via Congestion-Based Concurrency Control | Chen et al. | 2026 | arXiv (OpenAlex: ICML) | https://arxiv.org/abs/2601.22705 (arXiv API) | Control de admitere pentru cache-ul KV la inferență, inspirat din congestion control. | CC → sistem ML (nu LR) |
| A Communication-Efficient Local Differentially Private Algorithm in Federated Optimization | Alam, Shukla, Rao | 2023 | IEEE Access 11:58254–58268 | https://doi.org/10.1109/ACCESS.2023.3283503 (Crossref) | Algoritm AIMD cu confidențialitate diferențială pentru alocarea resurselor în optimizare federată. | loosely related |
| Extremely Large Minibatch SGD: Training ResNet-50 on ImageNet in 15 Minutes | Akiba, Suzuki, Fukuda | 2017 | arXiv (NIPS'17 workshop) | https://arxiv.org/abs/1711.04325 (arXiv API) | Folosește, printre altele, un „slow-start learning rate schedule”. | loosely related (terminologie TCP pentru warmup) |
| To Raise or Not To Raise: The Autonomous Learning Rate Question | Dong et al. | 2021 | arXiv | https://arxiv.org/abs/2106.08767 (arXiv API) | Controller autonom al LR-ului. | loosely related (fără TCP) |
| Revisiting Learning Rate Control | Henheik, Eimer, Lindauer | 2025 | arXiv | https://arxiv.org/abs/2507.01724 (arXiv API) | Compară paradigme de control al LR-ului (HPO multi-fidelity, scheduluri fixe, metode fără hiperparametri). | loosely related (fără TCP) |

BibTeX propus pentru o parte din ei: o listă locală de candidați (necomisă); intrările verificate au fost mutate în `docs/refs.bib` (5–6 dec 2026).

### 5.8 Rezultatul rundei 2

- **Nu am găsit nicio lucrare care să aplice AIMD sau alt algoritm de congestion control TCP pentru a ajusta learning rate-ul la antrenarea rețelelor neuronale** pe Semantic Scholar (6 din 7 interogări), OpenAlex (frază, relevanță, citări), arXiv și căutarea web generală.
- **Cel mai apropiat rezultat nou este DCP (Buratto et al., 2026)** (iar în aceeași familie CC → ML, NIPAFed, Deng et al. 2024, pentru volumul de lucru în federated learning). Ca și proiectul, tratează un salt al erorii drept congestie și aplică AIMD, dar AIMD controlează **frecvența reantrenării**, nu LR-ul.
- În literatura de optimizare există reguli de LR cu aceeași formă, fără referire la TCP: delta-bar-delta (Jacobs, raportul tehnic, p. 15) are creștere aditivă și scădere multiplicativă, per pondere; bold driver (Battiti 1989, p. 333) are creștere și scădere multiplicative. Detalii în `docs/literatura.md`.
- **Rămâne de făcut manual: Google Scholar** (secțiunea 6) și interogarea S7 pe Semantic Scholar. Până atunci, în raport se scrie „nu am găsit” cu lista interogărilor, nu „nu există”.

---

## 6. De rulat manual pe Google Scholar (de Alin, din browser)

**Google Scholar nu a fost căutat automat** (blochează accesul automat). Pentru fiecare interogare, notează aici data, numărul de rezultate raportat și primele rezultate relevante (minim primele 20).

**A. Căutări directe** (pe https://scholar.google.com, fără filtru de an):
1. `"AIMD" "learning rate" "neural network"`
2. `"additive increase" "multiplicative decrease" "learning rate"`
3. `"additive-increase" "multiplicative-decrease" "learning rate"`
4. `"congestion control" "learning rate schedule"`
5. `"congestion control" "learning rate" "stochastic gradient descent"`
6. `"TCP" "learning rate" "inspired" "deep learning"`
7. `"TCP-inspired" "learning rate"`
8. `"bold driver" "learning rate"`
9. `"bold driver" "deep learning"`
10. `"slow start" "learning rate" warmup "congestion"`
11. `"congestion window" "learning rate"`
12. `"AIMD" "step size" "gradient"`
13. `allintitle: AIMD learning rate`
14. `allintitle: congestion control learning rate`
15. `"Drift Control Protocol" Buratto` (pentru a găsi versiuni anterioare / înrudite ale DCP)

**B. Urmărirea citărilor** (pe pagina articolului → „Cited by” → bifează „Search within citing articles” → interogarea din coloana a doua):

| Articol (caută titlul exact) | Interogare în articolele care îl citează |
|---|---|
| Chiu & Jain 1989, *Analysis of the increase and decrease algorithms for congestion avoidance in computer networks* | `"learning rate"` ; `"neural network" training` ; `"step size"` |
| Jacobson 1988, *Congestion avoidance and control* | `"learning rate"` ; `"gradient descent"` |
| Vogl et al. 1988, *Accelerating the convergence of the back-propagation method* | `congestion` ; `TCP` ; `AIMD` |
| Battiti 1989, *Accelerated backpropagation learning: Two optimization methods* | `congestion` ; `TCP` ; `"additive increase"` |
| Jacobs 1988, *Increased rates of convergence through learning rate adaptation* | `congestion` ; `TCP` ; `AIMD` |
| Smith 2017, *Cyclical learning rates for training neural networks* | `congestion` ; `TCP` ; `AIMD` ; `"additive increase"` |
| Buratto et al. 2026, *DCP: A TCP-Inspired Domain Adaptation in Dynamic Data Drift* | (fără filtru: toate articolele care îl citează) |

**C. Pe Semantic Scholar** (https://www.semanticscholar.org, din browser): `congestion control inspired optimizer deep learning`, singura interogare care a rămas cu HTTP 429 în ambele runde.

---

## 7. Runda 3 (2026-12-06): texte complete pentru Vegas, CUBIC, BBR, Smith & Topin, Demšar + referință pentru Reno

Jurnalul descărcărilor și al căutărilor. Notițele sunt în `docs/literatura.md`, iar briefingul în `docs/briefing/cc_variante_1cycle_demsar.md`.

### 7.1 Descărcări directe

| # | Ce | URL | Rezultat |
|---|---|---|---|
| F1 | Smith & Topin, arXiv v3 | https://arxiv.org/pdf/1708.07120v3 | HTTP 200, PDF 18 p.; metadatele verificate prin arXiv API (`id_list=1708.07120`: v3, 2018-05-17) |
| F2 | Demšar, JMLR | https://jmlr.org/papers/volume7/demsar06a/demsar06a.pdf | HTTP 200, PDF 30 p. |
| F3 | CUBIC, copia autorilor | https://www.cs.princeton.edu/courses/archive/fall16/cos561/papers/Cubic08.pdf | HTTP 200, PDF 11 p. |
| F4 | BBR, ACM Queue | https://queue.acm.org/detail.cfm?id=3022184 | **HTTP 403** (curl și WebFetch); necitit |
| F5 | BBR, pagina Google Research | https://research.google/pubs/pub45646/ | HTTP 200, fără link la PDF |
| F6 | BBR, retipărire CACM 60(2):58–66 | https://www2.cs.arizona.edu/classes/cs525/papers/BBR.pdf | HTTP 200, PDF 9 p. (folosit) |
| F7 | Vegas, manuscris | https://cs.princeton.edu/courses/archive/fall06/cos561/papers/vegas.pdf | HTTP 200, PDF 22 p. (folosit) |
| F8 | RFC 5681 (text) | https://www.rfc-editor.org/rfc/rfc5681.txt | HTTP 200 |
| F9 | RFC 5681 (pagina info) | https://www.rfc-editor.org/info/rfc5681 | HTTP 200 |
| F10 | RFC 5681 (Crossref) | https://api.crossref.org/works/10.17487/RFC5681 | DOI, autori, publisher „RFC Editor”, 2009-09 confirmate |
| F11 | Jacobson 1990, [Jac90] | ftp://ftp.isi.edu/end2end/end2end-interest-1990.mail | fără răspuns (curl cod 000); NEVERIFICAT |

### 7.2 Căutări web (pentru a găsi copii ale textului complet)

| # | Interogare | Rezultat |
|---|---|---|
| W12 | `Cardwell Cheng Gunn Yeganeh Jacobson "BBR: Congestion-Based Congestion Control" pdf` | copia Arizona (F6); pagina Google Research (F5); draft-uri IETF BBR (necitite) |
| W13 | `Brakmo Peterson "TCP Vegas: End to End Congestion Avoidance on a Global Internet" pdf JSAC 1995` | copiile Princeton (F7), TAMU (cu antet JSAC, OCR; nedescărcată) și UCSD; raportul tehnic Arizona TR94-04 (nedescărcat) |

### 7.3 Ce nu s-a putut verifica

- Corespondența dintre paginile copiilor citite și versiunile publicate pentru:
  - Vegas (JSAC pp. 1465–1480);
  - CUBIC (OSR pp. 64–74);
  - BBR (Queue pp. 20–53; am citit CACM pp. 58–66);
  - Smith & Topin (SPIE).
- Direcția momentum-ului ciclic în 1cycle (nu e formulată în arXiv v3); termenul „annihilation” nu apare în v3.
- Nota Jacobson 1990.

---

## 8. Runda 4 (2026-12-10): verificarea analogiei plafon 1.0 ≈ rwnd, AIMD ≈ cwnd (D8)

Notițele sunt în `docs/verificare_analogie_rwnd_cwnd.md`. Am descărcat doar surse primare; nu am făcut căutări web.

| # | Data | Sursă | Ce | Rezultat |
|---|---|---|---|---|
| F12 | 2026-12-10 | rfc-editor.org | https://www.rfc-editor.org/rfc/rfc793.txt | HTTP 200, text complet |
| F13 | 2026-12-10 | rfc-editor.org | https://www.rfc-editor.org/info/rfc793 | HTTP 200 (după 301 la `/info/rfc793/`); „Obsoleted by RFC 9293” |
| F14 | 2026-12-10 | Crossref | https://api.crossref.org/works/10.17487/rfc0793 | 1 înregistrare: DOI 10.17487/rfc793, J. Postel, „RFC Editor”, 1981-09 |
| F15 | 2026-12-10 | ee.lbl.gov | https://ee.lbl.gov/papers/congavoid.pdf | HTTP 200, PDF 25 p., text extras cu PDFKit |
| F16 | 2026-12-10 | rfc-editor.org | https://www.rfc-editor.org/rfc/rfc5681.txt | HTTP 200 (descărcat din nou) |

Căutări în text (fără motor de căutare):
- `rwnd`: RFC 793 – 0 apariții; Jacobson LBL – 0; RFC 5681 – prezent (definit în §2, p. 3).
- „receive window”: RFC 793 – apare (`RCV.WND`, §3.2, p. 19 și altele).
- „minimum of … advertised window and cwnd”: Jacobson LBL – 3 apariții (p. 4, p. 11, p. 20).
