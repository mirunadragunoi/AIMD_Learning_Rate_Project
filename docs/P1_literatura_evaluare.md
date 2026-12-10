# P1 – Literatură + evaluare + coordonarea raportului

**Persoana:** `<nume>`
**Rol pe scurt:** cunoști ce s-a mai făcut (related work și „arheologia” ideii), stabilești cum comparăm metodele (metrici, teste statistice), scrii `analyze.py` care transformă CSV-urile în tabele și figuri și coordonezi documentul din Overleaf și trimiterea formularului.

Din barem, partea ta acoperă direct: **minim 5 articole** + ce s-a făcut până acum, **minim 2 metode de evaluare și comparație** și o mare parte din **rezultate**.

## Actualizare de la P4 (10 dec)

Detalii și cifre: `docs/decizii.md` (secțiunile „LR range test” și D8).

- **Rezultate noi, disponibile pentru raport:**
  - LR range test pe CIFAR-10, tweet și imdb: `rezultate/lr_range/*.csv` și `*.png`;
  - simularea detectorului de congestie pe range test: pe CIFAR-10, 0 alarme false înainte de minim și prima alarmă cu 15 pași înaintea exploziei (LR 0.169 vs. 0.215); pe sentiment, alarme treptate de la LR ≈ 0.23, la ~23% din pași între LR 0.3 și 2.
- **Ablația „AIMD cu plafon sigur”** (`lr_max` = `lr_sigur`; în E1 și E4) trebuie să apară în tabelele de rezultate, lângă AIMD cu plafon 1.0.
- **Metrici în plus de luat în calcul în `analyze.py`:** numărul de congestii pe rulare (suma coloanei `congestion`) și LR-ul mediu la care apar congestiile (media `lr` pe rândurile cu `congestion` = 1).
- **Smith (2017) e folosit acum direct în metodă** (LR range test pentru `lr_sigur` și `lr0*`), deci trebuie citat și în §4 Metode, nu doar în Related work.
- **Analogia pentru cele două plafoane (D8):** în TCP, emițătorul trimite cel mult min(fereastra de congestie, fereastra anunțată de receptor). Fereastra de congestie (cwnd) vine din Jacobson (1988); fereastra receptorului (rwnd) e controlul de flux din TCP-ul original (RFC 793, 1981). Plafonul 1.0 ≈ rwnd (limită fixă, largă), AIMD ≈ cwnd. De verificat în surse înainte de citare.
- **Metrica „rulări divergente”:** depinde de D7 (oprire la NaN), încă propunere; de stabilit cu P3 cum apare divergența în CSV.

---

## 1. Ce e deja făcut ✅

- Nimic din partea ta încă.
- **Ai deja date reale pentru `analyze.py`:** `rezultate/toy/*.csv` (de la P4), în formatul comun din `PLAN.md`. Nu mai trebuie să inventezi un CSV fals.

---

## 2. Dependențe și ordine

```
nimeni ──► tu (literatura)                  nu ești blocat
P4 ──rezultate/toy/*.csv──► tu              ✅ disponibil acum
P3 ──CSV-uri reale CIFAR/sentiment──► tu    din Mar 8 dec, complet ~Dum 13 dec
tu ──analyze.py (tabele + figuri)──► toți   gata înainte de Lun 14 dec
tu ──structura Overleaf + bibliografie──► toți   până Mie 9 dec
```

Lucrezi în paralel cu toată lumea. Singurul moment critic e Lun 14 – Mar 15 dec: atunci `analyze.py` trebuie să meargă pe datele reale fără modificări mari.

---

## 3. Sarcini până la mid-term (în ordinea recomandată)

### Sarcina 1 – citit și notițe (Vin 4 – Mar 8 dec)

Pentru fiecare articol, în `docs/literatura.md`, cu cuvintele tale:
```
### Autor et al. (an) – Titlu
- Referință completă:
- Ce problemă rezolvă:
- Ce propune / cum:
- Rezultatul principal:
- Legătura cu proiectul nostru:
- Ce citez din el în raport:
```

**Obligatorii (citește-le primele):**
1. Jacobson (1988) – *Congestion Avoidance and Control* (SIGCOMM). De aici vine AIMD în TCP.
2. Chiu & Jain (1989) – *Analysis of the Increase and Decrease Algorithms for Congestion Avoidance in Computer Networks*. Arată de ce AIMD converge, iar AIAD și MIMD nu – exact ablațiile noastre.
3. Smith (2017) – *Cyclical Learning Rates for Training Neural Networks* (WACV). Cel mai apropiat ca formă de AIMD + LR range test-ul pe care îl folosim.
4. Loshchilov & Hutter (2017) – *SGDR: Stochastic Gradient Descent with Warm Restarts* (ICLR). Cosine + restart-uri.
5. Vogl et al. (1988) – *Accelerating the Convergence of the Back-Propagation Method*; Battiti (1989) – *Accelerated Backpropagation Learning: Two Optimization Methods*. Regula „bold driver” ≈ MIMD.
6. Jacobs (1988) – *Increased Rates of Convergence Through Learning Rate Adaptation* (delta-bar-delta).

**Importante:**
7. Goyal et al. (2017) – *Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour* (warmup ≈ slow start).
8. Smith & Topin (2019) – *Super-Convergence* (OneCycle).
9. Ha, Rhee & Xu (2008) – *CUBIC: A New TCP-Friendly High-Speed TCP Variant*.
10. Brakmo & Peterson (1995) – *TCP Vegas: End to End Congestion Avoidance on a Global Internet*.
11. Baydin et al. (2018) – *Online Learning Rate Adaptation with Hypergradient Descent* (ICLR). O altă metodă care adaptează LR-ul din mers.

**Utile pentru discuție și după mid-term:**
12. Cohen et al. (2021) – *Gradient Descent on Neural Networks Typically Occurs at the Edge of Stability* (ICLR). Legătură teoretică: există un LR maxim stabil; AIMD „sondează” această limită cum TCP sondează lățimea de bandă.
13. Cardwell et al. (2016) – *BBR: Congestion-Based Congestion Control* (ACM Queue).
14. Reijsbergen et al. (2021) – *Transaction Fees on a Honeymoon: Ethereum's EIP-1559 One Month Later* (arXiv:2110.04753). Folosește AIMD pentru „learning rate”-ul mecanismului de taxe – exemplu că ideea circulă între domenii.
15. Demšar (2006) – *Statistical Comparisons of Classifiers over Multiple Data Sets* (JMLR). Pentru testele statistice.

**Pentru date** (le folosește P2, dar bibliografia o ții tu): Krizhevsky (2009), Muennighoff et al. (2023) – MTEB, Maas et al. (2011) – IMDB, Northcutt et al. (2021), Barz & Denzler (2020), Birhane & Prabhu (2021).

Verifică fiecare referință în sursa originală (an, conferință, titlu exact) și ia BibTeX-ul de pe Google Scholar, dblp sau site-ul conferinței.

### Sarcina 2 – a mai făcut cineva exact asta? (Sâm 5 – Dum 6 dec) ⚠ important

Barem: „ce s-a mai făcut până acum”. Trebuie să știm dacă există lucrări care aplică direct AIMD/congestion control la LR.

Caută pe Google Scholar, arXiv și Semantic Scholar:
- `"AIMD" "learning rate"`
- `congestion control learning rate neural network`
- `TCP inspired learning rate schedule`
- `"bold driver" learning rate`
- `additive increase multiplicative decrease optimization`

Atenție: multe rezultate sunt invers (ML folosit **pentru** congestion control). Pe acelea le menționezi pe scurt, dar nu sunt ce căutăm.

Ce găsești notezi în `docs/literatura.md`. Dacă există o lucrare foarte apropiată, **e esențial să o citim și să explicăm prin ce diferim**. Dacă nu găsești nimic direct, scrii asta explicit („nu am găsit lucrări care...”), cu interogările folosite.

### Sarcina 3 – „arheologia” ideii (Dum 6 – Mar 8 dec)

Cursul se numește *Arheologia mașinilor inteligente*, deci partea istorică e un punct forte. Construiește o **cronologie** (pentru raport și un slide):

| An | Rețele | Rețele neuronale / optimizare |
|---|---|---|
| 1988 | Jacobson – AIMD în TCP | Vogl et al. – bold driver; Jacobs – delta-bar-delta |
| 1989 | Chiu & Jain – teoria AIMD | Battiti – metode accelerate |
| 1994–95 | TCP Vegas | |
| 2008 | CUBIC | |
| 2016 | BBR | |
| 2017 | | Cyclical LR, SGDR, warmup (Goyal) |
| 2019 | | Super-convergence / OneCycle |
| 2021 | | Edge of stability |

Observația centrală: **în același an (1988), două comunități au ajuns independent la idei foarte asemănătoare** – ajustarea unui „debit” pe baza unui semnal de eșec.

### Sarcina 4 – designul evaluării → `docs/evaluare.md` (Dum 6 – Lun 7 dec)

Barem: minim 2 metode de evaluare. Propunere (alegeți cel puțin 2–3 principale):

| Metrică / metodă | Ce măsoară | Cum se calculează |
|---|---|---|
| **Acuratețea finală pe test** | performanța | ultima epocă; medie ± std pe 3 seed-uri |
| **Time-to-accuracy** | viteza | prima epocă la care `val_acc ≥ prag` (de ex. 90% din cea mai bună acuratețe a baseline-urilor) |
| **Aria sub curba val_acc** | viteza + stabilitatea per total | media `val_acc` pe toate epocile |
| **Robustețe la lr0** | sensibilitatea (ipoteza principală) | pentru fiecare metodă: acuratețea medie și cea mai proastă peste grila de lr0 |
| **Rulări divergente** | stabilitatea | câte rulări au terminat cu NaN sau acuratețe la nivelul ghicitului |
| **Test statistic** | e diferența reală sau noroc? | Wilcoxon signed-rank sau t-test pereche, pe perechi (seed, lr0) |

Despre testele statistice: cu doar 3 seed-uri, testele au putere mică. Spunem asta deschis în raport și folosim perechile (seed × lr0) ca să avem mai multe observații. Vezi Demšar (2006).

**Corectitudinea comparației** (de scris în raport): fiecare metodă primește același buget de reglare; același `lr_max` pentru metodele cu plafon (AIMD, OneCycle); același split de validare; deciziile se iau pe validare, nu pe test.

### Sarcina 5 – `src/analyze.py` (Mar 8 – Joi 10 dec)

Lucrează acum pe `rezultate/toy/`, apoi rulezi același cod pe datele reale.

Funcții:
- `incarca_tot(folder)` → un singur `pandas.DataFrame` din toate CSV-urile;
- `tabel_final(df)` → acuratețe medie ± std per (dataset, model, metodă);
- `time_to_accuracy(df, prag)`;
- `aria_sub_curba(df)`;
- `grafic_sensibilitate(df)` → acuratețe vs lr0, o linie per metodă (axa x logaritmică);
- `grafic_curbe(df)` → val_acc pe epoci, medie pe seed-uri;
- `teste_statistice(df, referinta="cosine")` → p-values pentru fiecare metodă vs referință;
- export: figuri `.pdf`/`.png` în `rezultate/figuri/`, tabele cu `df.to_latex()` în `rezultate/tabele/` → se copiază direct în Overleaf.

Rulare: `python -m src.analyze rezultate/toy/`.

### Sarcina 6 – Overleaf: structura și bibliografia (Mie 9 dec)

- Creezi proiectul din template, cu structura din `docs/OVERLEAF_SCHITA.md`.
- Pui toate referințele în `refs.bib`.
- Dai acces tuturor; fiecare scrie în secțiunea lui.

### Sarcina 7 – rularea experimentelor (Mar 8 – Dum 13 dec)

Rulezi și tu bucata ta din grilă (P3 o împarte în 4).

### Sarcina 8 – rezultatele + verificarea finală (Lun 14 – Joi 17 dec)

- Rulezi `analyze.py` pe toate CSV-urile, pui tabelele și figurile în Overleaf.
- Treci prin checklist-ul de barem din `OVERLEAF_SCHITA.md`.
- Ești responsabil de **trimiterea formularului** (https://forms.gle/RDScb7Ja9EBKvMW98): PDF-ul raportului + link la repo + link la Drive cu date și rezultate.

---

## 4. Ce scrii în Overleaf

| Secțiune | Ce conține | Lungime orientativă |
|---|---|---|
| **Introducere** (împreună cu P4) | motivația, întrebarea de cercetare, contribuțiile | ~0.5 pagini |
| **Related work** | congestion control; LR schedules și adaptarea LR-ului; cronologia / arheologia; ce lipsește (unde intrăm noi) – minim 5 articole, ideal 10+ | ~1–1.5 pagini |
| **Metode de evaluare** | metricile și testele de mai sus + corectitudinea comparației | ~0.5 pagini |
| **Rezultate** (împreună cu P3, P4) | tabelul principal, graficul de sensibilitate, curbele, testele statistice | ~1 pagină |

Text scris de tine, cu cuvintele tale (cerința profesorilor).

## 5. Ce prezinți la mid-term (propunere)

- **Slide de titlu + întrebarea de cercetare.**
- **Slide „Ce s-a mai făcut” / cronologia 1988–2021.**
- **Slide „Cum evaluăm”.**
- **Slide „Rezultate”** (împreună cu P3/P4): tabel + sensibilitate.

## 6. Capcane de evitat

- **Nu cita articole pe care nu le-ai deschis.** Verifică anul, titlul și conferința în sursa originală.
- **Nu cita din memorie numere** (acuratețe, procente) – doar din articol.
- **Nu raporta rezultate pe validare ca rezultate finale** – tabelul final e pe test.
- **Media fără deviație standard nu spune nimic** la 3 seed-uri.

## 7. Checklist

- [ ] `docs/literatura.md` cu notițe pe 6 articole obligatorii
- [ ] căutarea de lucrări directe (AIMD + LR) documentată
- [ ] 10+ articole cu notițe
- [ ] cronologia „arheologică”
- [ ] `docs/evaluare.md`
- [ ] `analyze.py` testat pe `rezultate/toy/`
- [ ] Overleaf creat din template + `refs.bib`
- [ ] bucata ta din grilă rulată
- [ ] tabele + figuri finale în Overleaf
- [ ] verificarea checklist-ului de barem
- [ ] formularul trimis
- [ ] slide-urile tale
