# Schița raportului din Overleaf

Ce trebuie să conțină documentul, cine scrie fiecare parte și ce verificăm înainte de trimitere.

**Important:**
- **Template-ul de la curs are prioritate.** Nu am putut vedea conținutul template-ului (link-ul de Overleaf nu se deschide fără cont). Dacă are alte secțiuni sau limite de pagini, adaptați schița de mai jos la el.
- **Textul îl scriem noi.** Profesorii au cerut să nu folosim LLM-uri pentru raport („mai bine scrieți greșit și uman”). Schița spune *ce* trebuie să conțină fiecare secțiune, nu *cum* să fie formulat.
- **Limba:** engleză sau română, oricare (ambele sunt acceptate), dar aceeași în tot documentul. Alegeți una acum.

## Actualizare de la P4 (10 dec)

Ce s-a schimbat în conținutul secțiunilor după LR range test. Cifrele: `docs/decizii.md` (D8, „LR range test”).

- **§4.3 Alegerea parametrilor – procedura e acum concretă:**
  - LR range test (Smith 2017) pe fiecare set → `lr_sigur` (sub limita de instabilitate) și `lr0*` (~1/3–1/4 din `lr_sigur`);
  - `lr_sigur` = `max_lr` la OneCycle; plafon 1.0 pentru schedulerele TCP, peste limită (D8);
  - `alpha_epoca` ≈ limita / 2, convertit pe pas cu `parametri_pe_pas()`.
- **§5.5 Grila:** un run în plus, ablația „AIMD cu `lr_max` = `lr_sigur`”, în E1 și E4.
- **§6 – subsecțiune nouă propusă: „Range test și comportamentul detectorului”** (P4). Figuri: `rezultate/lr_range/cifar10_s0_p1000.png`, `tweet_s0_p1000.png`, `imdb_s0_p1000.png` + tabelul cu alarmele detectorului din `decizii.md`.
- **§7 – blocaje noi:**
  - valorile depind de batch și de model; dacă se schimbă, range test-ul se reface;
  - range test-ul e făcut o singură dată, la începutul antrenării;
  - limita de instabilitate poate coborî în timpul antrenării (atunci apare NaN; vezi D7);
  - pe sentiment, detectorul dă alarme mai devreme (de la LR ≈ 0.23, înainte de minimul loss-ului), iar pe CIFAR-10 abia lângă explozie.

---

## Ce cere baremul pentru raportul preliminar

| # | Cerință | Unde apare în raport | Responsabil |
|---|---|---|---|
| 1 | minim 5 articole + ce s-a făcut până acum | §2 Related work | P1 |
| 2 | datele: sursă, validitate, la ce au fost folosite | §3 Date | P2 |
| 3 | EDA: dimensiune, varietate, câte surse, cine a colectat, metodologie | §3 Date | P2 |
| 4 | minim 4 modele pentru comparație | §4 Metode + §5 Setup | P4 + P3 |
| 5 | minim 2 metode de evaluare și comparație | §5.4 Evaluare | P1 |
| 6 | raport scris + cod care rulează + date + rezultate | tot raportul + link-uri în §9 | toți |
| + | strategii de modelare în funcție de resursele de calcul | §5 Setup | P3 |
| + | rezultate: evaluare calitativă, automată, comparații | §6 Rezultate | P1 + P3 + P4 |
| + | întrebări și blocaje | §7 | toți |

**Despre „minim 4 modele”:** la noi „modelele” comparate sunt în primul rând **metodele de LR** (5 baseline-uri + 5–6 variante TCP = peste 4), antrenate pe **mai multe arhitecturi** (SmallCNN, ResNet-18, MLP). Ca să fim siguri că acoperim cerința, spunem asta explicit în raport. Dacă e neclar, întrebați profesorii.

---

## Structura propusă

### Titlu, autori, rezumat (Abstract)
- **Cine:** P1, după ce sunt rezultatele (Mar 15 – Mie 16 dec).
- **Ce:** 4–6 propoziții: problema, ideea (AIMD pentru LR), ce am comparat, pe ce date, rezultatul principal preliminar.

### 1. Introducere
- **Cine:** P1 + P4.
- **Ce:**
  - de ce contează learning rate-ul și de ce e greu de ales;
  - analogia cu congestion control-ul din TCP (fereastra de congestie ↔ LR, pachet pierdut ↔ spike în loss);
  - **întrebarea de cercetare:** poate un controller de tip TCP să ajusteze LR-ul la fel de bine ca schedulerele clasice, fiind mai puțin sensibil la LR-ul inițial?
  - contribuțiile (2–4 bullet-uri): implementarea a 5–6 schedulere TCP, comparația cu 5 baseline-uri pe 2 tipuri de date, analiza sensibilității la lr0, legătura istorică.
- **Lungime:** ~0.5 pagini.

### 2. Related work
- **Cine:** P1.
- **Subsecțiuni:**
  - 2.1 Congestion control în rețele (Jacobson 1988, Chiu & Jain 1989, Vegas, CUBIC, BBR);
  - 2.2 Programarea și adaptarea learning rate-ului (bold driver, delta-bar-delta, Cyclical LR, SGDR, warmup, OneCycle, hypergradient);
  - 2.3 Arheologia ideii: cronologia 1988–2021, cele două comunități care au ajuns la idei asemănătoare;
  - 2.4 Ce lipsește / unde intrăm noi (rezultatul căutării de lucrări directe).
- **Figură:** cronologia (opțional, dar arată bine).
- **Lungime:** 1–1.5 pagini. **Minim 5 articole citate, ideal 10+.**

### 3. Date
- **Cine:** P2.
- **Subsecțiuni:**
  - 3.1 CIFAR-10: creatori, sursa imaginilor, etichetare, dimensiune, split-uri, probleme cunoscute (setul-părinte retras, erori de etichetare, duplicate), la ce a fost folosit;
  - 3.2 Sentiment din MTEB: ce e MTEB, seturile alese și de ce, aceleași întrebări;
  - 3.3 EDA: distribuția claselor, exemple, lungimea textelor;
  - 3.4 Preprocesare: augmentare, normalizare, split de validare, embedding-uri (modelul, trunchierea).
- **Tabel:** sumarul seturilor de date (vezi `P2_date_eda.md`).
- **Figuri:** 2–4 (grilă CIFAR, distribuția claselor, histograma lungimii textelor).
- **Lungime:** 1.5–2 pagini.

### 4. Metode
- **Cine:** P4.
- **Subsecțiuni:**
  - 4.1 Semnalul de congestie: EMA + prag, NaN, cooldown, warmup, limitele lr_min/lr_max;
  - 4.2 Schedulerele TCP: AIMD, MIMD, AIAD, Reno/Tahoe, CUBIC, Vegas – câte un paragraf și o formulă;
  - 4.3 Alegerea parametrilor: LR range test, parametri exprimați pe epocă, buget egal de reglare.
- **Tabel:** metodele și parametrii aleși.
- **Notații comune pentru tot raportul:** η = learning rate, α = creșterea aditivă, β = factorul de scădere, θ (sau „thr”) = pragul de congestie. Stabiliți-le o dată și folosiți-le peste tot.
- **Lungime:** 1–1.5 pagini.

### 5. Setup experimental
- **Cine:** P3 (+ P1 pentru 5.4).
- **Subsecțiuni:**
  - 5.1 Modele: SmallCNN, ResNet-18 adaptat, MLP;
  - 5.2 Antrenare: SGD + momentum, weight decay, batch, epoci, seed-uri, hardware;
  - 5.3 Baseline-uri: constant, step, cosine, OneCycle, ReduceLROnPlateau, cu setări;
  - 5.4 Evaluare (P1): metricile, testele statistice, corectitudinea comparației;
  - 5.5 Grila de experimente și bugetul de calcul: ce am rulat, ce nu și de ce.
- **Tabel:** grila de experimente (E1–E5).
- **Lungime:** ~1 pagină.

### 6. Rezultate (preliminare la mid-term)
- **Cine:** P1 (tabele, sensibilitate, teste), P4 (comportamentul schedulerelor), P3 (verifică cifrele).
- **Ce:**
  - 6.1 Experimentul de verificare pe digits (ce am învățat de acolo);
  - 6.2 Rezultatul principal: tabel cu acuratețea medie ± std pe CIFAR și sentiment;
  - 6.3 Sensibilitatea la lr0 (graficul-cheie al proiectului);
  - 6.4 Viteza: time-to-accuracy, curbe de învățare;
  - 6.5 Comportamentul schedulerelor (analiză calitativă): traiectorii LR, unde apar congestiile;
  - 6.6 Teste statistice.
- **Regulă:** fiecare figură și fiecare tabel are 1–3 propoziții de interpretare în text. Nu doar „vezi Figura 3”.
- **Lungime:** 1.5–2 pagini.

### 7. Întrebări, probleme și blocaje
- **Cine:** toți (fiecare adaugă bullet-urile lui).
- **Ce:** ce nu a mers, ce nu am apucat, ce nu știm sigur, unde avem nevoie de feedback. Exemple deja cunoscute:
  - alarme false din zgomotul batch-urilor;
  - rețeaua „moartă” pe care detectorul nu o mai vede;
  - transferul parametrilor între seturi de date;
  - buget de GPU limitat;
  - putere statistică mică la 3 seed-uri.
- Profesorii au spus explicit că mid-term-ul e o ocazie să identificăm probleme și să primim feedback, deci secțiunea asta contează.

### 8. Concluzii și pașii următori
- **Cine:** P1.
- **Ce:** 1 paragraf de concluzii preliminare + planul de după mid-term (rezumat din `DUPA_MIDTERM.md`).

### 9. Disponibilitate: cod, date, rezultate
- Link la repo GitHub, link la folderul de Drive (embedding-uri, CSV-uri), comanda care reproduce un experiment.

### Bibliografie
- `refs.bib`, gestionat de P1. Fiecare adaugă intrările pentru ce citează.

### Anexe (opțional)
- Toți hiperparametrii, tabele complete per seed, figuri suplimentare.

---

## Cum lucrăm în Overleaf

- **Fiecare scrie în secțiunea lui.** Ideal, câte un fișier `.tex` per secțiune (`sectiuni/03_date.tex` etc.), incluse cu `\input{}` în fișierul principal – așa nu vă suprascrieți unii pe alții.
- **Figurile** vin din `analyze.py` (P1) și din scripturile lui P4, exportate ca PDF sau PNG în `rezultate/figuri/` și urcate în Overleaf.
- **Tabelele** vin din `df.to_latex()` → nu le copiați de mână (se strecoară greșeli).
- **Citări:** `\cite{jacobson1988}` etc., cu cheile din `refs.bib`.

Exemplu de figură (structură, completați voi textul):
```latex
\begin{figure}[t]
  \centering
  \includegraphics[width=\linewidth]{figuri/sensibilitate_cifar.pdf}
  \caption{...}
  \label{fig:sensibilitate}
\end{figure}
```

---

## Calendar pentru raport

| Când | Ce |
|---|---|
| până Mie 9 dec | proiectul Overleaf creat din template, structura și `refs.bib` (P1) |
| Mie 9 – Dum 13 dec | se scriu secțiunile care nu depind de rezultate: §2 (P1), §3 (P2), §4 (P4), §5 (P3) |
| Lun 14 – Mar 15 dec | §6 Rezultate, cu tabelele și figurile reale |
| Mie 16 dec | §7, §8, rezumatul; fiecare citește tot raportul o dată |
| Joi 17 dec | verificarea finală (checklist-ul de mai jos), PDF, formular |

## Checklist înainte de trimitere

- [ ] minim 5 articole citate în §2 (ideal 10+), toate verificate
- [ ] §3 răspunde la: sursă, validitate, utilizări, dimensiune, varietate, câte surse, cine a colectat, metodologie
- [ ] EDA cu figuri
- [ ] minim 4 metode comparate, spus explicit
- [ ] minim 2 metode de evaluare, definite înainte de rezultate
- [ ] rezultate cu medie ± std, pe test
- [ ] fiecare figură și tabel are interpretare în text
- [ ] §7 probleme și blocaje
- [ ] link-uri la cod, date, rezultate – funcționale (deschise dintr-o fereastră incognito)
- [ ] codul rulează de la zero după instrucțiunile din README
- [ ] textul e scris de noi
- [ ] aceeași limbă în tot documentul, aceleași notații
- [ ] numele tuturor celor 4 membri + emailurile instituționale
