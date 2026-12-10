# Literatură – notițe pe articole

Câte o secțiune per articol, după șablonul de mai jos (scrise de P1, cu cuvintele proprii). Referințele verificate sunt în `docs/refs.bib`; căutarea de lucrări directe e în `docs/cautare_lucrari.md`.

```
### Autor et al. (an) – Titlu
- Referință completă:
- Ce problemă rezolvă:
- Ce propune / cum:
- Rezultatul principal:
- Legătura cu proiectul nostru:
- Ce citez din el în raport:
```

## Cum au fost completate notițele de mai jos (5 dec 2026)

- Fiecare câmp trimite la pagina / secțiunea din **versiunea textului care a fost efectiv descărcată și citită** (coloana „Text folosit” de mai jos). Unde versiunea citită nu e versiunea publicată, numerele de pagină sunt ale versiunii citite, nu ale volumului.
- „Legătura cu proiectul nostru” descrie doar corespondența factuală dintre ce e în articol și ce face proiectul (după `docs/PLAN.md`); nu conține aprecieri.
- Nimic nu e completat din memorie. Ce nu a putut fi verificat e marcat NEVERIFICAT.

| bibkey | Text folosit | Tip |
|---|---|---|
| `jacobson1988` | https://ee.lbl.gov/papers/congavoid.pdf – versiune „very slightly revised”, nov. 1988, autori Jacobson & Karels, 25 pagini (p. 1 spune: „If you wish to reference this work, please cite [12]” = SIGCOMM '88) | text complet, **dar nu versiunea din proceedings** (pp. 314–329); paginile de mai jos = paginile PDF-ului LBL |
| `chiujain1989` | https://www.cse.wustl.edu/~jain/papers/ftp/cong_av.pdf – scan al articolului din revistă (antet p. 1: „Computer Networks and ISDN Systems 17 (1989) 1-14”); fără strat de text, citit prin OCR (macOS Vision) + verificare vizuală a paginilor 4 și 12 | text complet, versiunea publicată; paginile = paginile revistei (1–14) |
| `smith2017` | https://arxiv.org/pdf/1506.01186v6 (arXiv v6, 4 apr. 2017), 10 pagini | text complet, **versiunea arXiv**; paginile = paginile PDF arXiv, nu pp. 464–472 din WACV |
| `loshchilov2017` | https://arxiv.org/pdf/1608.03983v5 (arXiv v5, 3 mai 2017; antet „Published as a conference paper at ICLR 2017”), 16 pagini | text complet; paginile = paginile PDF |
| `vogl1988` | doar abstractul: https://scholarsmine.mst.edu/math_stat_facwork/1421 (Scholars' Mine, Missouri S&T, „Document Version: Citation”, fără PDF) | **doar abstract**; Springer (https://doi.org/10.1007/BF00332914) cere autentificare; OpenAlex: `oa_status: closed` |
| `battiti1989` | https://content.wolfram.com/sites/13/2018/02/03-4-2.pdf (PDF găzduit de Complex Systems), strat OCR existent + verificare vizuală a paginilor 333 și 339 | text complet, versiunea publicată; paginile = paginile revistei (331–342) |
| `jacobs1988` | https://web.cs.umass.edu/publication/docs/1987/UM-CS-1987-117.pdf – **COINS Technical Report 87-117, 2 nov. 1987**, același titlu, 31 pagini; citit prin OCR + verificare vizuală a p. 15 | text complet al **raportului tehnic precursor**, NU al articolului din *Neural Networks* 1(4):295–307; textul revistei nu a fost accesat |

Observație pentru `refs.bib` – **aplicat**: paginile 331–342 ale lui `battiti1989` (antetul PDF-ului Battiti, p. 331) sunt acum în `refs.bib`.

---

### Jacobson (1988) – Congestion Avoidance and Control

- **Referință completă:** Jacobson, V. *Congestion Avoidance and Control.* SIGCOMM '88, ACM, pp. 314–329, DOI 10.1145/52324.52356 (vezi `refs.bib`). Text citit: versiunea revizuită LBL, nov. 1988, Jacobson & Karels (p. 1, nota de subsol: „very slightly revised version of a paper originally presented at SIGCOMM '88”).
- **Ce problemă rezolvă:** „congestion collapse” din Internet, oct. 1986: debitul LBL → UC Berkeley a scăzut de la 32 Kbps la 40 bps (p. 1). Autorii scriu că „much of the cause lies in transport protocol implementations (not in the protocols themselves)” (p. 1).
- **Ce propune / cum:**
  - Principiul „conservation of packets”: un pachet nou intră în rețea doar când unul vechi iese (p. 2). Trei moduri în care principiul eșuează (p. 2).
  - Șapte algoritmi introduși în 4BSD TCP; articolul descrie (i)–(v): estimarea varianței RTT, backoff exponențial al timer-ului, slow-start, politica de ack, ajustarea dinamică a ferestrei (p. 2).
  - **Slow-start** (§1, p. 3–4): `cwnd = 1` la pornire sau după o pierdere, `+1` la fiecare ack; fereastra crește exponențial, în timp `R log2 W` (p. 4).
  - **Semnalul de congestie** (§3, p. 8–9): pierderea unui pachet din cauza deteriorării e rară, deci un timeout ≈ pierdere ≈ congestie; semnalul vine „automat” de la rețelele existente (p. 9).
  - **Multiplicative decrease** (p. 9): `W_i = d·W_{i-1}`, `d < 1`, motivat printr-un model de ordinul întâi al cozii (`L_i = N + γ L_{i-1}`), în care la congestie cozile cresc exponențial, deci sursa trebuie să reducă cel puțin la fel de repede (p. 9).
  - **Additive increase** (p. 10): `W_i = W_{i-1} + u`, `u ≪ W_max`. Creșterea multiplicativă e respinsă explicit: „This is a mistake. The result will oscillate wildly and, on the average, deliver poor throughput” (p. 10). Constantele: `d = 0.5`, `u = 1` (p. 10). Implementare: la timeout `cwnd` = jumătate din fereastră; la fiecare ack `cwnd += 1/cwnd` (p. 10).
  - Nota 7 (p. 9): schema endnode e copiată după schema lui Jain („We copied Jain's scheme ...”).
  - Slow-start și congestion avoidance sunt „independent algorithms with completely different objectives” (p. 11); combinarea lor cu `ssthresh` e în Anexa B (p. 20).
- **Rezultatul principal:** patru conexiuni TCP simultane pe o legătură de 230,4 Kbps: fără congestion avoidance, 4.000 din 11.000 de pachete trimise au fost retransmisii (Fig. 8, p. 13); cu congestion avoidance, 89 din 8.281 (≈1%) (Fig. 9, p. 14). Fig. 10 (p. 15): după slow-start urmează ~20 s de „damped oscillation”, apoi expeditorii merg la lățimea de bandă a legăturii.
- **Legătura cu proiectul nostru:**
  - Corespondența fereastră ↔ LR și pierdere ↔ salt de loss e o alegere a proiectului (`PLAN.md`, „Semnalul de congestie (v1)”), nu o afirmație a articolului.
  - Proiectul folosește un semnal derivat din loss (`batch_loss > EMA·1.15` sau NaN/inf), analog rolului timeout-ului din p. 9.
  - Anexa D (p. 22–23) dă justificarea lui `d = 0.5` (dacă a apărut o conexiune nouă, lățimea de bandă disponibilă s-a înjumătățit) și spune că `u = 1` „is almost certainly too large” (p. 23). Ambele sunt argumente specifice rețelelor; proiectul trebuie să-și justifice separat factorii.
  - Algoritmul „slow-start” e asociat în `P1_literatura_evaluare.md` cu warmup-ul (Goyal et al.); în articol, slow-start pornește de la `cwnd = 1` și crește exponențial (p. 4), nu liniar.
- **Ce citez din el în raport:** originea AIMD în TCP (p. 9–10); respingerea creșterii multiplicative (p. 10); constantele `d = 0.5`, `u = 1` (p. 10); separarea slow-start / congestion avoidance (p. 11); recunoașterea originii în schema lui Jain (nota 7, p. 9). În raport se citează versiunea SIGCOMM '88 (cerința autorilor, p. 1), iar paginile de mai sus trebuie re-verificate pe versiunea din proceedings dacă se dau citate cu pagină – **NEVERIFICAT** corespondența paginilor.

### Chiu & Jain (1989) – Analysis of the Increase and Decrease Algorithms for Congestion Avoidance in Computer Networks

- **Referință completă:** Chiu, D.-M., Jain, R. *Computer Networks and ISDN Systems* 17(1):1–14, 1989, DOI 10.1016/0169-7552(89)90019-6 (antet p. 1; `refs.bib`).
- **Ce problemă rezolvă:** cum trebuie să își crească / scadă sarcina (fereastra sau rata) `n` utilizatori care împart o resursă și primesc doar un bit de feedback (supraîncărcat / subîncărcat), astfel încât sistemul să ajungă la o stare eficientă și echitabilă (abstract, p. 1; §1.1, p. 3).
- **Ce propune / cum:**
  - Distincția „knee” (punctul după care debitul crește puțin, dar timpul de răspuns crește mult) vs „cliff” (punctul în care încep pierderile); congestion avoidance = funcționare la knee, sarcina oscilează în jurul lui (Fig. 1, p. 2).
  - Model: timp discret, feedback binar `y(t)`, sincron pentru toți utilizatorii, o singură resursă bottleneck (§1.1 p. 3; §1.3 p. 3–4).
  - Controale liniare `x_i(t+1) = a_I + b_I x_i(t)` (creștere) / `a_D + b_D x_i(t)` (scădere) și cele patru cazuri: MIMD, AIAD, AIMD, MIAD (§1.3, p. 4).
  - Patru criterii: eficiență, echitate (indicele `F(x) = (Σx_i)² / (n Σx_i²)`), distributivitate, convergență (măsurată prin „responsiveness” = timp și „smoothness” = amplitudinea oscilațiilor) (§1.4, p. 4–5, Fig. 3).
  - Reprezentare vectorială pentru 2 utilizatori: linia de eficiență și linia de echitate (Fig. 4, §2.1, p. 6).
- **Rezultatul principal:**
  - AIMD converge spre punctul optim (Fig. 5, p. 7); AIAD oscilează pe o dreaptă la 45° și converge la eficiență, dar nu la echitate (Fig. 6, p. 7).
  - Câștigul de echitate pe pas crește cu `c = a/b`; pentru `c = 0` echitatea rămâne aceeași (ec. 6–7, p. 8). (Pentru MIMD, `a = 0` atât la creștere cât și la scădere, deci `c = 0` – deducție din ec. 7, nu frază din articol.)
  - **Propoziția 1** (p. 9): pentru convergență distribuită la eficiență și echitate fără trunchiere, scăderea trebuie să fie multiplicativă, iar creșterea trebuie să aibă o componentă aditivă (opțional și una multiplicativă cu coeficient ≥ 1).
  - **Propoziția 3** (p. 12): pentru fezabilitate și convergență optimă la echitate, creșterea aditivă și scăderea multiplicativă.
  - Compromisul responsiveness–smoothness: timpul până la `X_goal` (`t_e`) scade cu `a` și `b`, iar depășirea maximă (`s_e = |an + (b−1)X_goal|`) crește cu `a` și `b` (§3.1, p. 12).
  - Controalele neliniare sunt considerate prea sensibile la parametrii sistemului (§4–5, p. 13).
- **Legătura cu proiectul nostru:**
  - Ablațiile AIMD / MIMD / AIAD din `P4_schedulere_congestie.md` corespund cazurilor din §1.3 (p. 4).
  - Rezultatele de convergență ale articolului sunt despre **n utilizatori** și despre **echitate între ei** (p. 3–5); proiectul are un singur controller (un singur LR). Criteriul de eficiență (sarcina totală aproape de `X_goal`, p. 4) are un analog direct; criteriul de echitate nu are.
  - Compromisul responsiveness–smoothness (p. 12) corespunde alegerii lui `alpha` (creștere) și a factorului de scădere din proiect.
  - Ipotezele de feedback sincron și fără întârziere (p. 3; întrebările deschise despre întârziere și asincronism, §5.1, p. 13–14) – în proiect semnalul vine din loss-ul pe batch, cu zgomot; articolul nu tratează zgomotul.
- **Ce citez din el în raport:** definițiile celor patru politici (p. 4); Fig. 5 / Fig. 6 (p. 7); Propozițiile 1 și 3 (p. 9, p. 12); compromisul `t_e` / `s_e` (p. 12); limitele modelului (sincron, n utilizatori) (p. 3, p. 13–14).

### Smith (2017) – Cyclical Learning Rates for Training Neural Networks

- **Referință completă:** Smith, L. N. *2017 IEEE WACV*, pp. 464–472, DOI 10.1109/WACV.2017.58 (`refs.bib`). Text citit: arXiv:1506.01186v6.
- **Ce problemă rezolvă:** alegerea valorii și a programului LR-ului global, care altfel cere multe experimente (abstract, p. 1; §1, p. 1).
- **Ce propune / cum:**
  - LR-ul variază ciclic între `base_lr` și `max_lr` în loc să scadă monoton; fereastră triunghiulară, aleasă fiindcă e cea mai simplă formă: „because it is the simplest function that incorporates this idea”; celelalte forme încercate (Welch, Hann) „all produced equivalent results” (§3.1, p. 2; Fig. 2).
  - Variante: `triangular2` (amplitudinea se înjumătățește la fiecare ciclu) și `exp_range` (limitele scad cu `gamma^iteration`) (p. 3).
  - `stepsize` = 2–10 × iterațiile dintr-o epocă; oprirea antrenării la sfârșit de ciclu (§3.2, p. 3).
  - **LR range test**: o rulare de câteva epoci cu LR crescut liniar; `base_lr` = valoarea la care acuratețea începe să crească, `max_lr` = valoarea la care creșterea devine „ragged” sau scade; alternativ `base_lr` = 1/3 sau 1/4 din `max_lr` (§3.3, p. 3–4).
  - Intuiții date de autor: traversarea mai rapidă a platourilor de tip „saddle point” și faptul că LR-ul optim e probabil între limite (p. 2–3).
- **Rezultatul principal:**
  - CIFAR-10 (arhitectura Caffe): `triangular2` atinge 81,4% în 25.000 de iterații, cât `fixed` în 70.000 (Tabelul 1, p. 4; Fig. 1, p. 1).
  - O politică `decay` (doar scădere liniară) ajunge la 78,5%, interpretat de autor ca dovadă că „both increasing and decreasing the learning rate are essential” (p. 5).
  - Pe ResNet / Stochastic Depth / DenseNet (medie pe 5 rulări), CLR dă acuratețe similară sau mai bună decât LR fix (Tabelul 4, p. 6).
  - Cu metode adaptive (Adam, RMSprop etc.), beneficiul CLR e uneori redus (Tabelul 3, p. 5).
- **Legătura cu proiectul nostru:**
  - Proiectul folosește LR range test-ul (variantă proprie, pe loss) pentru `lr_sigur` și `lr0*` (`docs/decizii.md`, D8) – metoda e din §3.3 (p. 3–4).
  - CLR e un program **fix** (nu reacționează la loss); AIMD din proiect schimbă LR-ul **în funcție de un semnal**. Ambele au faze de creștere și de scădere a LR-ului.
  - Afirmația „this cyclical learning rate (CLR) method practically eliminates the need to tune the learning rate” (§1, p. 1) privește aceeași întrebare ca ipoteza de sensibilitate la lr0 a proiectului.
  - Smith compară CLR cu metode adaptive și scrie că „CLR is likely most similar to the SGDR method” (§2, p. 2).
- **Ce citez din el în raport:** definiția CLR și a politicii triunghiulare (p. 2–3); LR range test (p. 3–4); rezultatul `decay` vs `triangular` (p. 5).

### Loshchilov & Hutter (2017) – SGDR: Stochastic Gradient Descent with Warm Restarts

- **Referință completă:** Loshchilov, I., Hutter, F. *ICLR 2017*, https://openreview.net/forum?id=Skq89Scxx (`refs.bib`). Text citit: arXiv:1608.03983v5 (antet „Published as a conference paper at ICLR 2017”).
- **Ce problemă rezolvă:** îmbunătățirea performanței „anytime” a SGD la antrenarea rețelelor adânci (abstract, p. 1).
- **Ce propune / cum:**
  - Restart-uri „warm” simulate prin creșterea bruscă a LR-ului, păstrând parametrii curenți (§3, p. 4).
  - În fiecare rulare `i`, LR-ul scade după cosinus: `η_t = η_min + ½(η_max − η_min)(1 + cos(π T_cur / T_i))` (ec. 5, p. 4); `T_cur` se actualizează la fiecare batch (p. 4).
  - Perioada poate crește cu factorul `T_mult` după fiecare restart (p. 4); `η_max`, `η_min` sunt ținute constante „for the sake of simplicity” (p. 4).
  - Soluția recomandată după primul restart e cea de la sfârșitul ultimei rulări, la `η_min` (p. 4).
  - Lucrări înrudite: schema „function scheme” a lui O'Donoghue & Candès face restart „whenever the objective function increases” (§2.2, p. 3); CLR (Smith) e „closely-related ... but does not focus on restarts” (p. 3).
- **Rezultatul principal:**
  - WRN-28-10, CIFAR-10/100: rezultate comparabile sau mai bune cu „2× to 4× fewer epochs” decât programul standard (p. 2; §4.2, p. 6).
  - Ansamblu din snapshot-uri: 3,14% / 16,21% eroare pe CIFAR-10 / CIFAR-100 (Tabelul 2, p. 7).
  - Tabelul 1 (p. 6): mediane pe 5 rulări (2 pentru WRN-28-20); autorii notează că bold-ul din tabel „is not based on statistical tests (too few runs)” (p. 6).
  - Pe ImageNet redus la 32×32, autorii propun, ca interpretare posibilă (nu ca rezultat demonstrat): „An interpretation of this might be that while the initial learning rate seems to be very important, SGDR reduces the problem of improper selection of the latter by scanning / annealing from the initial learning rate to 0” (§4.5, p. 9); în concluzie: „SGDR might also reduce the problem of learning rate selection” (p. 11).
- **Legătura cu proiectul nostru:**
  - Cosine annealing e baseline-ul de referință în `analyze.py` (`teste_statistice(df, referinta="cosine")`, `P1_literatura_evaluare.md` §3 Sarcina 5).
  - Setup-ul experimental SGD momentum 0,9, weight decay 5e-4 (§4.1, p. 4) coincide cu cel din `PLAN.md` (Setup experimental).
  - Observația de la p. 9 / p. 11 e o interpretare a autorilor legată de sensibilitatea la LR-ul inițial, ipoteza a doua a proiectului.
  - Restart-ul SGDR e declanșat de ceas (`T_i`), nu de un semnal; schema O'Donoghue & Candès menționată la p. 3 e declanșată de creșterea funcției obiectiv.
  - Nota despre lipsa testelor statistice (p. 6) e relevantă pentru `docs/evaluare.md`.
- **Ce citez din el în raport:** ec. 5 (p. 4); 2–4× mai puține epoci (p. 2, p. 6); interpretarea posibilă a autorilor despre LR-ul inițial („might”, p. 9, p. 11), citată ca interpretare, nu ca rezultat.

### Vogl et al. (1988) – Accelerating the Convergence of the Back-Propagation Method

**DOAR ABSTRACT.** Textul complet nu a fost accesat (Springer cu autentificare; Scholars' Mine are doar citarea + abstractul). Câmpurile de mai jos se bazează numai pe abstractul de pe https://scholarsmine.mst.edu/math_stat_facwork/1421.

- **Referință completă:** Vogl, T. P., Mangis, J. K., Rigler, A. K., Zink, W. T., Alkon, D. L. *Biological Cybernetics* 59(4–5):257–263, 1988, DOI 10.1007/BF00332914 (`refs.bib`; Scholars' Mine: „Sep 1988”).
- **Ce problemă rezolvă (abstract):** numărul mare de iterații până la convergență al back-propagation.
- **Ce propune / cum (abstract):** trei modificări: (1) actualizare după tot setul de pattern-uri (batch), (2) learning rate-ul η „varied dynamically so that the algorithm utilizes a near-optimum η”, (3) momentum α pus la zero când un pas nu reduce eroarea totală și repus abia după un pas util.
- **Rezultatul principal:** NEVERIFICAT (abstractul spune doar că modificările „can greatly accelerate convergence”; nu dă cifre).
- **Legătura cu proiectul nostru:** semnalul „failure of a step to reduce the total error” (abstract) e același tip de semnal ca în proiect (loss în creștere). **Factorii exacți de creștere/scădere ai LR-ului NU apar în abstract** – descrierea cu factor de creștere și factor de scădere vine din Battiti (1989), p. 333, care atribuie strategia lui [7,16] = Lapedes & Farber (1986) și Vogl et al. (1988).
- **Ce citez din el în raport:** doar ce e în abstract. Asocierea „bold driver ≈ MIMD” din `P1_literatura_evaluare.md` se sprijină pe Battiti (p. 333), nu pe textul lui Vogl (NEVERIFICAT în Vogl).

### Battiti (1989) – Accelerated Backpropagation Learning: Two Optimization Methods

- **Referință completă:** Battiti, R. *Complex Systems* 3(4):331–342, 1989 (antet p. 331; paginile sunt în `refs.bib`).
- **Ce problemă rezolvă:** convergența lentă a coborârii pe gradient în back-propagation și „meta-optimizarea” parametrilor (LR, momentum) lăsată utilizatorului (p. 331–332).
- **Ce propune / cum:**
  - Metoda 1, **„bold driver”** (§2, p. 333): se monitorizează energia `E(w_n)` după fiecare schimbare a ponderilor; dacă `E` scade, LR-ul se înmulțește cu `ρ`; dacă `E` crește, LR-ul se înmulțește cu `σ`, ultima schimbare **e anulată** și se încearcă din nou, până la un pas care scade energia.
  - Valori euristice: `ρ ≈ 1.1`, `σ ≈ 0.5` (p. 333).
  - Creșterea exponențială (`ε = ε_0 ρ^n`) e preferată celei liniare pentru că „it *will* typically cause an ‘accident’ after a limited number of steps”, iar accidentele „are productive” fiindcă după ele LR-ul e resetat la o valoare potrivită suprafeței locale (p. 333).
  - Strategia e atribuită lui [7,16] (Lapedes & Farber 1986; Vogl et al. 1988) (p. 333, referințele p. 341). Actualizare după tot setul de pattern-uri (p. 333).
  - Metoda 2: gradient conjugat cu căutări liniare inexacte (§3, p. 334–336).
- **Rezultatul principal:**
  - Bold driver: performanță „close and usually better than” LR-ul fix optimizat; `ρ` și `σ` „can be fixed once and for all”, iar performanța nu depinde critic de ele, „provided that the heuristic guidelines given above are respected” (p. 334).
  - Funcția de paritate (Tabelul 4, p. 339): cicluri medii backprop cu parametri optimi (Tesauro & Janssens) 95 / 265 / 1200 vs bold driver 123 / 225 / 564 pentru 2 / 3 / 4 intrări.
  - Gradientul conjugat: accelerare de aproximativ un ordin de mărime (p. 336; p. 340).
- **Legătura cu proiectul nostru:**
  - Bold driver = creștere multiplicativă (`×ρ`) + scădere multiplicativă (`×σ`) a LR-ului global, declanșată de creșterea loss-ului (p. 333) – aceeași formă ca varianta MIMD din proiect.
  - Diferență factuală: bold driver **anulează pasul** care a crescut energia (p. 333); din `PLAN.md` interfața de scheduler doar modifică LR-ul (`on_batch_end`), fără a reveni la ponderile anterioare.
  - Bold driver lucrează pe gradientul complet (batch) (p. 333), proiectul pe mini-batch-uri (zgomot în semnal).
  - Argumentul „accidentele sunt productive” (p. 333) e opusul argumentului lui Jacobson împotriva creșterii multiplicative (Jacobson, p. 10).
  - Rezultatul „nu depinde critic de ρ, σ”, cu condiția respectării ghidurilor euristice („provided that the heuristic guidelines given above are respected”, p. 334), e o afirmație de robustețe comparabilă cu ipoteza proiectului despre lr0.
- **Ce citez din el în raport:** regula bold driver cu `ρ ≈ 1.1`, `σ ≈ 0.5` (p. 333); argumentul pentru creșterea exponențială (p. 333); robustețea la `ρ`, `σ` (p. 334); atribuirea către Vogl et al. (p. 333).

### Jacobs (1988) – Increased Rates of Convergence Through Learning Rate Adaptation

**Text citit = raportul tehnic COINS 87-117 (2 nov. 1987), nu articolul din *Neural Networks* 1(4):295–307.** Paginile de mai jos sunt ale raportului. Diferențele dintre raport și articolul publicat sunt NEVERIFICATE.

- **Referință completă:** Jacobs, R. A. *Neural Networks* 1(4):295–307, 1988, DOI 10.1016/0893-6080(88)90003-2 (`refs.bib`). Precursor citit: COINS Technical Report 87-117, University of Massachusetts, 2 nov. 1987.
- **Ce problemă rezolvă:** convergența lentă a coborârii pe gradient (steepest descent) în rețele, respectând „locality constraint” (fiecare pondere se actualizează doar cu informație locală) (§1, p. 2; §3, p. 3–4).
- **Ce propune / cum:**
  - Analiza din teoria filtrelor adaptive: când valorile proprii ale matricei de autocorelație diferă mult, LR-ul e limitat de `λ_max` și pașii pe direcția `λ_min` sunt mici (§4, p. 5–6).
  - **Patru euristici** (§6, p. 8–9): (1) fiecare parametru are propriul LR; (2) LR-urile variază în timp; (3) dacă derivata are același semn mai mulți pași la rând, LR-ul crește; (4) dacă semnul alternează, LR-ul scade. Autorul notează că euristicile pot eșua pe văi la 45° față de axe (p. 9).
  - Momentum ca implementare a euristicilor (§7, p. 9–10) și limitele lui (§8, p. 12).
  - Regula delta-delta (coborâre pe gradient în spațiul LR-urilor), respinsă practic din cauza instabilității (§9–10, p. 12–14).
  - **Regula delta-bar-delta** (§11, p. 15, ec. 4): `Δε(t) = κ` dacă `δ̄(t−1)·δ(t) > 0`; `−φ·ε(t)` dacă `δ̄(t−1)·δ(t) < 0`; `0` altfel, cu `δ̄` medie exponențială a derivatelor. Textul: „the delta-bar-delta rule increments learning rates linearly, but decrements them exponentially” (p. 15).
- **Rezultatul principal:** pe XOR, multiplexer și binary-to-local, delta-bar-delta și hibridul cu momentum converg în mai puține epoci decât steepest descent; pe binary-to-local media epocilor: steepest descent 58.144,1, momentum 7.212,3, delta-bar-delta 2.154,2, hibrid 871,5 (Tabelul 7, p. 28). Cu aceiași parametri pe toate trei sarcinile, ordinea se păstrează (Tabelul 8, p. 29; §13.5, p. 28).
- **Legătura cu proiectul nostru:**
  - Delta-bar-delta are forma **creștere aditivă (`+κ`) / scădere multiplicativă (`×(1−φ)`)** a LR-ului (p. 15) – aceeași formă ca AIMD, dar per pondere, nu global.
  - Semnalul e diferit: concordanța semnului gradientului (p. 15), nu creșterea loss-ului.
  - Justificarea dată de Jacobs (p. 15): creșterea liniară evită LR-uri prea mari, scăderea exponențială păstrează LR-urile pozitive și permite scădere rapidă.
  - §13.5 (p. 26, p. 28) testează aceiași parametri pe mai multe sarcini – o întrebare de robustețe apropiată de cea a proiectului.
- **Ce citez din el în raport:** cele patru euristici (p. 8–9); ec. 4 și fraza „increments ... linearly, but decrements ... exponentially” (p. 15). **Înainte de a cita cu pagină, trebuie verificat în articolul din revistă** (paginile de aici sunt ale raportului).

---

## Notițe adăugate 6 dec 2026: variante de congestion control, 1cycle, Demšar

| bibkey | Text folosit | Tip / pagini |
|---|---|---|
| `brakmo1995` | https://cs.princeton.edu/courses/archive/fall06/cos561/papers/vegas.pdf, copie de manuscris (22 pagini numerotate 1–22, fără antetul revistei); verificare vizuală a p. 7 | text complet, **nu versiunea tipărită din JSAC** (pp. 1465–1480); paginile = paginile manuscrisului; corespondența cu JSAC e NEVERIFICATĂ |
| `ha2008` | https://www.cs.princeton.edu/courses/archive/fall16/cos561/papers/Cubic08.pdf, 11 pagini, fără antet de revistă | text complet, **copie a autorilor**; paginile = paginile PDF; corespondența cu *ACM SIGOPS OSR* 42(5):64–74 e NEVERIFICATĂ |
| `cardwell2016` | https://www2.cs.arizona.edu/classes/cs525/papers/BBR.pdf = **retipărirea din *Communications of the ACM* 60(2):58–66, feb. 2017** (DOI 10.1145/3009824, tipărit pe p. 58); pagina ACM Queue (https://queue.acm.org/detail.cfm?id=3022184) a răspuns HTTP 403 | text complet al retipăririi CACM, **nu al versiunii din ACM Queue** 14(5); paginile = paginile tipărite CACM (58–66) |
| `smithtopin2019` | https://arxiv.org/pdf/1708.07120v3 (arXiv v3, 17 mai 2018, „Preprint. Work in progress.”), 18 pagini | text complet al **versiunii arXiv v3**, nu al versiunii SPIE; paginile = paginile PDF |
| `demsar2006` | https://jmlr.org/papers/volume7/demsar06a/demsar06a.pdf (antet p. 1: „Journal of Machine Learning Research 7 (2006) 1–30”) | text complet, versiunea publicată; paginile = paginile revistei |

### Brakmo & Peterson (1995) – TCP Vegas: End to End Congestion Avoidance on a Global Internet

- **Referință completă:** Brakmo, L. S., Peterson, L. L. *IEEE JSAC* 13(8):1465–1480, 1995, DOI 10.1109/49.464716 (`refs.bib`). Text citit: copia de manuscris (vezi tabelul).
- **Ce problemă rezolvă:** Reno detectează congestia doar prin pierderi: „TCP Reno’s congestion detection and control mechanism uses the loss of segments as a signal that there is congestion in the network. It has no mechanism to detect the incipient stages of congestion—before losses occur” (§3.2, p. 6). „Reno needs to create losses to find the available bandwidth of the connection” (p. 6).
- **Ce propune / cum:**
  - Trei tehnici: un nou mecanism de retransmisie, un mecanism de congestion avoidance și un slow-start modificat (§3, p. 4). Toate schimbările sunt doar la expeditor (p. 1).
  - **Semnalul nu mai e doar pierderea**, ci diferența dintre debitul așteptat și cel măsurat, care crește odată cu RTT-ul: „Vegas’ congestion avoidance actions are based on changes in the estimated amount of extra data in the network, and not only on dropped segments” (p. 7).
  - `BaseRTT` = minimul RTT-urilor măsurate (p. 7).
  - `Expected = WindowSize / BaseRTT`. `Actual` = octeții trimiși într-un RTT, împărțiți la RTT-ul măsurat, calculat o dată pe RTT (p. 7).
  - `Diff = Expected − Actual`, cu două praguri `α < β` (p. 7):
    - dacă `Diff < α`, fereastra crește **liniar** în RTT-ul următor;
    - dacă `Diff > β`, fereastra scade **liniar**;
    - între praguri, fereastra rămâne neschimbată.

    Verificat vizual pe p. 7.
  - Pragurile sunt exprimate în buffere: „we set α to one and β to three” (p. 8). Intervalul dintre ele „provides a damping effect” (p. 9).
  - La pierderi, Vegas păstrează codul de timeout al lui Reno și reduce fereastra doar pentru pierderi apărute după ultima reducere (§3.1, p. 5–6).
  - Slow-start modificat: creștere exponențială „only every other RTT”; trece în modul liniar când rata reală scade sub cea așteptată cu echivalentul unui buffer (§3.3, p. 12).
- **Rezultatul principal:** „between 37 and 71% better throughput than Reno”, cu „between one-fifth and one-half as much data” retransmis (§1, p. 1; §6, p. 19). Pe Internet (UA–NIH), la 1 MB: Reno 53,00 KB/s, Vegas-1,3 72,50 KB/s, Vegas-2,4 75,30 KB/s (Tabelul 1, p. 14).
- **Legătura cu proiectul nostru:**
  - Vegas are trei regimuri (creștere / menținere / scădere, toate liniare), declanșate de un semnal **anterior pierderii**. Proiectul folosește un semnal derivat din loss (`PLAN.md`).
  - Vegas apare în proiect ca variantă planificată (`PLAN.md`, structura: „AIMD, MIMD, AIAD, Reno, CUBIC (+ Vegas)”).
- **Ce citez din el în raport:**
  - semnalul bazat pe diferența așteptat–real, care crește cu RTT-ul (p. 7);
  - regula cu α/β și valorile 1 și 3 (p. 7–8);
  - citatul despre Reno, care „needs to create losses” (p. 6).

### Ha, Rhee & Xu (2008) – CUBIC: A New TCP-Friendly High-Speed TCP Variant

- **Referință completă:** Ha, S., Rhee, I., Xu, L. *ACM SIGOPS Operating Systems Review* 42(5):64–74, 2008, DOI 10.1145/1400097.1400105 (`refs.bib`). Text citit: copia autorilor (vezi tabelul).
- **Ce problemă rezolvă:** TCP standard crește fereastra cu un pachet pe RTT, ceea ce subutilizează legăturile rapide și lungi. Exemplul din articol: 10 Gbps și 100 ms RTT dau ~100.000 de pachete BDP; creșterea de la jumătate durează „about 50,000 RTTs which amounts to 5000 seconds (1.4 hours)” (§1, p. 1).
- **Ce propune / cum:**
  - Fereastra crește după o funcție cubică de **timpul scurs de la ultima reducere** (nu per RTT) (§3.2, p. 4, ec. 1–2):
    - `W(t) = C(t − K)^3 + W_max`;
    - `K = ∛(W_max·β / C)`.
  - `W_max` = fereastra la care a apărut evenimentul de pierdere (p. 4).
  - Forma curbei: concavă până la `W_max` (platou), apoi convexă („maximum probing”) (§3.2, p. 4; §3.5, p. 5).
  - **Semnalul e tot pierderea:** „When a packet loss occurs, CUBIC reduces its window size by a factor of β. We set β to 0.2” (§3.6, p. 5). În Algoritmul 1 (p. 4): `cwnd ← cwnd·(1−β)`, cu `β = 0.2` și `C = 0.4`.
  - **Regiunea TCP-friendly:** dacă `cwnd` e sub fereastra pe care ar avea-o TCP standard, `W_tcp(t) = W_max(1−β) + 3β/(2−β)·t/RTT`, se folosește aceasta (§3.3, p. 5, ec. 4).
  - **Fast convergence:** dacă noul `W_max` e mai mic decât precedentul, `W_max` e redus suplimentar (§3.7, p. 5).
  - Creșterea independentă de RTT: „its window growth depends only on the real time between two consecutive congestion events” (§1, p. 2).
- **Rezultatul principal:** articolul documentează designul, implementarea și evoluția CUBIC ca algoritm implicit în Linux. CUBIC a înlocuit BIC-TCP „as the default TCP algorithm in 2006 after version 2.6.18” (§1, p. 2). Evaluarea experimentală e în §6 (p. 7–10); nu am extras din ea cifre.
- **Legătura cu proiectul nostru:**
  - CUBIC e una dintre variantele proiectului (`PLAN.md`). În CUBIC, creșterea depinde de timpul de la ultima scădere și se aplatizează în jurul ultimului punct de eșec `W_max` (p. 4).
  - Scăderea e multiplicativă, cu factor `1−β = 0.8`, nu 0.5 (p. 4–5).
  - Autorii notează: „A side effect of setting β to a smaller value than 0.5 is slower convergence” (p. 5).
- **Ce citez din el în raport:** ec. 1–2 (p. 4); `β = 0.2` și declanșarea la pierdere (p. 5); independența față de RTT (p. 2).

### Cardwell et al. (2016) – BBR: Congestion-Based Congestion Control

- **Referință completă:** Cardwell, N., Cheng, Y., Gunn, C. S., Hassas Yeganeh, S., Jacobson, V. *ACM Queue* 14(5):20–53, 2016, DOI 10.1145/3012426.3022184 (`refs.bib`). Text citit: retipărirea din *CACM* 60(2):58–66, 2017 (vezi tabelul).
- **Ce problemă rezolvă:** congestion control-ul bazat pe pierderi: „Today TCP’s loss-based congestion control—even with the current best of breed, CUBIC—is the primary cause of these problems” (p. 58).
  - Cu buffere mari, pierderile apar târziu, deci bufferele rămân pline („bufferbloat”).
  - Cu buffere mici, pierderea e interpretată greșit ca congestie, deci debitul e mic (p. 58).
- **Ce propune / cum:**
  - Două mărimi ale drumului: `RTprop` (timpul de propagare dus-întors) și `BtlBw` (lățimea de bandă a bottleneck-ului) (p. 58).
  - Punctul optim de funcționare: `inflight = BtlBw × RTprop` (BDP) (p. 59; Fig. 1, p. 60).
  - Estimări:
    - `RTprop` = minimul RTT pe o fereastră `W_R` („typically tens of seconds to minutes”) (p. 61);
    - `BtlBw` = maximul ratei de livrare pe o fereastră `W_B` („typically six to 10 RTTs”) (p. 61).
  - Controlul: „pacing_rate is BBR’s primary control parameter”; un parametru secundar, `cwnd_gain`, „bounds inflight to a small multiple of the BDP” (p. 61).
  - În pseudocod (Fig. 3, p. 62), pasul dintre pachete e `packet.size / (pacing_gain × BtlBw)`, iar expedierea se oprește dacă `inflight ≥ cwnd_gain × bdp`.
  - Sondare: în ProbeBW, BBR petrece periodic un RTprop cu `pacing_gain > 1` și apoi unul cu `< 1` pentru a goli coada (p. 62). Ciclul de câștiguri din Fig. 4 (p. 62): 1.25, 0.75, apoi 1.00 de mai multe ori.
  - Startup folosește un câștig de `2/ln2` (căutare binară a lui `BtlBw`); Drain folosește inversul lui (p. 63).
  - ProbeRTT reduce `inflight` la patru pachete pentru cel puțin un RTT, când estimarea `RTprop` nu s-a actualizat „for many seconds” (p. 63–64).
  - **Nu e bazat pe pierderi:** „a direct consequence of BBR not using loss as a congestion indicator” (p. 64).
- **Rezultatul principal:**
  - În rețeaua B4 a Google, debitul BBR e „consistently 2 to 25 times greater than CUBIC’s” (p. 64).
  - Pe o cale SUA–Europa, după mărirea bufferului de recepție: 2 Gbps cu BBR față de 15 Mbps cu CUBIC (p. 64).
- **Legătura cu proiectul nostru:** BBR e un exemplu de controller care **măsoară un model al căii** (`BtlBw`, `RTprop`) în loc să reacționeze la un semnal de eșec. Proiectul nu are, în `PLAN.md`, o variantă de tip BBR.
- **Ce citez din el în raport:** cele două mărimi și estimatorii lor (p. 58, p. 61); `pacing_rate` ca parametru principal (p. 61); fraza despre nefolosirea pierderii (p. 64).

### Smith & Topin (2019) – Super-Convergence: Very Fast Training of Neural Networks Using Large Learning Rates

- **Referință completă:** Smith, L. N., Topin, N. SPIE, *Artificial Intelligence and Machine Learning for Multi-Domain Operations Applications*, 2019, DOI 10.1117/12.2520589 (`refs.bib`). Text citit: arXiv:1708.07120v3.
- **Ce problemă rezolvă:** antrenarea mai rapidă prin LR-uri foarte mari; fenomenul numit „super-convergence” (abstract, p. 1).
- **Ce propune / cum:**
  - **CLR** e definit prin limite minimă și maximă și un `stepsize`; un ciclu are doi pași, unul de creștere și unul de scădere, cu variație liniară (§3, p. 3).
  - **LR range test:** LR-ul pornește de la zero sau de la o valoare foarte mică și crește liniar într-o rulare preliminară. „The learning rate at this peak is the largest value to use as the maximum learning rate bound when using CLR. The minimum learning rate can be chosen by dividing the maximum by a factor of 3 or 4” (§3, p. 3).
    - În această versiune, „peak” = vârful acurateței pe test (Fig. 2a, p. 3).
  - **Definiția 1cycle (citat complet):** „always use one cycle that is smaller than the total number of iterations/epochs and allow the learning rate to decrease several orders of magnitude less than the initial learning rate for the remaining iterations. We named this learning rate policy ‘1cycle’” (§3, p. 3).
  - **Faza finală:** în v3, cuvântul „annihilation” nu apare. Faza de după ciclu e descrisă doar prin fraza de mai sus (LR-ul scade „several orders of magnitude” sub valoarea inițială).
  - **Momentum ciclic:**
    - apare doar ca interval în tabele și text: „cyclical momentum in the range of 0.9 to 0.85” (p. 7); coloana „CM” din Tabelul 2, cu valori ca 0.95–0.85 (p. 7);
    - **direcția** (momentum scade când LR-ul crește) **nu e formulată explicit în v3** – NEVERIFICAT aici. Suplimentul menționează Smith (2018), arXiv:1803.09820, ca studiu al efectelor combinate ale LR-ului, batch size-ului, momentum-ului și weight decay-ului (p. 13; referința la p. 10); acel articol nu a fost citit.
  - Principiul de regularizare: „large learning rates regularize the training, hence requiring a reduction of all other forms of regularization” (abstract, p. 1; și p. 3–4).
- **Rezultatul principal:**
  - Resnet-56 pe Cifar-10: regimul constant pe porțiuni ajunge la 91,2% după ~80.000 de iterații, iar super-convergence la 92,4% după 10.000 (§1, p. 1; Fig. 1a).
  - Câștigul crește când datele de antrenare sunt puține (Tabelul 1, p. 6; §6, p. 9).
  - Weight decay de `10^−3` „prevents super-convergence” (supliment, p. 18).
- **Legătura cu proiectul nostru:**
  - OneCycle e baseline în proiect și primește `max_lr` = `lr_sigur` din LR range test; schedulerele TCP au plafonul `lr_max` = 1.0 (`docs/decizii.md`, D8, decis de P4, de anunțat echipei).
  - Definiția lui `max_lr` diferă între articole:
    - Smith & Topin (v3, p. 3): vârful acurateței;
    - Smith 2017 (p. 3–4): punctul în care acuratețea „slows, becomes ragged, or starts to fall”.
    - Proiectul trebuie să spună ce criteriu folosește.
- **Ce citez din el în raport:** definiția 1cycle (p. 3); regula `max_lr` / `min_lr = max_lr / 3 sau 4` (p. 3); rezultatul de la p. 1.

### Demšar (2006) – Statistical Comparisons of Classifiers over Multiple Data Sets

- **Referință completă:** Demšar, J. *JMLR* 7:1–30, 2006 (antet p. 1; `refs.bib`).
- **Ce problemă rezolvă:** lipsa unei proceduri standard pentru compararea statistică a mai multor algoritmi **pe mai multe seturi de date** (abstract, p. 1; §3, p. 4).
- **Ce propune / cum:**
  - **Recomandarea (abstract, p. 1):** „the Wilcoxon signed ranks test for comparison of two classifiers and the Friedman test with the corresponding post-hoc tests for comparison of more classifiers over multiple data sets”.
  - **Împotriva testului t pereche** (§3.1.2, p. 6–7), trei motive:
    1. comensurabilitatea diferențelor între seturi de date;
    2. „unless the sample size is large enough (∼30 data sets), the paired t-test requires that the differences … are distributed normally”, iar testele de normalitate au putere mică pe eșantioane mici;
    3. outlierii.
  - **Wilcoxon** (§3.1.3, p. 7–8):
    - ordonează diferențele după valoarea absolută;
    - „assumes commensurability of differences, but only qualitatively”;
    - nu presupune normalitate;
    - e mai puțin sensibil la outlieri;
    - presupune diferențe continue, deci rezultatele nu trebuie rotunjite;
    - e mai puțin puternic decât testul t când ipotezele acestuia sunt îndeplinite și poate fi mai puternic când nu sunt (p. 8).
  - **Testul semnului** (§3.1.4, p. 8–9) e mai slab decât Wilcoxon și presupune doar observații (seturi de date) independente (p. 9).
  - **Mai mulți clasificatori** (§3.2, p. 9–14):
    - testele pereche repetate sunt problematice (comparații multiple) (p. 9);
    - ANOVA cu măsurători repetate presupune normalitate și sfericitate, „therefore does not seem to be a suitable omnibus test” (p. 10);
    - Friedman ordonează algoritmii pe fiecare set de date (p. 11), cu corecția Iman–Davenport (p. 11);
    - post-hoc: Nemenyi pentru toți-contra-toți, cu `CD = q_α √(k(k+1)/6N)` (p. 11–12);
    - față de o metodă de control, Bonferroni–Dunn sau Holm, mai puternice decât Nemenyi în acest caz (p. 12–13); Holm e „more powerful than the Bonferroni-Dunn’s” (p. 13).
  - **Diagramele CD** pentru prezentarea rezultatelor (abstract, p. 1; §5, p. 27).
- **Rezultatul principal:** „the non-parametric tests, namely the Wilcoxon and Friedman test are suitable for our problems … They are safer than parametric tests since they do not assume normal distributions or homogeneity of variance” (§5, p. 27).
- **Legătura cu proiectul nostru – potrivirea cadrului (doar ce spune articolul):**
  - Cadrul lui Demšar e **mai multe seturi de date independente**. „Sample size” înseamnă **numărul de seturi de date**, „as small as five and is usually well below 30” (p. 5).
  - Articolul separă explicit acest caz de comparația pe **un singur set de date**:
    - pe un singur set, se calculează media și varianța peste reantrenări pe eșantioane aleatoare, iar „Since these samples are usually related, a lot of care is needed in designing the statistical procedures and tests that avoid problems with biased estimations of variance” (p. 5);
    - pentru setul unic, comunitatea trece de la testele t pereche pe fold-uri la McNemar și 5×2 cross-validation (§1, p. 1–2);
    - Demšar nu tratează acest caz („the problem of correct statistical tests for comparing classifiers on a single data set is not related to the comparison on multiple data sets in the sense that we would first have to solve the former problem in order to tackle the latter”, p. 5; și „comparisons using a single data set are pestered by the biased variance estimations due to dependencies between the samples”, p. 26–27).
  - **Cadrul nostru** (`PLAN.md`): un dataset principal (CIFAR-10), cu perechi (seed, lr0), plus un set de sentiment. Perechile (seed, lr0) pe același dataset **nu** sunt seturi de date independente în sensul lui Demšar.
  - Faptul că recomandările lui (Wilcoxon / Friedman) se aplică perechilor (seed, lr0) **nu e afirmat în articol**. Aplicarea lor în proiect trebuie justificată separat, iar raportul trebuie să spună că e o extindere, nu ce recomandă Demšar.
- **Ce citez din el în raport:**
  - recomandarea din abstract (p. 1);
  - motivele împotriva testului t (p. 6–7);
  - ipotezele Wilcoxon (p. 7–8);
  - Friedman + Nemenyi / Holm (p. 11–13);
  - distincția un set / mai multe seturi (p. 5) – ca limită a evaluării noastre.
