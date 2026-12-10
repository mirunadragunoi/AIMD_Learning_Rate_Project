# Verificarea surselor (verificator independent)

> Notă (6 dec 2026): `docs/refs_candidati.bib`, menționat mai jos, a fost o listă locală de candidați și nu e în repo; toate intrările marcate OK au fost mutate în `docs/refs.bib`. Jurnalul de mai jos e păstrat neschimbat.

## Verificare refs.bib — 5 Dec 2026

**Ce am verificat:** toate cele 22 de intrări din `docs/refs.bib`, comparate câmp cu câmp cu sursa primară, plus notele din comentariile `refs.bib` și rândurile din tabelul de la §3 din `docs/cautare_lucrari.md`. Am refăcut totul independent, fără să mă bazez pe verificarea anterioară.

**Cum am verificat:**
- **Crossref.** Am folosit `https://api.crossref.org/works/<DOI>` pentru toate cele 14 DOI-uri din intrări și pentru cele 4 DOI-uri din note.
- **arXiv.** Am folosit API-ul `https://export.arxiv.org/api/query?id_list=...` pentru 7 intrări și pentru 8 rânduri din `cautare_lucrari.md`.
- **Paginile editorilor:**
  - jmlr.org;
  - aclanthology.org (BibTeX oficial);
  - complex-systems.com, unde am citit și prima pagină a PDF-ului, transformată în imagine;
  - cs.toronto.edu, unde am citit și prima pagină a PDF-ului;
  - datasets-benchmarks-proceedings.neurips.cc (meta tags și BibTeX oficial);
  - iclr.cc/virtual (paginile posterelor ICLR 2018 și 2021).
- **Surse blocate:**
  - OpenReview (atât site-ul, cât și API-ul v1/v2) a răspuns cu „ChallengeRequiredError 403”.
  - dblp (site-ul și API-ul de căutare) a răspuns cu pagina anti-bot Anubis.
  - Pagina articolului SPIE din spiedigitallibrary.org a venit goală.

  Unde aceste surse lipseau, am folosit alte surse primare, indicate în tabel.

**Legendă:** OK = toate câmpurile prezente sunt corecte. „OK, incomplet” = ce e scris e corect, dar lipsesc câmpuri pe care sursa primară le dă (corecturile sunt mai jos). WRONG = valoare greșită. NEVERIFICAT = nu am putut confirma.

### Tabel de verdicte

| # | Cheie | Verdict | Detalii / sursă |
|---|---|---|---|
| 1 | jacobson1988 | OK | https://api.crossref.org/works/10.1145/52324.52356 dă tipul proceedings-article, autorul „V. Jacobson”, titlul „Congestion avoidance and control”, containerul „Symposium proceedings on Communications architectures and protocols”, eveniment SIGCOMM88, pp. 314-329, 1988-08, editor ACM. Am verificat și notele: 10.1145/52325.52356 = CCR 18(4):314-329, 1988; 10.1145/205447.205462 = CCR 25(1):157-187, 1995 (Crossref). |
| 2 | chiujain1989 | OK | https://api.crossref.org/works/10.1016/0169-7552(89)90019-6 dă: Dah-Ming Chiu, Raj Jain; Computer Networks and ISDN Systems 17(1):1-14, 1989-06; Elsevier. Pagina autorului (https://www.cse.wustl.edu/~jain/papers/cong_av.htm) confirmă „Vol. 17, No. 1, June 1989, pp. 1-14”. |
| 3 | brakmo1995 | OK | https://api.crossref.org/works/10.1109/49.464716 dă: L.S. Brakmo, L.L. Peterson; IEEE JSAC 13(8):1465-1480, 1995. Am verificat și nota: 10.1145/190314.190317 = „TCP Vegas”, Brakmo, O'Malley, Peterson, SIGCOMM '94, pp. 24-35, 1994 (Crossref). |
| 4 | ha2008 | OK | https://api.crossref.org/works/10.1145/1400097.1400105 dă titlul „CUBIC”, subtitlul „a new TCP-friendly high-speed TCP variant”, autorii Ha, Rhee, Xu, ACM SIGOPS Operating Systems Review 42(5):64-74, 2008-07. |
| 5 | cardwell2016 | OK | https://api.crossref.org/works/10.1145/3012426.3022184 dă autorii Cardwell, Cheng, Gunn, Yeganeh, Jacobson, „Queue” 14(5):20-53, 2016-10. Crossref are subtitlul „Measuring bottleneck bandwidth and round-trip propagation time”, pe care bib îl omite (acceptabil, nota îl menționează). Bib scrie „ACM Queue” pentru „Queue”, ceea ce e acceptabil. Am verificat și nota: 10.1145/3009824 = CACM 60(2):58-66, 2017 (Crossref). |
| 6 | vogl1988 | OK | https://api.crossref.org/works/10.1007/bf00332914 dă autorii Vogl, Mangis, Rigler, Zink, Alkon (în această ordine), Biological Cybernetics 59(4-5):257-263, 1988-09. Cosmetic: `number = {4-5}` poate deveni `{4--5}`. |
| 7 | battiti1989 | OK, incomplet (paginile NEVERIFICAT rezolvate) | https://www.complex-systems.com/abstracts/v03_i04_a02/ dă titlul, autorul Roberto Battiti (Caltech), Volume 3, Issue 4. Pe pagina 1 a PDF-ului editorului (https://content.wolfram.com/sites/13/2018/02/03-4-2.pdf, transformată în imagine) scrie „Complex Systems 3 (1989) 331–342”. **Pagini: 331--342.** |
| 8 | jacobs1988 | OK | https://api.crossref.org/works/10.1016/0893-6080(88)90003-2 dă: Robert A. Jacobs; Neural Networks 1(4):295-307, 1988. |
| 9 | smith2017 | OK | https://api.crossref.org/works/10.1109/wacv.2017.58 dă: Leslie N. Smith; 2017 IEEE WACV, pp. 464-472, 2017-03, IEEE. |
| 10 | loshchilov2017 | OK (OpenReview blocat) | Pe https://arxiv.org/abs/1608.03983 (API), autorii sunt Loshchilov și Hutter, titlul e identic, iar comentariul autorilor spune „ICLR 2017 conference paper”. Forumul OpenReview Skq89Scxx nu s-a putut deschide (anti-bot). Titlul v5 corespunde (v2 se numea „...with Restarts”, fără „Warm”, după rezultatul căutării web). |
| 11 | goyal2017 | OK | Pe https://arxiv.org/abs/1706.02677 (API) apar toți cei 9 autori, în ordinea din bib, iar comentariul e „Tech report (v2: correct typos)”. Nu are journal_ref, deci `@misc` e corect. |
| 12 | smithtopin2019 | OK, incomplet (volumul rezolvat, numărul articolului parțial) | https://api.crossref.org/works/10.1117/12.2520589 dă: Smith, Topin; container „Artificial Intelligence and Machine Learning for Multi-Domain Operations Applications”; editor Tien Pham; SPIE; 2019-05-10. **Volumul 11006** apare în `resource.primary.URL` de la Crossref: `https://www.spiedigitallibrary.org/conference-proceedings-of-spie/11006/2520589/...`. **Numărul articolului 1100612** apare doar în URL-ul SPIE `.../conference-proceedings-of-spie/11006/1100612/...` găsit prin căutare web. Pagina SPIE nu s-a putut încărca, așa că numărul articolului e confirmat doar prin URL-ul editorului, nu prin textul paginii. |
| 13 | baydin2018 | OK | La https://arxiv.org/abs/1703.04782 (API), journal_ref = „Sixth International Conference on Learning Representations (ICLR), Vancouver, Canada, April 30 -- May 3, 2018. https://openreview.net/forum?id=BkrsAzWAb”. https://iclr.cc/virtual/2018/poster/14 dă „Poster”, iar autorii sunt Baydin, Cornish, Martínez [Rubio], Schmidt, Wood. |
| 14 | cohen2021 | OK | https://iclr.cc/virtual/2021/poster/2577 dă „2021 Poster”, autorii Cohen, Kaur, Li, Kolter, Talwalkar. arXiv 2103.00065 are comentariul „ICLR 2021”. |
| 15 | reijsbergen2021 | OK | https://api.crossref.org/works/10.1109/Blockchain53845.2021.00034 dă cei 6 autori în ordinea din bib, 2021 IEEE International Conference on Blockchain, pp. 196-204, 2021-12. arXiv 2110.04753 are comentariul „IEEE Blockchain-2021”. Diacriticele (Daniël, Barnabé) vin din arXiv; Crossref le dă fără diacritice. |
| 16 | demsar2006 | OK | https://jmlr.org/papers/v7/demsar06a.html: „Janez Demšar; 7(1):1−30, 2006”. |
| 17 | krizhevsky2009 | OK; instituția rămâne NEVERIFICAT | Pagina 1 a PDF-ului (https://www.cs.toronto.edu/~kriz/learning-features-2009-TR.pdf, transformată în imagine) conține „Learning Multiple Layers of Features from Tiny Images / Alex Krizhevsky / April 8, 2009”. Am extras textul din PDF și n-am găsit „Toronto” sau „University” în fluxurile de text. Instituția nu apare deci în document, iar găzduirea pe cs.toronto.edu nu e o dovadă suficientă. Se poate adăuga `month = apr`. |
| 18 | muennighoff2023 | OK | https://api.crossref.org/works/10.18653/v1/2023.eacl-main.148 dă: Muennighoff, Tazi, Magne, Reimers; Proc. 17th EACL; pp. 2014-2037; 2023; ACL. |
| 19 | maas2011 | OK | https://aclanthology.org/P11-1015.bib corespunde câmp cu câmp: autorii, editorii, booktitle, jun 2011, Portland, pp. 142--150. Cosmetic: BibTeX-ul oficial are `{A}ssociation for {C}omputational {L}inguistics` în booktitle, pentru majuscule. |
| 20 | northcutt2021 | OK, incomplet (volumul NEVERIFICAT rezolvat) | https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/f2217062e9a397a1dca429e7d70bc6ca-Abstract-round1.html dă citation_volume = 1, publication_date = 2021-12-06 și autorii Northcutt, Athalye, Mueller. BibTeX-ul oficial (`...-Bibtex-round1.bib`) are `editor = {J. Vanschoren and S. Yeung}`, `volume = {1}` și `pages = {}`: **lucrarea nu are pagini** în acest proceedings. arXiv 2103.14749 are journal_ref „NeurIPS 2021 Track on Datasets and Benchmarks”. |
| 21 | barz2020 | OK | https://api.crossref.org/works/10.3390/jimaging6060041 dă: Björn Barz, Joachim Denzler; Journal of Imaging 6(6):41, 2020-06-02; MDPI. „41” e numărul articolului. |
| 22 | birhane2021 | OK | https://api.crossref.org/works/10.1109/wacv48630.2021.00158 dă: Abeba Birhane, Vinay Uday Prabhu; 2021 IEEE WACV; pp. 1536-1546; 2021-01; IEEE. |

**Totaluri pentru cele 22 de intrări:** 22 OK pe câmpurile prezente și 0 WRONG. Trei intrări sunt incomplete, iar câmpurile lipsă au putut fi aflate: battiti1989, smithtopin2019, northcutt2021. Un singur câmp rămâne NEVERIFICAT: instituția pentru krizhevsky2009.

### Afirmațiile din `docs/cautare_lucrari.md` §3 (comparate cu abstractul arXiv, API)

| Lucrare | Verdict | Detalii |
|---|---|---|
| 2110.04753 Reijsbergen et al. | OK | Abstractul spune: „we propose an alternative base fee adjustment rule in which the learning rate varies according to an additive increase, multiplicative decrease (AIMD) update scheme”. |
| 2104.12828 Alam, Wirth, Yu | **WRONG (lipsește o informație importantă)** | Titlul, autorii și descrierea sunt corecte, dar comentariul arXiv al v2 spune: „The paper was published without the co-authors' notice, and it is withdrawn due to their objection and due to authorship conflicts”. **Lucrarea e retrasă.** Trebuie marcată „retrasă” sau scoasă din tabel și nu trebuie citată. |
| 1404.5064 Wirth, Stuedli, Yu, Corless, Shorten | OK | Abstractul spune: „combination of the classical AIMD algorithm in conjunction with a simple probabilistic rule ... respond to a capacity signal”. |
| 1910.09314 Tampubolon, Boche | OK | Abstractul spune: „resource congestion control for competing online learning agents ... noisy online mirror ascent ... pricing mechanism”. |
| 2306.01032 Vlatakis-Gkaragkounis, Metaxas, Flokas, Piliouras | OK | Abstractul spune: „chaos persists in large population congestion games despite using adaptive learning rates even for ... Multiplicative Weight Updates”. |
| 2410.10056 Liu, Ma | OK | Abstractul spune: „Epochal Sawtooth Phenomenon ... Adam ... RMSProp”. |
| 1810.03259 Jay, Rotman, Godfrey, Schapira, Tamar | OK | Abstractul spune: „casting congestion control as RL”. Comentariul arXiv adaugă „accepted to ICML 2019”, informație care lipsește din tabel. |
| 2102.09337 Tessler et al. | OK | Lucrarea are 8 autori, primul fiind Chen Tessler. Comentariul arXiv spune „Presented at IAAI 2022”. |
| 2008.00086 Zhang | OK | Autorul e Songyang Zhang. Abstractul spune: „Each option is mapped as an arm of a bandit machine”. |

### Afirmații din `docs/P1_literatura_evaluare.md` despre lucrările din bib (verificare parțială, doar pe abstract)

- Smith (2017), „LR range test”: **OK.** Abstractul arXiv 1506.01186 spune: „a simple way to estimate 'reasonable bounds' -- linearly increasing the learning rate of the network for a few epochs”.
- Chiu & Jain (1989), „arată de ce AIMD converge, iar AIAD și MIMD nu”: prima jumătate e **OK**. Abstractul (https://www.cse.wustl.edu/~jain/papers/cong_av.htm) spune: „a simple additive increase and multiplicative decrease algorithm satisfies the sufficient conditions for convergence to an efficient and fair state regardless of the starting state”. Partea despre AIAD/MIMD e **NEVERIFICAT**: abstractul nu o spune, iar corpul articolului nu l-am citit.
- Battiti (1989), „regula bold driver”: **NEVERIFICAT.** Pe pagina 1 nu apare termenul „bold driver”, iar restul PDF-ului e scanat și n-am putut extrage textul. Pagina 1 confirmă doar „adaptation of a scalar learning rate”.

### Corecturi BibTeX gata de aplicat (de P1 în `docs/refs.bib`)

```bibtex
% battiti1989: adăugat (sursa: pag. 1 a PDF-ului editorului, „Complex Systems 3 (1989) 331–342”)
  pages     = {331--342},

% smithtopin2019: adăugat (volumul din URL-ul resursei Crossref; numărul articolului din URL-ul SPIE, pagina nu s-a putut încărca)
  series    = {Proceedings of SPIE},
  volume    = {11006},
  pages     = {1100612},   % număr de articol SPIE; de reconfirmat în browser pe pagina SPIE dacă se dorește certitudine deplină

% northcutt2021: adăugat (BibTeX oficial al proceedings-ului NeurIPS Datasets and Benchmarks)
  editor    = {Vanschoren, J. and Yeung, S.},
  volume    = {1},
  url       = {https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/hash/f2217062e9a397a1dca429e7d70bc6ca-Abstract-round1.html},
  % (lucrarea nu are pagini; comentariul NEVERIFICAT despre volum/pagini se poate șterge)

% krizhevsky2009: opțional (pag. 1 a PDF-ului, „April 8, 2009”)
  month     = apr,
  % instituția rămâne NEVERIFICAT; dacă biber/bibtex cere „institution” la @techreport, decizia aparține lui Alin/P1

% vogl1988: cosmetic
  number    = {4--5},

% maas2011: cosmetic, ca în BibTeX-ul oficial ACL
  booktitle = {Proceedings of the 49th Annual Meeting of the {A}ssociation for {C}omputational {L}inguistics: Human Language Technologies},
```

Corecturi propuse pentru `docs/cautare_lucrari.md` (fișierul îl editează lit-scout/P1, nu eu): marcați 2104.12828 ca **retrasă de pe arXiv** (conflict de autori).

---

## Verificare literatura.md, briefing, candidați — 5 Dec 2026

**Ce am verificat:** `docs/literatura.md` (toate câmpurile), cele 6 fișiere din `docs/briefing/`, `docs/cautare_lucrari.md` §5 (jurnalul rundei 2 și tabelul de candidați §5.7) și §6, apoi toate intrările din `docs/refs_candidati.bib`. Am refăcut totul independent, fără să mă bazez pe notițele lit-scout.

**Cum am verificat (sursele le-am descărcat eu, în această sesiune):**
- **Texte complete.** Am folosit exact aceleași versiuni pe care le declară `literatura.md`. Paginile au fost comparate cu numerotarea tipărită pe fiecare pagină.
  - Jacobson: https://ee.lbl.gov/papers/congavoid.pdf (25 pp., strat de text).
  - Chiu & Jain: https://www.cse.wustl.edu/~jain/papers/ftp/cong_av.pdf (14 pp., scan; OCR făcut de mine cu macOS Vision).
  - Smith: https://arxiv.org/pdf/1506.01186v6 (10 pp.; ștampila arXiv „4 Apr 2017”).
  - SGDR: https://arxiv.org/pdf/1608.03983v5 (16 pp.; „3 May 2017”).
  - Battiti: https://content.wolfram.com/sites/13/2018/02/03-4-2.pdf (12 pp.; strat OCR existent + OCR propriu + verificare vizuală a p. 333).
  - Jacobs: https://web.cs.umass.edu/publication/docs/1987/UM-CS-1987-117.pdf (31 pp.; OCR propriu + verificare vizuală a p. 15).
  - Vogl: abstractul de pe https://scholarsmine.mst.edu/math_stat_facwork/1421.
- **Metadate.** Am folosit `api.crossref.org/works/<DOI>` (7 DOI-uri de candidați), API-ul arXiv (8 ID-uri), `abs/2402.09589v1` și OpenAlex (`works/https://doi.org/<DOI>`, abstracte, `referenced_works`, numărul de citări).
- **Numărul de hituri.** L-am refăcut pe arXiv API și pe OpenAlex. Semantic Scholar a răspuns HTTP 429 la toate încercările, iar căutarea OpenAlex a fost parțial limitată („Rate limit exceeded”).
- **Fișiere din repo, pentru trimiterile interne:** `docs/PLAN.md`, `docs/P1_literatura_evaluare.md`, `docs/P4_schedulere_congestie.md`, `docs/refs.bib`.

**Legendă:**
- **OK**: afirmația e susținută de pagina sau secțiunea citată.
- **OK, imprecis**: afirmația e corectă în esență, dar omite o nuanță sau o condiție din sursă. Propun o reformulare.
- **WRONG**: afirmația e greșită sau învechită, ori sursa e redată mai tare decât e scrisă.
- **NEVERIFICAT**: nu am putut confirma afirmația, iar motivul e dat în rând.

### A. `docs/literatura.md`

| Rând(uri) | Afirmație | Verdict | Sursă / detalii |
|---|---|---|---|
| 21–29 | Versiunile citite (7 rânduri): URL, dată, număr de pagini, faptul că nu sunt versiunea publicată (Jacobson LBL, Smith arXiv v6, Jacobs TR 87-117) | OK (7) | LBL p. 1: „November, 1988”, „Note: This is a very slightly revised version of a paper originally presented at SIGCOMM '88 [12]. If you wish to reference this work, please cite [12].” Chiu p. 1: „Computer Networks and ISDN Systems 17 (1989) 1-14”. Smith p. 1: „arXiv:1506.01186v6 [cs.CV] 4 Apr 2017”. SGDR: „Published as a conference paper at ICLR 2017”, „arXiv:1608.03983v5 … 3 May 2017”. Battiti p. 1: „Complex Systems 3 (1989) 331-342”. Jacobs p. 1: „November 2, 1987 / COINS Technical Report 87 - 117”. Scholars' Mine dă „Document Version: Citation”. OpenAlex W2033245860 dă `oa_status: closed`. Faptul că paginile nu sunt ale versiunii publicate e spus clar, atât în tabel, cât și în fiecare secțiune (r. 37, 82, 104, 160). |
| 31 | „paginile lipsă din intrarea `battiti1989` sunt 331–342” | **WRONG (învechit)** | `docs/refs.bib:107` are deja `pages = {331--342}`. Observația trebuie ștearsă sau marcată „aplicat”. |
| 37 | Referința SIGCOMM '88 și nota de la p. 1 | OK | LBL p. 1 (citat mai sus). |
| 38 | „Autorii arată că problema vine din implementările protocolului de transport, nu din protocol (p. 1)” | OK, imprecis | LBL p. 1: „much of the cause lies in transport protocol implementations (not in the protocols themselves)”. Sursa spune „much of”, nu că *toată* cauza ar fi acolo. Cifrele 32 Kbps → 40 bps, oct. '86, sunt OK (p. 1). |
| 40–41 | Conservarea pachetelor; trei moduri de eșec; șapte algoritmi, articolul descrie (i)–(v) | OK | LBL p. 2. |
| 42 | Slow-start: `cwnd = 1`, +1 la fiecare ack, timp `R log2 W` (p. 3–4) | OK | LBL p. 4 (algoritmul și „R log2 W”). |
| 43 | Semnalul: pierderea din deteriorare e rară; semnalul vine „automat” (§3, p. 8–9) | OK | LBL p. 8: „loss due to damage is rare (≪1%)”; p. 9: „delivered automatically by all existing networks”. |
| 44 | MD `W_i = d·W_{i-1}`, `d < 1`, modelul `L_i = N + γL_{i-1}` (p. 9) | OK | LBL p. 9. |
| 45 | AI `W_i = W_{i-1} + u`; citatul „This is a mistake…”; `d = 0.5`, `u = 1`; `cwnd += 1/cwnd` (p. 10) | OK | LBL p. 10. Citatul e verbatim. |
| 46 | Nota 7: „We copied Jain's scheme …” (p. 9) | OK | LBL p. 9, nota de subsol 7. |
| 47 | „independent algorithms with completely different objectives” (p. 11); Anexa B (p. 20) | OK | LBL p. 11 și p. 20. |
| 48 | 4.000 / 11.000 (Fig. 8, p. 13); 89 / 8.281 ≈ 1% (Fig. 9, p. 14); ~20 s de „damped oscillation” (Fig. 10, p. 15); legătură de 230,4 Kbps | OK | LBL pp. 12–15. Montajul de test cu 230,4 Kbps e în Fig. 7, p. 12. |
| 50–51 | Corespondența fereastră ↔ LR e alegerea proiectului; semnalul `EMA·1.15` | OK | `docs/PLAN.md:48`. |
| 52 | Anexa D: justificarea lui 0.5; „almost certainly too large” (p. 22–23) | OK | LBL p. 22–23. Sursa numește argumentul „handwaving” și presupune ρ≈0.5. Recomand ca raportul să păstreze acest „probabil”. |
| 53 | Slow-start este asociat cu warmup-ul în `P1_literatura_evaluare.md` | OK | `docs/P1_literatura_evaluare.md:55`. |
| 54 | Ce se citează; corespondența paginilor e marcată NEVERIFICAT | OK | Marcajul e corect: n-am avut acces la PDF-ul din proceedings. |
| 58 | Chiu & Jain 17(1):1–14, DOI | OK | Crossref 10.1016/0169-7552(89)90019-6 (vol. 17, nr. 1, pp. 1–14, 1989-06). |
| 59 | Problema: n utilizatori, un bit de feedback (abstract p. 1; §1.1 p. 3) | OK | p. 1 (abstract), p. 3 („binary feedback (1 = overloaded, 0 = underloaded)”). |
| 61 | Knee / cliff, sarcina oscilează în jurul knee-ului (Fig. 1, p. 2) | OK | p. 2. |
| 62 | Timp discret, `y(t)` sincron, un bottleneck (§1.1 p. 3; §1.3 p. 3–4) | OK | p. 3: „the feedback and control loop for all users is synchronous … we concentrate on one bottleneck resource”; p. 3–4 (§1.3). |
| 63 | Controale liniare și cele 4 cazuri (§1.3, p. 4) | OK | p. 4. |
| 64 | 4 criterii, indicele `F(x)`, responsiveness / smoothness (§1.4, p. 4–5, Fig. 3) | OK | Pp. 4–5. Indicele e pe p. 5. |
| 65 | Reprezentarea vectorială cu 2 utilizatori (Fig. 4, §2.1, p. 6) | OK | p. 6. |
| 67 | AIMD converge (Fig. 5, p. 7); AIAD pe o dreaptă la 45°, eficiență fără echitate (Fig. 6, p. 7) | OK | p. 7: „the system can converge to efficiency, but not to fairness”. Legenda Fig. 6 spune „does not converge”. |
| 68 | Câștigul crește cu `c = a/b`; la `c = 0` echitatea rămâne aceeași (ec. 6–7, p. 8); MIMD ⇒ `c = 0` e **marcat ca deducție** | OK | p. 8: „Note that c = 0 ⇒ F(x(t+1)) = F(x(t)), i.e., the fairness stays the same.” Deducția e etichetată corect. Există și o frază directă care o susține, la p. 6: „multiplying both allocations by a factor b does not change the fairness … all points on the line joining a point to origin have the same fairness”. Se poate cita în plus. |
| 69 | Propoziția 1 (p. 9) | OK | p. 9, parafraza e fidelă. |
| 70 | Propoziția 3 (p. 12) | OK | p. 12. |
| 71 | `t_e` scade în a și b, `s_e = |an + (b−1)X_goal|` crește (§3.1, p. 12) | OK | p. 12. Secțiunea §3.1 începe la p. 10, iar formulele sunt la p. 12. |
| 72 | Controalele neliniare sunt prea sensibile (§4–5, p. 13) | OK | p. 13. |
| 74–77 | Legătura cu proiectul: ablații, n utilizatori, întârziere / asincronism (§5.1, p. 13–14) | OK | p. 13–14. Ablațiile AIMD / MIMD / AIAD apar în `docs/P4_schedulere_congestie.md:14`. |
| 82–83 | Smith: referința și problema (abstract, §1, p. 1) | OK | Crossref 10.1109/wacv.2017.58 (pp. 464–472) și arXiv v6, p. 1. |
| 85 | Fereastra triunghiulară; „all produced equivalent results” (§3.1, p. 2; Fig. 2) | OK | p. 2, verbatim. |
| 86 | `triangular2`, `exp_range` cu `gamma^iteration` (p. 3) | OK | p. 3. |
| 87 | `stepsize` = 2–10 × epocă; oprire la sfârșit de ciclu (§3.2, p. 3) | OK | p. 3. |
| 88 | LR range test; „ragged”; 1/3 sau 1/4 (§3.3, p. 3–4) | OK | p. 3–4. |
| 89 | Platouri de tip saddle point; optimul e probabil între limite (p. 2–3) | OK | p. 2–3. |
| 91 | 81,4% în 25.000 vs 70.000 de iterații (Tabelul 1, p. 4; Fig. 1, p. 1) | OK | p. 4, Tabelul 1; p. 1. |
| 92 | `decay` 78,5%; „both increasing and decreasing the learning rate are essential” (p. 5) | OK | p. 5, verbatim. |
| 93 | Tabelul 4, medie pe 5 rulări (p. 6) | OK | p. 6. |
| 94 | Cu metode adaptive, beneficiul e uneori redus (Tabelul 3, p. 5) | OK | p. 5: „the benefits from CLR are sometimes reduced”. |
| 96 | LR range test pentru `lr_max` | OK | `docs/PLAN.md:65`. |
| 98 | „practically eliminates the need to tune the learning rate” (§1, p. 1) | OK | p. 1, verbatim. |
| 99 | Smith spune că CLR e „most similar to the SGDR method” (§2, p. 2) | OK, imprecis | p. 2: „CLR is **likely** most similar to the SGDR method [18]”. Fragmentul citat e verbatim, dar lipsește „likely”. |
| 104–105 | SGDR: referința; performanța „anytime” (abstract, p. 1) | OK | v5, p. 1. |
| 107–110 | Restart „warm”; ec. 5; `T_cur` actualizat la fiecare batch; `T_mult`; „for the sake of simplicity”; recomandarea de la `η_min` (§3, p. 4) | OK | p. 4, toate. |
| 111 | O'Donoghue & Candès: „whenever the objective function increases”; CLR e „closely-related … but does not focus on restarts” (p. 3) | OK | p. 3. |
| 113 | „2× to 4× fewer epochs” (p. 2; §4.2, p. 6) | OK | p. 2. La p. 6 apare „about 2-4 times faster”. |
| 114 | 3,14% / 16,21% (Tabelul 2, p. 7) | OK | p. 7. Rezultatul vine dintr-un ansamblu: N = 16 rulări × M = 3 snapshot-uri. |
| 115 | Mediane pe 5 rulări (2 pentru WRN-28-20); „is not based on statistical tests (too few runs)” (p. 6) | OK | p. 6, verbatim. |
| 116, 120 | Citatul „SGDR reduces the problem of improper selection …” (§4.5, p. 9) și „aceeași idee în concluzie (p. 11)”, folosit ca afirmație a autorilor | **WRONG (lipsește o rezervă esențială)** | La p. 9 fraza începe cu „**An interpretation of this might be that** while the initial learning rate seems to be very important, SGDR reduces…”. În concluzie (p. 11) apare „SGDR **might also** reduce the problem of learning rate selection”. Afirmația e o interpretare prudentă a autorilor, nu o constatare. |
| 118 | Cosine e referința în `analyze.py` | OK | `docs/P1_literatura_evaluare.md:131`. |
| 119 | SGD cu momentum 0,9 și wd 5e-4 (§4.1, p. 4) coincide cu `PLAN.md` | OK | p. 4 și `docs/PLAN.md:61`. Precizare: acestea sunt setările lui Zagoruyko & Komodakis, reproduse de autori cu SGD cu momentum, nu Nesterov. |
| 121–122 | Restart după ceas, nu după semnal; lipsa testelor statistice (p. 6) | OK | p. 4 și p. 6. |
| 127, 129 | Vogl: doar abstractul; 59(4–5):257–263, „Sep 1988” | OK | Scholars' Mine („vol. 59, no. 4 thru 5, pp. 257 - 263, Springer, Sep 1988”) și Crossref 10.1007/bf00332914. |
| 130–132 | Problema, cele 3 modificări, „varied dynamically so that the algorithm utilizes a near-optimum η”, „can greatly accelerate convergence”, fără cifre | OK | Abstractul, verbatim. |
| 133 | Semnalul „failure of a step to reduce the total error”; factorii nu sunt în abstract și vin din Battiti p. 333, refs [7,16] | OK | Abstract și Battiti p. 333 / p. 341. Precizare utilă: în abstract, acest semnal declanșează punerea la zero a momentum-ului α, nu schimbarea lui η. |
| 134 | „bold driver ≈ MIMD” se sprijină pe Battiti, nu pe Vogl | OK | Afirmația e corectă și bine marcată. Nimic din afara abstractului nu e atribuit lui Vogl. |
| 138 | Battiti 3(4):331–342 (antet p. 331) „; paginile lipsesc din `refs.bib`” | **WRONG (învechit)** | `docs/refs.bib:107` are deja paginile. Restul rândului e OK. |
| 139 | Meta-optimizarea lăsată utilizatorului (p. 331–332) | OK | p. 332. |
| 141–142 | Regula bold driver; ρ ≈ 1.1, σ ≈ 0.5; pasul e anulat (§2, p. 333) | OK | p. 333, verificat vizual. |
| 143 | Creșterea exponențială; „it *will* typically cause an ‘accident’”; „are productive” (p. 333) | OK | p. 333. Italicul de pe „will” e confirmat vizual. |
| 144 | Atribuirea către [7,16]; actualizarea după tot setul de pattern-uri (p. 333, p. 341) | OK | p. 333: „This strategy has been suggested in [7,16]”. p. 341: [7] Lapedes & Farber, Physica 22D (1986); [16] Vogl et al. |
| 145 | Metoda 2, CG (§3, p. 334–336) | OK | pp. 334–336. |
| 147, 155 | „can be fixed once and for all”; performanța „nu depinde critic de ρ, σ” (p. 334) | OK, imprecis | p. 334 adaugă o condiție: „…does not depend critically on their choice, **provided that the heuristic guidelines given above are respected**”. Și „close and usually better than” e verbatim. |
| 148 | Tabelul 4, p. 339: 95/265/1200 vs 123/225/564 | OK | p. 339. |
| 149 | CG ~ un ordin de mărime (p. 336; p. 340) | OK | p. 336: „approximately one order of magnitude”. p. 340: „typically an order of magnitude smaller”. |
| 151–154 | Legătura: forma MIMD, anularea pasului, batch complet, contrastul cu Jacobson p. 10 | OK | p. 333 și LBL p. 10. Legătura cu proiectul e interpretarea P1, formulată factual. |
| 160–162 | Jacobs: e citit TR 87-117, nu revista; Neural Networks 1(4):295–307 | OK | Pagina de titlu a TR-ului și Crossref 10.1016/0893-6080(88)90003-2. Diferențele față de revistă sunt marcate corect NEVERIFICAT. |
| 163 | „locality constraint” (§1, p. 2; §3, p. 3–4) | OK | p. 2 și p. 3–4. |
| 165 | `λ_max` limitează LR-ul (§4, p. 5–6) | OK | p. 6. |
| 166 | Cele 4 euristici (§6, p. 8–9); valea la 45° (p. 9) | OK | p. 8–9. |
| 167–168 | Momentum (§7, p. 9–10), limitele lui (§8, p. 12); delta-delta respinsă (§9–10, p. 12–14) | OK | pp. 9–14. |
| 169 | Ec. 4: `κ` / `−φ·ε(t)` / 0, cu `δ̄`; „increments learning rates linearly, but decrements them exponentially” (p. 15) | OK | p. 15, verificat vizual. Citatul e verbatim. |
| 170 | Tabelul 7 (p. 28): 58.144,1 / 7.212,3 / 2.154,2 / 871,5; Tabelul 8 (p. 29); §13.5 | OK | p. 28–29. Precizare: în Tabelul 7, steepest descent a ajuns la soluție doar în 20 din 25 de rulări. |
| 172–176 | Legătura: +κ / ×(1−φ) per pondere; justificarea (p. 15); §13.5 (p. 26, 28) | OK | p. 15, p. 26, p. 28. |

### B. `docs/briefing/*.md`

| Fișier:rând | Verdict | Detalii |
|---|---|---|
| chiujain1989.md:3, 7, 11 | OK | Aceleași surse ca la A (p. 2–5). |
| chiujain1989.md:9 | **WRONG** | Scrie că „MIMD, AIAD, AIMD, MIAD … **Acestea sunt exact ablațiile noastre**.” Proiectul implementează AIMD, MIMD și AIAD (plus Reno și CUBIC), nu MIAD (`docs/P4_schedulere_congestie.md:14`). |
| chiujain1989.md:14–16 | OK | Fig. 5 și 6 (p. 7), Prop. 1 (p. 9), Prop. 3 (p. 12). |
| chiujain1989.md:17 | OK | Deducția e etichetată. Se poate adăuga sprijinul textual de la p. 6 (vezi A, r. 68). |
| chiujain1989.md:19, 23, 25, 27 | OK | p. 12, p. 3–5, §5.1 p. 13–14. |
| jacobs1988.md:3 | OK | Precizarea că e TR-ul, nu revista, e clară. |
| jacobs1988.md:7, 9–13, 15–19, 22–23 | OK | p. 5–6, p. 8–9, p. 15, p. 28–29. |
| jacobs1988.md:27–34 | OK | Tabelul 7, p. 28. |
| jacobs1988.md:38 | **WRONG** | „…în același interval în care Jacobson **și Chiu & Jain o fixează în TCP**”. Chiu & Jain nu lucrează pe TCP. La p. 1 (abstract) scrie: „the congestion avoidance scheme recommended for Digital Networking Architecture and OSI Transport Class 4 Networks”. În plus, „apare **independent**” e o deducție neetichetată. Referințele TR-ului (p. 30–31) nu conțin lucrări de rețele, ceea ce e compatibil cu ideea, dar n-o dovedește. |
| jacobson1988.md:3 | OK | Precizează că paginile sunt ale PDF-ului LBL. |
| jacobson1988.md:7 | OK, imprecis | Aceeași problemă ca la A, r. 38. Sursa spune „much of the cause lies in transport protocol implementations”. |
| jacobson1988.md:9–10, 13–16, 18–19 | OK | LBL p. 8–11, p. 20; `PLAN.md:48`. |
| jacobson1988.md:24–25, 29, 30 | OK | LBL p. 13–14, p. 22–23, p. 1. |
| loshchilov2017.md:3, 8–11, 13 | OK | v5, p. 2, 4, 6, 7. |
| loshchilov2017.md:15 | **WRONG (lipsește o rezervă esențială)** | Scrie „autorii scriu că SGDR ‚reduces the problem…’”, iar „Asta e ipoteza noastră”. Sursa formulează doar o interpretare posibilă („An interpretation of this might be…”, p. 9; „might also reduce”, p. 11). |
| loshchilov2017.md:18–19, 23, 24 | OK | p. 3, p. 4, p. 6. |
| smith2017.md:3, 7, 9–11, 14–15, 21, 22 | OK | arXiv v6, p. 1–5. |
| smith2017.md:17 | OK, imprecis | Lipsește „likely” (vezi A, r. 99). |
| vogl1988_battiti1989.md:5–6, 10–14 | OK | Abstractul Vogl; Battiti p. 333. |
| vogl1988_battiti1989.md:16 | OK | Battiti spune „suggested in [7,16]”. Titlul punctului („Cine a inventat-o”) e puțin mai tare decât sursa, dar conținutul e corect. |
| vogl1988_battiti1989.md:18 | OK | Battiti p. 333 și Jacobson p. 10. |
| vogl1988_battiti1989.md:20 | OK, imprecis | Lipsește condiția „provided that the heuristic guidelines given above are respected” (p. 334). Tabelul e OK (p. 339). |
| vogl1988_battiti1989.md:31–32 | OK | p. 333; `PLAN.md:40`. |
| vogl1988_battiti1989.md:36 | **NEVERIFICAT** (parțial) | Scrie „1989: Battiti **dă regulii numele** ‚bold driver’”. Battiti folosește numele (titlul §2, p. 333), dar nu spune că l-a inventat el. Abstractul Vogl nu conține numele, iar textul complet Vogl și Lapedes & Farber 1986 n-au fost accesate. Datele 1988 / 1989 sunt OK. |

### C. `docs/cautare_lucrari.md` §5–§6

**§5.7, metadatele candidaților (13 rânduri):**

| Candidat | Verdict | Sursă |
|---|---|---|
| DCP, Buratto, Levorato, Badia 2026, IEEE TNSM 23:6707–6720 | OK | Crossref 10.1109/TNSM.2026.3719234. Abstractul (OpenAlex W7172247799) spune: „DCP treats spikes in classification error as congestion and implements an additive increase multiplicative decrease mechanism to dynamically control the frequency of model retraining”. Eticheta CC → ML e corectă. |
| Leonardos, Reijsbergen, Monnot, Piliouras 2026, DLT:RP 5(4):1–29 | OK | Crossref 10.1145/3773291. Abstractul spune: „a learning rate that adapts according to an additive increase, multiplicative decrease (AIMD) update scheme”. |
| Li, Lv 2019, ICME pp. 1828–1833 | OK | Crossref 10.1109/ICME.2019.00314. Abstractul (OpenAlex) vorbește despre SAN-uri pentru image QA, „adaptive bold driver (ABD)” și MABD. |
| Schoenauer-Sebag, Schoenauer, Sebag 2017, arXiv 1709.01427 | OK | Am verificat pe arXiv API, care nu dă journal_ref. Descrierea e corectă. Sugerez să se adauge detaliul cel mai apropiat de proiect: „upon its triggering the learning rate is instantly halved”. |
| Suen, Navlakha 2017, Neural Computation 29(5):1204–1228 | OK | Crossref. Pe arXiv, journal_ref e identic. Citarea lui Chiu & Jain e confirmată: W2158700277 apare în `referenced_works` din OpenAlex. |
| Zhu, Tang 2021, SmartWorld pp. 203–209 | OK | Crossref. Abstractul (OpenAlex) spune: „Learning rate is adjusted according to the accuracy of current epoch and previous epochs”. Citarea lui Vogl e confirmată: W2033245860 apare în `referenced_works`. |
| Zabreyko, Narang, Rajasekaran, Ghobadi 2024, arXiv 2402.09589 (v1 „MLTCP”) | OK | Pe arXiv API, titlul v2 e „MLCC…”. Pagina `abs/2402.09589v1` are titlul „MLTCP: Congestion Control for DNN Training”, iar abstractul v1 spune „adding 30-60 lines of code to Reno, CUBIC, or DCQCN”. |
| NIPAFed, Deng, Chen, Li, Zhao 2024 (OpenAlex 2023), IEEE IoT J 11(4):6570–6581 | OK | Crossref dă data 2024-02-15. OpenAlex dă anul 2023, iar abstractul spune „congestion control algorithm inspired by TCP … to adaptively predict the workload of devices”. |
| CONCUR, Chen et al. 2026, arXiv 2601.22705 (OpenAlex: ICML) | OK | Pe arXiv API abstractul spune „Drawing inspiration from congestion control”. Venue-ul ICML e marcat corect ca venind din OpenAlex (W7127138156). |
| Alam, Shukla, Rao 2023, IEEE Access 11:58254–58268 | OK | Crossref și abstractul („differentially-private additive-increase and multiplicative-decrease algorithm to allocate … resources”). |
| Akiba, Suzuki, Fukuda 2017, arXiv 1711.04325 | OK | Pe arXiv, comentariul e „NIPS'17 Workshop…”, iar abstractul conține „slow-start learning rate schedule”. |
| Dong et al. 2021, arXiv 2106.08767 | OK | arXiv API (v1 din 2021-06-16). |
| Henheik, Eimer, Lindauer 2025, arXiv 2507.01724 | OK | arXiv API. Descrierea e fidelă abstractului. |

**Restul §5 și §6:**

| Element | Verdict | Detalii |
|---|---|---|
| §5.3 r. 126: „CONCUR (arXiv 2601.22705, **ICML 2026**, …)” | **NEVERIFICAT** | „ICML” apare doar în OpenAlex. Pe arXiv nu există comentariu sau journal_ref, iar o pagină ICML n-am verificat. În §5.7 venue-ul e etichetat corect „(OpenAlex: ICML)”, deci la r. 126 trebuie aceeași etichetă. |
| §5.4: ID-urile OpenAlex și numărul de citări | OK | W2158700277: 2.113. W2033245860: 1.230. W2544860310: 4.144. W4231918747: 3.648. W4248409180: 2.207. W2160208155: 2.078 față de 2.077 în jurnal, o derivă normală. |
| Hituri arXiv, refăcute (7) | OK (7) | #1 = 1 (2110.04753). #5 = 1 (2602.07233). #6 = 1 (1910.09314). #17 = 30. A19 = 1 (2110.04753). A20 = 45. A25 = 2 (1711.04325, 2012.13628). Toate sunt identice cu jurnalul. |
| Hituri OpenAlex, refăcute (4) | OK (4) | O7 = 10 (primul rezultat e Li & Lv 2019; al doilea, „Bold driver and static restart…” 2022). O14 = 1 (NIPAFed). C3 = 4 (inclusiv Suen & Navlakha 2017). C13 = 0. |
| O1 (OpenAlex) și S3 (Semantic Scholar) | NEVERIFICAT | La O1, OpenAlex a răspuns „Rate limit exceeded” de 3 ori. La S3, Semantic Scholar a răspuns HTTP 429 de 3 ori. Restul cifrelor S2 nu au fost refăcute din același motiv. |
| Concluzia „nu există CC → LR” (r. 79, 210, 213) | OK | Este formulată ca rezultat al căutării („nu am găsit … pe [motoarele enumerate]”), iar r. 213 spune explicit „se scrie ‚nu am găsit’ …, nu ‚nu există’”. |
| §4 r. 79: „Google Scholar și Semantic Scholar **nu** au fost căutate” | OK, imprecis (învechit) | Fraza e corectă pentru runda 1, dar §5.1 arată că S2 a fost căutat parțial în runda 2 (6 din 7 interogări). Trebuie adăugat „(runda 1)” sau o trimitere la §5.8. |
| §6, interogările Google Scholar și titlurile pentru urmărirea citărilor | OK | Titlurile corespund cu Crossref sau cu paginile de titlu. Nimic nu e prezentat ca rezultat, totul e de rulat manual. |

### D. `docs/refs_candidati.bib`

| Intrare | Verdict | Detalii |
|---|---|---|
| Propunerea `battiti1989` pages (r. 9–12) | OK (deja aplicată) | `refs.bib:107`. Comentariul poate fi șters. |
| `jacobs1987tr` | OK | Pagina de titlu: „Department of Computer & Information Science, University of Massachusetts, Amherst, Ma. 01003 / November 2, 1987 / COINS Technical Report 87 - 117”. |
| `li2019abd`, `suen2017`, `zhu2021dalu`, `leonardos2026eip1559`, `alam2023dpaimd`, `buratto2026dcp` | OK (6) | Autorii, titlul, venue-ul, volumul, numărul, paginile, anul și DOI-ul corespund cu Crossref. Diacriticele din `leonardos2026eip1559` (Daniël, Barnabé) apar și în Crossref. Mențiunea S2 / dblp din comentariul de la `buratto2026dcp` n-am refăcut-o (API-uri blocate), dar Crossref e suficient. |
| `schoenauer2017salera`, `zabreyko2024mlcc` | OK (2) | Autorii, titlul și anul corespund cu arXiv API. |

### Totaluri

| Verdict | Număr |
|---|---|
| OK | 166 |
| OK, imprecis | 7 |
| WRONG | 6 |
| NEVERIFICAT | 4 |

### Corecturi propuse (de aplicat de lit-scout/P1; eu n-am modificat fișierele)

1. `docs/literatura.md:31` — observația despre paginile lipsă din `battiti1989` e învechită. Se înlocuiește cu „(aplicat în `refs.bib:107`)” sau se șterge.
2. `docs/literatura.md:138`
   - Text actual: „(antet p. 331; paginile lipsesc din `refs.bib`)”
   - Text corect: „(antet p. 331; paginile sunt în `refs.bib`)”
3. `docs/literatura.md:116`
   - Text actual: „„SGDR reduces the problem … to 0” (§4.5, p. 9)”
   - Text corect: „autorii propun, ca interpretare posibilă: „An interpretation of this might be that while the initial learning rate seems to be very important, SGDR reduces the problem of improper selection of the latter by scanning / annealing from the initial learning rate to 0” (§4.5, p. 9); în concluzie: „SGDR might also reduce the problem of learning rate selection” (p. 11)”
   - Tot aici, la r. 120, „privește direct” trebuie înlocuit cu „e o interpretare a autorilor legată de”.
4. `docs/briefing/loshchilov2017.md:15`
   - Text actual: „autorii scriu că SGDR „reduces…” … Asta e ipoteza noastră”
   - Text corect: „autorii sugerează, ca interpretare posibilă („An interpretation of this might be…”, p. 9; „might also reduce”, p. 11), că SGDR reduce problema alegerii LR-ului inițial. E o ipoteză apropiată de a noastră, nu un rezultat demonstrat.”
5. `docs/briefing/chiujain1989.md:9`
   - Text actual: „**Acestea sunt exact ablațiile noastre.**”
   - Text corect: „Trei dintre ele (AIMD, MIMD, AIAD) sunt ablațiile noastre; MIAD nu e implementat (`P4_schedulere_congestie.md:14`).”
6. `docs/briefing/jacobs1988.md:38`
   - Text actual: „…forma AIMD apare independent …, în același interval în care Jacobson și Chiu & Jain o fixează în TCP.”
   - Text corect: „…aceeași formă (creștere aditivă, scădere multiplicativă) apare în optimizarea rețelelor neuronale în 1987–88, în același interval în care Jacobson o introduce în TCP, iar Chiu & Jain o analizează pentru DECnet / OSI TP4 (Chiu & Jain p. 1). (Raportul lui Jacobs nu citează lucrări de rețele, p. 30–31; „independent” e deducția noastră.)”
7. „OK, imprecis”, cu reformulări opționale:
   - `literatura.md:38` și `briefing/jacobson1988.md:7`: „o mare parte din cauză („much of the cause”) stă în implementări, nu în protocoale (p. 1)”.
   - `literatura.md:99` și `briefing/smith2017.md:17`: „„CLR is likely most similar to the SGDR method” (p. 2)”.
   - `literatura.md:147, 155` și `briefing/vogl1988_battiti1989.md:20`: se adaugă „provided that the heuristic guidelines given above are respected” (p. 334).
   - `cautare_lucrari.md:79`: se adaugă „(runda 1; vezi §5.8)”.
8. `docs/briefing/vogl1988_battiti1989.md:36` — „Battiti dă regulii numele” se înlocuiește cu „Battiti numește regula „bold driver” (§2, p. 333)”. Cine a inventat numele rămâne NEVERIFICAT.
9. `docs/cautare_lucrari.md:126` — „ICML 2026” se înlocuiește cu „ICML 2026 după OpenAlex; neconfirmat pe arXiv / ICML”.

**În afara fișierelor verificate, pentru Alin:**
- `docs/P1_literatura_evaluare.md:92` pune „Vogl et al. – bold driver” în 1988, dar numele „bold driver” nu apare în abstractul lui Vogl.
- `docs/P1_literatura_evaluare.md:48` și `docs/P4_schedulere_congestie.md:62` spun că doar AIMD converge („AIAD și MIMD nu”). Precizarea din `briefing/chiujain1989.md:27` trebuie aplicată și acolo: convergența e la eficiență *și echitate*, în modelul cu n utilizatori. Pentru AIAD, sursa e Fig. 6, p. 7. Pentru MIMD, p. 6 și ec. 7, p. 8.

---

## Re-verificare runda 2 — 5 Dec 2026

**Ce am verificat:**
- Corecturile aplicate de lit-scout după secțiunea de mai sus (de la r. 107).
- Modificarea coordonatorului din `docs/literatura.md:123`.
- Schimbarea „vezi 5.6” → „vezi 5.7” din `cautare_lucrari.md:93`.

Am comparat fiecare citat nou, caracter cu caracter, cu textul surselor descărcate în runda 1: LBL PDF, arXiv v6 / v5, Battiti PDF, scanul Chiu & Jain, raportul tehnic Jacobs.

| # | Fișier:rând | Corectura | Verdict | Detalii |
|---|---|---|---|---|
| 1 | literatura.md:31 | Battiti pages, marcat „aplicat” | OK | `refs.bib:107`. |
| 2 | literatura.md:138 | „paginile sunt în `refs.bib`” | OK | `refs.bib:107`. |
| 3 | literatura.md:116, 120, 123 | Rezerva SGDR | OK | Citatul de la p. 9 („An interpretation of this might be that while the initial learning rate seems to be very important, SGDR reduces the problem of improper selection of the latter by scanning / annealing from the initial learning rate to 0”) e verbatim. Fragmentul de la p. 11 („SGDR might also reduce the problem of learning rate selection”) e verbatim. Rândul 123 („citată ca interpretare, nu ca rezultat”) nu spune mai mult decât sursa. |
| 4 | briefing/loshchilov2017.md:15 | Rezerva SGDR | OK | Citatele de la p. 9 și p. 11 sunt verbatim. Paranteza „[initial learning rate]” care înlocuiește „the latter” e o intervenție editorială marcată corect. Fraza „nu un rezultat demonstrat” e corectă. |
| 5 | briefing/chiujain1989.md:9 | „Trei dintre ele … MIAD nu e implementat” | OK | `P4_schedulere_congestie.md:14`. |
| 6 | briefing/jacobs1988.md:38 | Chiu & Jain → DECnet / OSI TP4; „independent” etichetat ca deducție | OK | Citatul „Digital Networking Architecture and OSI Transport Class 4 Networks” e verbatim (abstractul, p. 1). Bibliografia raportului (pp. 30–31) nu conține lucrări de rețele de calculatoare sau de congestion control. Sugestie cosmetică: „lucrare de rețele” → „lucrare de rețele de calculatoare”, ca să nu se confunde cu rețelele neuronale, pe care bibliografia le citează. |
| 7 | literatura.md:38; briefing/jacobson1988.md:7 | „much of the cause …” | OK | LBL p. 1, verbatim. |
| 8 | literatura.md:99; briefing/smith2017.md:17 | „CLR is likely most similar to the SGDR method” | OK | arXiv v6, p. 2, verbatim. |
| 9 | literatura.md:147, 155; briefing/vogl1988_battiti1989.md:20 | „provided that the heuristic guidelines given above are respected” | OK | Battiti p. 334, verbatim. |
| 10 | cautare_lucrari.md:79 | „(runda 1; vezi §5.8)” | OK | — |
| 11 | briefing/vogl1988_battiti1989.md:36 | „Battiti folosește numele … (§2, p. 333)”; originea numelui NEVERIFICATĂ | OK | Battiti p. 333 (titlul §2). Formularea nu mai spune mai mult decât sursa. |
| 12 | cautare_lucrari.md:126 | „ICML 2026 (OpenAlex)” | OK | Formularea e acum la fel cu cea din §5.7. |
| 13 | cautare_lucrari.md:93 | Hituri S3 „225 (nereprodus (429) la verificare)”; „vezi 5.7” | OK | DCP apare în tabelul §5.7 (r. 192). Eticheta „nereprodus” e corectă: Semantic Scholar a răspuns HTTP 429 de 3 ori. |
| 14 | cautare_lucrari.md:103 | O1 „5 (nereprodus (429) la verificare)” | **De actualizat (nu e o eroare a lui lit-scout)** | Am refăcut acum interogarea O1 pe OpenAlex și am obținut **5 hituri**: 2110.04753, Leonardos et al. 2026, două seturi de date MD, „Postnet-CF” (federated). Rezultatul **e reprodus**. Text propus: „5 (reprodus la verificare, 5 dec)”. |
| 15 | cautare_lucrari.md:94 (S4) | Rândul S4 nu a fost atins | **WRONG (constatare nouă, minoră)** | Același tip de trimitere greșită ca la S3. Text actual: „Li & Lv 2019 (ICME), vezi 5.6”. Text corect: „Li & Lv 2019 (ICME), vezi 5.7”. Lucrarea apare în tabelul §5.7 (r. 194), iar §5.6 nu o menționează. |
| 16 | refs_candidati.bib:9 | Propunerea Battiti marcată „APLICAT” | OK | — |

Sugestiile opționale din runda 1 nu au fost aplicate. Ele nu blochează nimic:
- halving-ul la SALeRA în §5.7, r. 195;
- citarea frazei de la p. 6 din Chiu & Jain la `literatura.md:68` și la `briefing/chiujain1989.md:17`.

**Totaluri runda 2:**
- 14 corecturi verificate, toate OK.
- 1 etichetă de actualizat (O1, care acum e reprodus).
- 1 eroare minoră nouă: trimiterea de la S4.
- Nicio formulare nouă nu spune mai mult decât sursa. Toate citatele noi sunt verbatim.

**Concluzie:** `docs/literatura.md` și `docs/briefing/*.md` pot fi folosite de report-writer. `docs/cautare_lucrari.md` poate fi folosit după corectarea trimiterii de la r. 94 („vezi 5.7”). Eticheta de la O1 (r. 103) e opțională. Restricțiile care rămân pentru raport:
- paginile Jacobson, Smith și Jacobs sunt ale versiunilor nepublicate (LBL, arXiv v6, TR 87-117);
- Vogl se citează doar din abstract;
- Google Scholar și interogarea S7 de pe Semantic Scholar nu au fost căutate, deci în raport se scrie „nu am găsit”, nu „nu există”.

---

## Verificare draft raport (item 11) — 5 Dec 2026

**Ce am verificat:**
- `report/sectiuni/02_related_work.tex`: toate cele 176 de rânduri, fiecare `\cite` și fiecare propoziție despre lucrări anterioare.
- `report/sectiuni/05_4_evaluare.tex`: doar afirmațiile din literatură (r. 86, 88, 91).
- `docs/evaluare.md`: singura afirmație din literatură (r. 156, LR range test, Smith 2017).

**Cum am verificat:**
- **Cheile `\cite`.** Am extras toate cele 24 de chei distincte din cele trei fișiere. Toate există în `docs/refs.bib`. Cele 9 intrări mutate din `refs_candidati.bib` sunt **identice caracter cu caracter** (le-am comparat automat).
- **Afirmațiile.** Le-am comparat cu textele surselor descărcate și citite în această sesiune: LBL PDF, scanul Chiu & Jain, arXiv v6 / v5, Battiti PDF, Jacobs TR, abstractul Vogl.
- **Surse noi pentru acest draft:**
  - Crossref pentru subtitlul BBR (10.1145/3012426.3022184, câmpul `subtitle`);
  - API-ul arXiv pentru abstractele Goyal (1706.02677), Baydin (1703.04782) și Cohen (2103.00065);
  - https://www.cse.wustl.edu/~jain/papers/cong_av.htm.
- Trimiterile `docs/verificare_surse.md:NNN` din comentariile `% sursa` indică rândurile corecte.

**Legendă:** aceeași ca mai sus (OK / OK, imprecis / WRONG / NEVERIFICAT).

### `report/sectiuni/02_related_work.tex`

| Rând | Verdict | Detalii |
|---|---|---|
| 22 | OK | LBL p. 1. Cifrele 32 Kbps → 40 bps apar și în abstractul versiunii publicate (Crossref 10.1145/52325.52356). |
| 24, 26, 28, 30 | OK | LBL p. 2, p. 8–9, p. 9–10. Parafraza „oscilații mari și, în medie, un debit slab” redă fidel „oscillate wildly and, on the average, deliver poor throughput” (p. 10). |
| 32 | **WRONG (minor: lipsește o rezervă)** | Paranteza „(apariția unei conexiuni noi înjumătățește lățimea de bandă disponibilă)” prezintă drept fapt ceva ce sursa dă ca probabil. Anexa D (LBL p. 22–23) numește argumentul „handwaving”. Argumentul are două părți: (1) la pornire, jumătate din fereastră „worked”, garantat de slow-start; (2) în regim stabil, „it's **probably** because a new connection started up … We usually run our nets with ρ ≈ 0.5 so it's **probable** that there are now exactly two conversations”. „Argument aproximativ” poate fi citit greșit ca „aproximativ corect”; „informal” e mai exact. |
| 34, 36 | OK | LBL p. 4, p. 11 („independent algorithms with completely different objectives”); nota 7, p. 9. |
| 39 | OK, imprecis | Fragmentul „Digital Networking Architecture … OSI Transport Class 4” e verbatim (abstract, p. 1). „(DECnet)” nu apare în textul articolului: apare doar în biografia lui Jain, p. 1. Se poate scoate sau păstra ca precizare a noastră. „Nu pentru TCP” e OK: p. 3 spune „the analysis presented here is general”. |
| 41, 43 | OK | p. 3–5. |
| 45 | OK, imprecis | „Doar AIMD converge” e corect în sensul Propoziției 1 (p. 9), dar Propoziția 1 e formulată **„without truncation”**. Cu trunchiere, Propoziția 2 (p. 10) admite și alte combinații. Comentariul `% sursa` nu citează Propoziția 1. Partea despre factorul comun care nu schimbă echitatea e OK (p. 6). |
| 47 | OK | Propoziția 1, p. 9. |
| 49 | OK, imprecis | Sursa (§3.1, p. 12) spune că `t_e` e descrescătoare, iar `s_e` crescătoare **în a și b**, deci „any attempt to increase responsiveness … results in decreased smoothness”. „Pași mai mari de scădere” nu e echivalent cu „b mai mare”: la scădere, un pas mai mare înseamnă un b_D mai **mic**. |
| 52–53 | OK | p. 3; §5.1, p. 13–14. |
| 56 | OK, imprecis | Subtitlul BBR e confirmat: Crossref `subtitle` = „Measuring bottleneck bandwidth and round-trip propagation time”. Vegas planificat: `PLAN.md:116`. Reno și CUBIC implementate: `src/schedulers/congestion.py:173, :202`. Problema e plasarea citării: „Reno și CUBIC \cite{ha2008}” se poate citi ca și cum ha2008 ar fi sursa pentru Reno, iar pentru Reno nu avem referință (\todo). |
| 63 | **WRONG** | Scrie „…reguli care modifică learning rate-ul … **în funcție de evoluția erorii** \cite{vogl1988,jacobs1988,battiti1989}”. Lucrul ăsta e adevărat doar pentru Battiti (p. 333). Delta-bar-delta e declanșată de semnul derivatelor (Jacobs TR p. 15). Abstractul Vogl spune doar că η e „varied dynamically … as determined by the local optimization topography”; eșecul unui pas declanșează acolo anularea momentum-ului, nu schimbarea lui η. |
| 64 | OK | Abstractul Vogl. Nimic din afara abstractului. |
| 66, 68 | OK | Battiti p. 333, refs. [7,16] p. 341. „Regula numită «bold driver»” nu spune cine a dat numele, deci e în regulă. |
| 71 | OK, imprecis | Sursa (p. 333) spune „because it will **typically** cause an ‘accident’ …, **assuming that the proper learning rate for a given terrain increases less rapidly**”. Draftul omite „typically” și ipoteza. |
| 73 | **WRONG (minor: rezervă atașată greșit și una omisă)** | Pe p. 334, condiția „provided that the heuristic guidelines given above are respected” se referă la „performance does not depend critically on their choice”, nu la fixarea lui ρ și σ. Draftul omite propoziția „nu depinde critic”. „Raportează” e mai tare decât sursa: „I have many indications that its performance … is close and usually better than …”. Parafraza „apropiată … și de obicei mai bună” e fidelă pentru „close and usually better than”. |
| 75 | OK | p. 333; `PLAN.md:40`. |
| 78 | OK, imprecis | Euristicile sunt OK (TR §6, p. 8–9), dar au fost verificate doar în raportul tehnic. Rândul citează doar `jacobs1988` și trebuie să citeze și `jacobs1987tr`, ca r. 81. |
| 81 | OK | Algebra e corectă: ec. 4 (TR p. 15) dă Δε(t) = −φ·ε(t), iar textul spune „decremented by a proportion, φ, of its current value”, deci ε ← (1−φ)·ε. Restul e corect: κ, media exponențială δ̄(t−1), parafraza „linearly … exponentially”. |
| 83 | OK | Interpretarea noastră, formulată corect. |
| 84 | OK | `\todo` despre versiunea TR e prezent. Vezi mai jos recomandarea pentru varianta finală. |
| 86 | OK, imprecis | Sursa (arXiv v6, p. 2) spune: „…all produced equivalent results. This led to adopting a triangular window …, **because it is the simplest function** that incorporates this idea.” Motivul explicit e simplitatea. **Corectez și verdictul meu anterior:** aceeași imprecizie apare în `literatura.md:85` și în `briefing/smith2017.md:7`, pe care le marcasem OK. |
| 88 | OK | §3.3, p. 3–4; `PLAN.md:65`. |
| 90 | OK, imprecis | Citatul „practically eliminates the need to tune the learning rate” e verbatim (p. 1). Pentru `decay`, sursa (p. 5) spune „providing evidence that both increasing and decreasing the learning rate are essential **for the benefits of the CLR method**”. „Conchide” e puțin mai tare decât „providing evidence”, iar draftul omite domeniul („pentru beneficiile CLR”). |
| 92 | OK | Interpretarea noastră. |
| 94, 96 | OK | v5 p. 4; p. 2 („Our empirical results suggest … 2× to 4× fewer epochs … comparable or even better results”) și p. 6. |
| 98 | OK | Rezerva „might” e păstrată (p. 9, p. 11). |
| 100 | OK | p. 3. |
| 103 | OK | **Goyal**: abstractul arXiv 1706.02677 spune „develop a new warmup scheme that overcomes optimization challenges early in training”, deci „warmup” e susținut acum de abstract, nu doar de titlu. Comentariul `% sursa` trebuie actualizat. Super-convergence și hypergradient: titlurile, plus abstractul Baydin („dynamically updating the learning rate … using the gradient with respect to the learning rate”). |
| 111 | **WRONG** | Scrie „…au publicat reguli cu aceeași formă, **ambele declanșate de un semnal de eșec**”. Nu e adevărat pentru toate cele patru. Delta-bar-delta e declanșată de schimbarea semnului derivatei, nu de un eșec (TR p. 15). La Chiu & Jain, semnalul e bitul de supraîncărcare, iar ținta e knee, înaintea pierderilor (p. 2–3). Pentru Jacobson (timeout / pierdere, p. 9) și Battiti (creșterea erorii, p. 333), formularea e OK. |
| 112 | OK | Deducția e etichetată. Bibliografia TR (pp. 30–31) nu conține lucrări de rețele de calculatoare. |
| 114 | OK | Jacobson p. 10; Battiti p. 333. |
| 116 | OK, imprecis (interpretare necitată) | Fondul e susținut de sursă. La MIMD, a = 0 atât la creștere cât și la scădere, deci c = 0 și echitatea nu se schimbă (ec. 7–9, p. 8; p. 6). MIMD poate satisface condiția de eficiență (ec. 12, p. 9). Propoziția trebuie totuși etichetată ca interpretare a noastră și sprijinită cu \cite{chiujain1989} (ec. 7–9, p. 8; Propoziția 1, p. 9). |
| 117 | **NEVERIFICAT** (așa cum e scrisă) | Propoziția despre Cohen et al. are deja `\todo`. Am verificat acum abstractul arXiv 2103.00065: „full-batch gradient descent … the maximum eigenvalue of the training loss Hessian hovers just above the numerical value 2/(step size)”. Legătura cu „un learning rate maxim stabil” pentru SGD pe mini-batch e speculația noastră, fiindcă articolul e despre GD **full-batch**. |
| 130–139 (tabel) | OK | Anii corespund cu `refs.bib` (jacobs1987tr: nov. 1987). |
| 150 | OK | §5.1 (6 din 7 interogări S2), §5.2 (O13, O15 eșuate, deci 2), §5.4 (C15 include Jacobs). Recomandare: textul final trebuie să spună explicit că Google Scholar nu a fost căutat (acum apare doar în `\todo`, r. 155). |
| 152–153 | OK | Formulat ca rezultat al căutării („nu am găsit”; „nu arată că … nu există”). |
| 157, 160, 162 | OK | Jurnalul de căutare; abstractele DCP, 2110.04753, Leonardos et al. |
| 164 | OK, imprecis | Descrierea SALeRA e OK, inclusiv „instantly halved”. „Fără referire la TCP” se bazează doar pe abstract, iar textul complet nu a fost citit. |
| 166, 168 | OK | Abstractele Li & Lv, DALU, MLCC (Reno, CUBIC, DCQCN apar în abstractul v1, același record arXiv) și Suen & Navlakha. |
| 171, 175 | OK | Rezerva e păstrată („în limita căutării”). Smith afirmă, Loshchilov & Hutter interpretează. |

### Celelalte fișiere

| Fișier:rând | Verdict | Detalii |
|---|---|---|
| 05_4_evaluare.tex:86 | OK | SGDR p. 6: „is not based on statistical tests (too few runs)”. Parafraza e fidelă. |
| 05_4_evaluare.tex:88 | OK | Doar `\todo` Demšar, fără conținut. |
| 05_4_evaluare.tex:91 | OK | Smith §3.3. |
| evaluare.md:156 | OK | Smith §3.3. |
| Cheile `\cite` (24) | OK | Toate există în `refs.bib`. Lucrarea citată e cea corectă în fiecare caz. |
| Intrările mutate din `refs_candidati.bib` (9) | OK | Identice. |

**Elementele `\todo{SOURCE NEEDED}`:** nicio propoziție nu afirmă conținutul lor fără sursă. Excepțiile:
- r. 117 (Cohen): afirmă conținut, cu `\todo` lângă, vezi tabelul;
- r. 103 (warmup Goyal): susținut acum de abstract.

Despre Vegas, CUBIC, Reno, 1cycle și Demšar nu se afirmă niciun mecanism. BBR e descris doar prin subtitlu, iar formularea o spune explicit.

### Totaluri

| Verdict | Număr de rânduri |
|---|---|
| OK | 42 |
| OK, imprecis | 10 |
| WRONG | 4 |
| NEVERIFICAT | 1 |

### Corecturi propuse (pentru report-writer; eu n-am modificat fișierele)

1. **02_related_work.tex:32**
   - Text actual: „Justificarea pentru $d = 0.5$ este specifică rețelelor (apariția unei conexiuni noi înjumătățește lățimea de bandă disponibilă) și este prezentată de autori ca un argument aproximativ \cite{jacobson1988};”
   - Text corect: „Justificarea pentru $d = 0.5$ este specifică rețelelor și informală (autorii o numesc „handwaving”): la pornire, slow-start garantează că jumătate din fereastra curentă a funcționat, iar în regim stabil o pierdere apare probabil pentru că a pornit o conexiune nouă, care, la o utilizare tipică de circa 50\%, înjumătățește probabil lățimea de bandă disponibilă \cite{jacobson1988};”
2. **02_related_work.tex:63**
   - Text actual: „…reguli care modifică learning rate-ul $\eta$ în timpul antrenării în funcție de evoluția erorii \cite{vogl1988,jacobs1988,battiti1989}.”
   - Text corect: „…reguli care modifică learning rate-ul $\eta$ în timpul antrenării \cite{vogl1988,jacobs1988,battiti1989}.”
   - Alternativ: „…în funcție de evoluția erorii \cite{battiti1989} sau de semnul derivatelor \cite{jacobs1987tr,jacobs1988}, ori dinamic, după topografia locală \cite{vogl1988}.”
3. **02_related_work.tex:73**
   - Text actual: „Battiti raportează o performanță apropiată de cea a unui $\eta$ fix optimizat și de obicei mai bună, cu $\rho$ și $\sigma$ fixați o dată pentru totdeauna, cu condiția respectării ghidurilor euristice date \cite{battiti1989}.”
   - Text corect: „Battiti scrie că are multe indicii („many indications”) că performanța este apropiată de cea a unui $\eta$ fix optimizat și de obicei mai bună, că $\rho$ și $\sigma$ pot fi fixați o dată pentru totdeauna și că performanța nu depinde critic de alegerea lor, cu condiția respectării ghidurilor euristice date \cite{battiti1989}.”
4. **02_related_work.tex:111**
   - Text actual: „…au publicat reguli cu aceeași formă, ambele declanșate de un semnal de eșec: …”
   - Text corect: „…au publicat reguli cu aceeași formă, fiecare declanșată de un semnal binar: pierderea unui pachet la Jacobson, bitul de supraîncărcare la Chiu și Jain, schimbarea semnului derivatei la Jacobs, creșterea erorii la bold driver: …”
5. **02_related_work.tex:117** (NEVERIFICAT) — două opțiuni:
   - se scoate propoziția (cum spune `\todo`);
   - sau se înlocuiește cu: „Cohen et al.\ arată empiric că, la gradient descent full-batch, valoarea proprie maximă a Hessianului loss-ului rămâne chiar peste $2/\eta$ („edge of stability”) \cite{cohen2021}; nu am verificat dacă rezultatul se transferă la SGD pe mini-batch.” Sursa: abstractul arXiv 2103.00065.
6. **„OK, imprecis”**, reformulări recomandate:
   - **r. 39**: „(DECnet)” se scoate sau se marchează ca precizare a noastră.
   - **r. 45**: după „În acest model” se adaugă „pentru controale liniare fără trunchiere (Propoziția~1)”.
   - **r. 49**:
     - text actual: „pași mai mari de creștere și de scădere duc mai repede la echilibru, dar cu oscilații mai mari”;
     - text corect: „orice creștere a vitezei de convergență la eficiență („responsiveness”) mărește amplitudinea oscilațiilor („smoothness”) și invers”.
   - **r. 56**:
     - text actual: „Reno și CUBIC \cite{ha2008}”;
     - text corect: „Reno și CUBIC (acesta din urmă descris în \cite{ha2008})”.
   - **r. 71**: se adaugă „de regulă” și „presupunând că valoarea potrivită a lui $\eta$ crește mai încet”.
   - **r. 78**:
     - text actual: `\cite{jacobs1988}`;
     - text corect: `\cite{jacobs1987tr,jacobs1988}`.
   - **r. 86**:
     - text actual: „aleasă de autor pentru că alte forme de fereastră au dat rezultate echivalente”;
     - text corect: „aleasă de autor pentru că este cea mai simplă, alte forme (Welch, Hann) dând rezultate echivalente”.
   - **r. 90**:
     - text actual: „conchide că sunt esențiale atât creșterea, cât și scăderea”;
     - text corect: „consideră rezultatul o dovadă că atât creșterea, cât și scăderea sunt esențiale pentru beneficiile CLR”.
   - **r. 116**: se adaugă „În interpretarea noastră,” la început, plus \cite{chiujain1989} după „echitatea între utilizatori”, cu `% sursa` ec. 7–9, p. 8, și Propoziția 1, p. 9.
   - **r. 164**:
     - text actual: „fără referire la TCP”;
     - text corect: „fără referire la TCP în abstract”.
7. **Versiunile citite (punctul 4).** Paginile apar doar în comentarii, iar comentariile din antet le spun corect. Pentru textul final recomand o notă de subsol în §2 care să spună că:
   - Jacobson a fost citit în versiunea revizuită LBL (nov. 1988, „very slightly revised”);
   - Smith, în arXiv v6;
   - Jacobs, în raportul tehnic COINS 87-117, care înlocuiește `\todo` de la r. 84.

   Dacă se dau pagini în text, ele sunt ale acestor versiuni.
8. **Comentariul de la r. 104:** „titlurile din docs/refs.bib … conținutul NU a fost citit” devine „titluri + abstractele arXiv 1706.02677 și 1703.04782 (verificate 5 dec)”.

**Draftul poate fi folosit după corecturile 1–5.** Corecturile de la punctul 6 sunt recomandate, dar nu blochează.

---

## Re-verificare draft raport — 6 Dec 2026

**Ce am verificat:** doar părțile modificate din `report/sectiuni/02_related_work.tex`. Le-am comparat:
- cu textele propuse de mine (de la r. 368 în acest fișier), cuvânt cu cuvânt;
- cu sursele descărcate pe 5 dec.: LBL PDF, scanul Chiu & Jain, Battiti PDF, arXiv v6, Jacobs TR, abstractul arXiv 2103.00065, Crossref.

| Rând | Modificare | Verdict | Detalii |
|---|---|---|---|
| 22 (notă de subsol) | Versiunile citite | OK | Textul „very slightly revised” e verbatim (LBL p. 1), iar data nov. 1988 e corectă (LBL p. 1). Smith arXiv v6 și Jacobs TR COINS 87-117 sunt corecte. „A precedat articolul din *Neural Networks*” se sprijină pe date: TR-ul e din 2 nov. 1987 (pagina de titlu), articolul din *Neural Networks* 1(4) e din 1988 (Crossref). Formularea nu spune nimic despre diferențele de conținut, deci nu exagerează. Opțional: SGDR a fost citit în arXiv v5 (cu antetul ICLR) și poate fi adăugat în notă, dar textul nu dă pagini SGDR. |
| 32–33 | Jacobson, d = 0.5 | OK | E verbatim cu textul propus de mine. Am verificat și cu sursa (Anexa D, LBL p. 22–23): „handwaving”; „half the current window size ‚worked’ … (slow-start guarantees this)”; „it's probably because a new connection started up”; „We usually run our nets with ρ ≈ 0.5 so it's probable…”. |
| 39 | Eliminarea „(DECnet)” | OK | Textul rămas e verbatim din abstract (p. 1). |
| 45 | „pentru controale liniare fără trunchiere (Propoziția~1)” | OK | Propoziția 1, p. 9: „without truncation”. |
| 49 | Responsiveness / smoothness | OK | Sursa (§3.1, p. 12): „any attempt to increase responsiveness (decrease t_e) also results in decreased smoothness (increased s_e), and vice versa”. Nuanță opțională, din formularea mea: în sursă, „smoothness” e criteriul care *scade* când amplitudinea crește. Paranteza („smoothness”) pusă după „amplitudinea oscilațiilor” poate fi citită ca sinonim. Variantă: „…mărește amplitudinea oscilațiilor, adică reduce „smoothness”, și invers”. |
| 56 | „CUBIC (acesta din urmă descris în \cite{ha2008})” | OK | E verbatim. |
| 63 | Eliminarea „în funcție de evoluția erorii” | OK | E verbatim cu varianta propusă. |
| 71 | „de regulă … presupunând că valoarea potrivită a lui η crește mai încet” | OK (acceptabil) | Sursa (p. 333): „it will typically cause an ‘accident’ …, assuming that the proper learning rate for a given terrain increases less rapidly”. Fără „for a given terrain” se pierde doar precizarea că e vorba de valoarea locală. Sensul e păstrat, iar fraza nu spune mai mult decât sursa. Opțional: „valoarea potrivită a lui η pentru zona curentă a suprafeței”. |
| 73 | Battiti | OK | E verbatim cu textul propus. Condiția e acum atașată de „nu depinde critic” (p. 334), iar „many indications” apare verbatim. |
| 78 | `\cite{jacobs1987tr,jacobs1988}` | OK | — |
| 85 | Welch, Hann; „cea mai simplă” | OK | E verbatim. Sursa (arXiv v6, p. 2): „because it is the simplest function that incorporates this idea”. |
| 89 | CLR „consideră rezultatul o dovadă … pentru beneficiile CLR” | OK | E verbatim. Sursa (p. 5): „providing evidence that … are essential for the benefits of the CLR method”. |
| 102–104 | Comentariul `% sursa` și `\todo` (Goyal, Baydin, smithtopin2019) | OK | Comentariul redă corect ce a fost verificat. `\todo` nu afirmă niciun conținut. |
| 110 | Semnalul binar pentru fiecare regulă | OK pe fond; **stil de corectat** | Conținutul e verbatim cu varianta propusă și corect. Jacobs: semnul derivatei, TR p. 15. Chiu & Jain: bitul de feedback, p. 3. Jacobson: pierderea, p. 9. Battiti: creșterea erorii, p. 333. Inserția a produs însă două „:” în aceeași frază („…semnal binar: … la bold driver: creștere aditivă…”). Corectura e mai jos. (Precizare: ec. 4 la Jacobs are și cazul „0 otherwise”, când produsul e exact zero. „Binar” e o simplificare acceptabilă.) |
| 115–116 | „În interpretarea noastră, …” + `\cite{chiujain1989}` și comentariul de pe rândul următor | OK | Eticheta e corectă. Comentariul („ec. 7-9 p. 8 (MIMD: c = 0, eșuează doar la echitate) și Propoziția 1 p. 9”) corespunde cu p. 8–9. |
| 117 | Cohen et al., din abstract | **De corectat (un cuvânt)** | Formularea e verbatim cu textul propus de mine, dar am omis o rezervă din abstract: „full-batch gradient descent on neural network training objectives **typically** operates in a regime we call the Edge of Stability”. Fără „de regulă”, afirmația pare universală. |
| 153 | Propoziția despre Google Scholar | OK | Formularea „nu a fost căutat încă”, „blochează accesul automat”, „manual” corespunde cu `cautare_lucrari.md` §1 („Nu am căutat pe Google Scholar. De făcut manual din browser.”) și §6. |
| 166 | „fără referire la TCP în abstract” | OK | — |

### Corecturi

1. **r. 117 (obligatoriu, un cuvânt)**
   - Text actual: „Cohen et al.\ arată empiric că, la gradient descent full-batch, valoarea proprie maximă a Hessianului loss-ului rămâne chiar peste $2/\eta$ („edge of stability”) \cite{cohen2021};”
   - Text corect: „Cohen et al.\ arată empiric că, la gradient descent full-batch, valoarea proprie maximă a Hessianului loss-ului rămâne de regulă chiar peste $2/\eta$ („edge of stability”) \cite{cohen2021};”
2. **r. 110 (stil, recomandat)**
   - Text actual: „…fiecare declanșată de un semnal binar: pierderea unui pachet la Jacobson, bitul de supraîncărcare la Chiu și Jain, schimbarea semnului derivatei la Jacobs, creșterea erorii la bold driver: creștere aditivă și scădere multiplicativă la Jacobs \cite{…}, …”
   - Text corect: „…reguli cu aceeași formă: creștere aditivă și scădere multiplicativă la Jacobs \cite{jacobs1987tr,jacobs1988}, la Jacobson \cite{jacobson1988} și în analiza lui Chiu și Jain \cite{chiujain1989}, respectiv creștere și scădere multiplicative la bold driver \cite{battiti1989}. Fiecare regulă este declanșată de un semnal binar: pierderea unui pachet la Jacobson, bitul de supraîncărcare la Chiu și Jain, schimbarea semnului derivatei la Jacobs și creșterea erorii la bold driver.”
3. **Opționale:** r. 49 (paranteza „smoothness”), r. 71 („pentru zona curentă a suprafeței”), nota de la r. 22 (SGDR v5).

**Concluzie:** după corectura 1, `02_related_work.tex` poate fi folosit. Rămân deschise doar cele 3 `\todo`, pe care le preia lit-scout: Vegas / CUBIC / BBR + referința Reno; 1cycle; Google Scholar. Corectura 2 e de stil și nu schimbă conținutul.

---

## Verificare notițe noi (Vegas, CUBIC, BBR, 1cycle, Demšar, RFC 5681) — 6 Dec 2026

**Ce am verificat:**
- `docs/literatura.md`: r. 85 și secțiunea „Notițe adăugate 6 dec 2026” (r. 180–327);
- `docs/briefing/smith2017.md:7`;
- `docs/briefing/cc_variante_1cycle_demsar.md` (nou);
- `docs/refs_candidati.bib`: `@techreport{rfc5681}` și comentariile lui;
- `docs/cautare_lucrari.md` §7.

**Cum am verificat:** am descărcat eu aceleași copii, cu un client generic („verif-script/1.0”), fără user-agent de browser și fără ocolișuri. Toate au răspuns HTTP 200:

| Sursă | URL | Detalii |
|---|---|---|
| Vegas | https://cs.princeton.edu/courses/archive/fall06/cos561/papers/vegas.pdf | 22 pp., numerotate 1–22, fără antet JSAC. Strat de text + OCR propriu (macOS Vision) pentru α/β. |
| CUBIC | https://www.cs.princeton.edu/courses/archive/fall16/cos561/papers/Cubic08.pdf | 11 pp. |
| BBR | https://www2.cs.arizona.edu/classes/cs525/papers/BBR.pdf | 9 pp. Antet: „58 COMMUNICATIONS OF THE ACM \| FEBRUARY 2017 \| VOL. 60 \| NO. 2”; „DOI:10.1145/3009824” pe p. 58. |
| Smith & Topin | https://arxiv.org/pdf/1708.07120v3 | 18 pp. „arXiv:1708.07120v3 [cs.LG] 17 May 2018”; „Preprint. Work in progress.” |
| Demšar | https://jmlr.org/papers/volume7/demsar06a/demsar06a.pdf | Antet: „Journal of Machine Learning Research 7 (2006) 1–30”. |
| RFC 5681 | https://www.rfc-editor.org/rfc/rfc5681.txt | Plus https://api.crossref.org/works/10.17487/RFC5681. |

Paginile RFC sunt cele din subsolurile „[Page N]”.

### A. Corectura Welch / Hann

| Fișier:rând | Verdict | Detalii |
|---|---|---|
| literatura.md:85 | OK | „because it is the simplest function that incorporates this idea” și „all produced equivalent results” sunt verbatim (arXiv v6, p. 2). |
| briefing/smith2017.md:7 | OK | La fel. |

### B. `literatura.md` r. 180–327

| Rând(uri) | Verdict | Detalii |
|---|---|---|
| 182–188 (tabelul cu versiunile citite) | OK (5) | Numărul de pagini, datele și anteturile corespund cu copiile descărcate. Corespondența cu paginile publicate e marcată corect NEVERIFICATĂ (Vegas, CUBIC). Pentru BBR, tabelul spune explicit că s-a citit CACM, nu ACM Queue. |
| 193 | OK | Vegas p. 6: „TCP Reno's congestion detection … before losses occur” și „Reno needs to create losses to find the available bandwidth of the connection”, verbatim. |
| 195 | OK | p. 4 („three techniques”); p. 1 („all the changes are confined to the sending side”). |
| 196–202 | OK | p. 7, verbatim: „not only on dropped segments”; BaseRTT = „the minimum of all measured round trip times”; `Expected = WindowSize / BaseRTT`; Actual „once per round-trip time”; `Diff < α` crește liniar, `Diff > β` scade liniar, altfel neschimbată. |
| 205 | OK | p. 8: „we set α to one and β to three” (literele grecești confirmate prin OCR), în buffere. p. 9: „provides a damping effect”. |
| 206 | OK | §3.1, p. 5: „Vegas only decreases the congestion window if … after the last decrease”. |
| 207 | OK | §3.3, p. 12: „exponential growth only every other RTT”; „falls below the expected rate by the equivalent of one router buffer”. |
| 208 | OK | p. 1: „between 37 and 71% better throughput than Reno” și „between one-fifth and one-half as much data”. p. 19: „37 to 71% better throughput” (altă formulare). Tabelul 1, p. 14: 53.00 / 72.50 / 75.30 KB/s. Legătura UA–NIH e descrisă la p. 13–14. |
| 210–215 | OK | `PLAN.md:73` („+ Vegas”). |
| 220 | OK | CUBIC p. 1: 10 Gbps, 100 ms, ~100.000 de pachete; „about 50,000 RTTs which amounts to 5000 seconds (1.4 hours)”. |
| 222–226 | OK | p. 4, ec. 1–2: `W(t) = C(t−K)^3 + Wmax`; `K = ∛(Wmax·β/C)`; „t is the elapsed time from the last window reduction”; Wmax e fereastra „where the loss event occurred”. Profilul concav / convex apare la p. 4, iar „maximum probing” la p. 5. |
| 227 | OK | p. 5: „When a packet loss occurs, CUBIC reduces its window size by a factor of β. We set β to 0.2.”, verbatim. Algoritmul 1 (p. 4): `β ← 0.2`, `C ← 0.4`, `cwnd ← cwnd∗(1−β)`. Valoarea C = 0.4 apare și în text, la p. 6. |
| 228–229 | OK | p. 5: `Wtcp(t) = Wmax(1−β) + 3β/(2−β)·t/RTT` (ec. 4); §3.7, fast convergence. |
| 230–231 | OK | p. 2: „its window growth depends only on the real time between two consecutive congestion events”, verbatim; „as the default TCP algorithm in 2006 after version 2.6.18”. Secțiunea 6 (evaluarea) e la pp. 7–10. |
| 233–236 | OK | p. 4–5; „A side effect of setting β to a smaller value than 0.5 is slower convergence” (p. 5), verbatim. |
| 241–243 | OK | BBR p. 58: „Today TCP's loss-based congestion control—even with the current best of breed, CUBIC—is the primary cause of these problems”, verbatim. Urmează explicațiile pentru bufferbloat și pentru debitul mic. |
| 245–246 | OK | p. 58 (RTprop, BtlBw); p. 59 („Constraint lines intersect at inflight = BtlBw × RTprop, a.k.a. the pipe's BDP”). |
| 248–250 | OK | p. 61: „typically tens of seconds to minutes”; „typically six to 10 RTTs”; „pacing_rate is BBR's primary control parameter. A secondary parameter, cwnd_gain, bounds inflight to a small multiple of the BDP”. |
| 251–252 | OK | p. 62: pseudocodul (`packet.size / (pacing_gain * BtlBwFilter.currentMax)`; `inflight >= cwnd_gain * bdp`); „spends an RTprop interval at a pacing_gain > 1”; Fig. 4 („1.25 0.75 1.00 …”). |
| 253–254 | OK | p. 63: „gain of 2/ln2”; Drain „uses the inverse of Startup's gain”. p. 63–64: ProbeRTT „for many seconds”, „four packets for at least one round trip”. |
| 255–258 | OK | p. 64: „a direct consequence of BBR not using loss as a congestion indicator”; „consistently 2 to 25 times greater than CUBIC's”; „U.S.-Europe path … 2Gbps, while CUBIC remained at 15Mbps” (după mărirea bufferului de recepție). |
| 264–270 | OK | Smith & Topin v3, p. 3. Fraza 1cycle e verbatim. „The learning rate at this peak … factor of 3 or 4” e verbatim. „Figure 2a shows … where the test accuracy has a distinct peak” arată că vârful e cel al acurateței pe test. |
| 271 | OK | Cuvântul „annihilation” nu apare nicăieri în v3 (căutare fără diferență între majuscule și minuscule pe tot textul). |
| 273 | **WRONG (pagini)** | Citatul „cyclical momentum in the range of 0.9 to 0.85” e la **p. 7**, nu la p. 6. Tabelul 2 e tot la **p. 7**, nu la p. 6–7: la p. 6 e Tabelul 1. |
| 274 | OK pe fond; **WRONG (pagină)** la referință | E confirmat că direcția momentum-ului nu e formulată explicit în v3: nu există nicio frază care să lege scăderea sau creșterea momentum-ului de LR, iar Tabelul 8 (p. 18) testează valori fixe. Mențiunea Smith (2018) e la p. 13, corect. Intrarea bibliografică arXiv:1803.09820 e însă la **p. 10**, nu la p. 11. |
| 275, 277–279 | OK | p. 1 („large learning rates regularize the training, hence requiring a reduction of all other forms of regularization”); p. 1 („91.2% after approximately 80,000 iterations … (92.4%) after only 10,000 iterations”); Tabelul 1 (p. 6) și §6 (p. 9); p. 18 („a weight decay value of 10−3 prevents super-convergence”). |
| 282–285 | OK | Comparația cu Smith 2017 („slows, becomes ragged, or starts to fall”, p. 3–4) e corectă. |
| 290–293 | OK | Demšar p. 1: abstractul, cu recomandarea verbatim. |
| 294–297 | OK | p. 6–7: „unless the sample size is large enough (∼30 data sets), the paired t-test requires that the differences between the two random variables compared are distributed normally”. Restul citatului e redat corect prin elipsă. Testele de normalitate „have little power on small samples”; outlierii sunt al treilea motiv. |
| 298–305 | OK | p. 7–8: „assumes commensurability of differences, but only qualitatively”; „should not be rounded”; „can be even more powerful than the t-test”. Testul semnului (p. 9): „as long as the observations, i.e. the data sets, are independent”; „much weaker than the Wilcoxon”. |
| 306–312 | OK | p. 10: „…does not seem to be a suitable omnibus test”. p. 11: Friedman și Iman–Davenport. p. 11–12: Nemenyi, CD. p. 13: „Holm's procedure is more powerful than the Bonferroni-Dunn's”. CD diagrams: p. 1 și p. 27. |
| 313 | OK | p. 27, verbatim, cu elipsă. |
| 315 | OK | p. 5: „the ‚sample size' … will refer to the number of data sets used … can therefore be as small as five and is usually well below 30”. |
| 317 | **WRONG (citat neverbatim)** | Textul „a lot of care is needed … to avoid problems with biased estimations of variance” nu e verbatim. Sursa (p. 5): „Since these samples are usually related, a lot of care is needed in designing the statistical procedures and tests that avoid problems with biased estimations of variance.” |
| 318 | OK | p. 1: „paired t-tests over cross validation folds are giving place to the McNemar test and 5×2 cross validation”. |
| 319 | OK, imprecis | Citatul e verbatim, dar e tăiat înainte de restricție. Sursa (p. 5) continuă: „…not related to the comparison on multiple data sets **in the sense that we would first have to solve the former problem in order to tackle the latter**”. Concluzia „Demšar nu tratează acest caz” e corectă ca delimitare a domeniului. Sprijinul mai bun e p. 26–27: „comparisons using a single data set are pestered by the biased variance estimations due to dependencies between the samples”. |
| 320–321 | OK | Folosirea pe perechi (seed, lr0) e **etichetată explicit ca extinderea noastră**, nu ca recomandare a lui Demšar. |

### C. `docs/briefing/cc_variante_1cycle_demsar.md`

| Rând(uri) | Verdict | Detalii |
|---|---|---|
| 3–8 | OK | Versiunile citite sunt numite corect. |
| 14–22 (Vegas) | OK | Ca la B. Formularea de la r. 21 („în plus față de pierdere”) e corectă. |
| 26–29 (CUBIC) | OK | Ca la B. |
| 33–44 (BBR) | OK | Ca la B. Formularea de la r. 43 („the primary cause” al bufferbloat-ului și al debitului mic) e o parafrază acceptabilă a p. 58. |
| 48–50, 54 (1cycle) | OK | Ca la B. |
| 53 | **WRONG (pagină)** | Textul actual „0.9–0.85, p. 6” trebuie să devină „0.9–0.85, p. 7”. |
| 58–74 (Demšar) | OK | Extinderea pe (seed, lr0) e etichetată ca alegere a noastră (r. 74). |
| 80–85 (RFC 5681) | OK | Antet: Allman, Paxson, Blanton; „September 2009”; „Category: Standards Track”; „Obsoletes: 2581”. p. 2: „These algorithms were devised in [Jac88] and [Jac90]”. p. 7: ec. 3 (`cwnd += SMSS*SMSS/cwnd`) și ec. 4 (`ssthresh = max (FlightSize / 2, 2*SMSS)`). Pasul 3 (`ssthresh plus 3*SMSS`) e la p. 9, iar pasul 6 („deflating”) la p. 10. |
| 87 | OK, imprecis | Scrie că „Reno” apare „decât în titlul unei referințe (Fall & Floyd 1996, p. 16)”. „Reno” apare și în **„NewReno”**, în titlul referinței [RFC3782] (p. 17). În corpul textului nu apare deloc. Descrierea lui Reno ca implementare BSD (Vegas p. 1, „the Reno distribution of BSD Unix”) e OK. [Jac90] e marcat corect NEVERIFICAT: am încercat și eu linkul FTP și am primit „000”, fără răspuns. |

### D. `refs_candidati.bib`: `rfc5681`

| Câmp | Verdict | Sursă |
|---|---|---|
| author, title, number, year, month | OK | Antetul RFC. Crossref: autorii M. Allman, V. Paxson, E. Blanton; titlul „TCP Congestion Control”; data 2009-09. |
| type = Request for Comments, institution = RFC Editor | OK | Crossref: publisher „RFC Editor”, type „report”, deci `@techreport` e potrivit. |
| doi | OK | Crossref dă `10.17487/rfc5681`. DOI-urile nu țin cont de majuscule. |
| url | OK | https://www.rfc-editor.org/info/rfc5681 a răspuns HTTP 200. |
| Comentariile (r. 130–137, 150–152) | OK, imprecis | La r. 136, mențiunea „doar în titlul referinței [FF96]” are aceeași imprecizie ca briefingul de la r. 87: trebuie adăugat „NewReno” din [RFC3782], p. 17. [Jac90] (p. 16) e marcat corect NEVERIFICAT. |

**`rfc5681` poate fi mutat în `refs.bib`.** Toate câmpurile sunt corecte. Imprecizia e doar în comentariu.

### E. `cautare_lucrari.md` §7

| Element | Verdict | Detalii |
|---|---|---|
| F1–F3, F6–F10 | OK (8) | Am reprodus totul pe 6 dec, inclusiv versiunea v3 de pe arXiv API, din 2018-05-17. |
| F4 (ACM Queue) | OK | HTTP 403 cu clientul generic. N-am încercat ocolișuri. |
| F5 (Google Research) | OK | HTTP 200. |
| F11 (FTP Jac90) | OK | curl a întors cod 000. NEVERIFICAT pentru conținut, marcat corect. |
| W12–W13 (căutări web) | NEVERIFICAT (nereprodus) | Le-am lăsat nereproduse: sunt jurnale de căutare, iar copiile menționate (TAMU, UCSD, TR94-04) nu sunt folosite ca surse. |
| §7.3 | OK | Lista a ceea ce nu s-a putut verifica e completă și corectă. |

### Totaluri

| Verdict | Număr de rânduri |
|---|---|
| OK | 101 |
| OK, imprecis | 3 |
| WRONG | 4 |
| NEVERIFICAT | 1 |

Toate WRONG sunt pagini sau citate. Niciunul nu schimbă conținutul.

### Corecturi propuse (pentru lit-scout; eu n-am modificat fișierele)

1. **literatura.md:273**
   - Text actual: „„cyclical momentum in the range of 0.9 to 0.85” (p. 6); coloana „CM” din Tabelul 2, cu valori ca 0.95–0.85 (p. 6–7)”
   - Text corect: „„cyclical momentum in the range of 0.9 to 0.85” (p. 7); coloana „CM” din Tabelul 2, cu valori ca 0.95–0.85 (p. 7)”
2. **literatura.md:274**: „(p. 13; referința la p. 11)” → „(p. 13; referința la p. 10)”.
3. **literatura.md:317**
   - Text actual: „„since these samples are usually related, a lot of care is needed … to avoid problems with biased estimations of variance” (p. 5)”
   - Text corect: „„Since these samples are usually related, a lot of care is needed in designing the statistical procedures and tests that avoid problems with biased estimations of variance” (p. 5)”
4. **briefing/cc_variante_1cycle_demsar.md:53**: „0.9–0.85, p. 6” → „0.9–0.85, p. 7”.
5. **„OK, imprecis”** (recomandat):
   - **literatura.md:319**: se completează citatul cu „…in the sense that we would first have to solve the former problem in order to tackle the latter” și se adaugă trimiterea la p. 26–27 („comparisons using a single data set are pestered by the biased variance estimations due to dependencies between the samples”).
   - **briefing/cc_variante_1cycle_demsar.md:87** și **refs_candidati.bib:136**: „decât în titlul unei referințe (Fall & Floyd 1996, p. 16)” → „decât în titlurile a două referințe: [FF96] (p. 16) și, ca „NewReno”, [RFC3782] (p. 17)”.

---

## Verificare completare todo — 6 Dec 2026

**Ce am verificat:**
- `report/sectiuni/02_related_work.tex`: nota de subsol de la r. 22, r. 56–72 și r. 116–125 (numerotarea actuală a fișierului);
- `report/sectiuni/05_4_evaluare.tex:93–100`;
- `docs/evaluare.md:139`.

**Cum am verificat:**
- Am folosit textele descărcate de mine pe 6 dec. (vezi r. 552+): RFC 5681 (txt), Vegas (manuscrisul), CUBIC (copia autorilor), BBR (CACM), Smith & Topin (arXiv v3), Demšar (JMLR).
- Pentru baseline-ul OneCycle, am consultat în plus documentația PyTorch: https://docs.pytorch.org/docs/2.15/generated/torch.optim.lr_scheduler.OneCycleLR.html.
- Fișiere din repo: `docs/P3_pipeline_baseline.md:87`, `docs/PLAN.md:73`.

| Fișier:rând | Verdict | Detalii |
|---|---|---|
| 02:22 (nota de subsol) | OK | Noile intrări (Vegas: manuscris; CUBIC: copia autorilor; BBR: CACM 60(2), 2017; Smith & Topin: arXiv v3) corespund copiilor citite. RFC 5681 și Demšar au fost citite în versiunea publicată, deci nu trebuie menționate în notă. |
| 02:56 | OK | `PLAN.md:73` („AIMD, MIMD, AIAD, Reno, CUBIC (+ Vegas)”). În `src/schedulers/congestion.py` există clasele `Reno` (r. 173) și `CUBIC` (r. 202), dar nu există încă una pentru Vegas. |
| 02:58 | **WRONG (minor: lipsește o rezervă)** | Scrie că pragul „`ssthresh` devine $\max(\mathit{FlightSize}/2, 2\cdot\mathit{SMSS})$”. RFC 5681, p. 7: „the value of ssthresh MUST be set to **no more than** the value given in equation (4)”. Pasul 2 din fast retransmit spune același lucru (p. 9). Ec. 4 e deci o limită superioară, nu valoarea exactă. Restul e OK: creșterea aditivă (ec. 3, p. 7); „cwnd set to ssthresh plus 3*SMSS” (pasul 3, p. 9); „deflating” la `ssthresh` (pasul 6, p. 10). „Pe care îi asociem cu Reno” marchează corect asocierea ca fiind a noastră (comentariul de la r. 60–61 e corect). |
| 02:62 | OK | Vegas, manuscrisul, p. 7: BaseRTT = minimul RTT-urilor; Expected / Actual; creștere liniară, menținere sau scădere liniară; „not only on dropped segments”. |
| 02:65 | OK | CUBIC, Alg. 1, p. 4: `cwnd ← cwnd∗(1−β)` cu `β ← 0.2`, deci 80%. p. 5: „We set β to 0.2”. p. 4: „t is the elapsed time from the last window reduction”, „plateau at Wmax” / „forming a plateau around Wmax”. p. 2: „depends only on the real time between two consecutive congestion events … the window growth becomes independent of RTTs”. |
| 02:68 | OK, imprecis | p. 64: „not using loss as a congestion indicator”. p. 61: „pacing_rate is BBR's primary control parameter”; cwnd_gain „bounds inflight to a small multiple of the BDP”. Ambele ferestre sunt date în sursă cu **„typically”**: „W_B is typically six to 10 RTTs”, „W_R (which is typically tens of seconds to minutes)” (p. 61). Draftul omite „typically”, iar „câteva RTT-uri” e mai vag decât sursa. |
| 02:71 | **WRONG (BBR)** | Scrie „Vegas și BBR folosesc **și** măsurători ale căii”. „Și” presupune că BBR folosește în plus pierderea, dar sursa spune că BBR nu folosește deloc pierderea ca semnal: „BBR not using loss as a congestion indicator” (p. 64). Pentru Vegas, „și” e corect: „not only on dropped segments” (p. 7). |
| 02:116 | OK | Abstractele arXiv 1706.02677 („develop a new warmup scheme”) și 1703.04782. |
| 02:118 (definiția 1cycle) | OK pe fond; **NEVERIFICAT** echivalența cu baseline-ul nostru | **(a) „crește liniar și apoi scade liniar”:** e acceptabil. Fraza 1cycle din p. 3 o prezintă ca „a slight modification of cyclical learning rate policy” („one cycle”), iar în același paragraf §3 (p. 3) un ciclu CLR „consists of two such steps – one in which the learning rate increases and the other in which it decreases”, cu „letting the learning rate change linearly” ca metodă recomandată. Combinarea e legitimă, dar ar trebui atribuită („ca în CLR”). Restul („smaller than the total number of iterations/epochs”, „decrease several orders of magnitude less than the initial learning rate for the remaining iterations”) e fidel. **(b) „pe care o folosim ca baseline (OneCycle)”:** baseline-ul planificat e `OneCycleLR` din PyTorch (`P3_pipeline_baseline.md:87`; codul de antrenare nu există încă în repo). Valorile implicite documentate de PyTorch diferă de descrierea din v3: „anneal_strategy='cos'” („Default: ‘cos’”), `pct_start=0.3`, `div_factor=25.0` (LR-ul inițial e max/25, nu max/3–4), `three_phase=False`, „momentum is cycled inversely to learning rate … Default: True”. Propoziția sugerează că rulăm exact schema din v3, ceea ce nu e confirmat. |
| 02:121 | OK | arXiv v3, p. 3: „The learning rate at this peak is the largest value to use as the maximum learning rate bound … dividing the maximum by a factor of 3 or 4”. |
| 02:123 | OK, imprecis | Vârful e cel al acurateței pe test (p. 3, Fig. 2a), deci afirmația e OK. Smith 2017 (v6, p. 4) scrie însă „when the accuracy **slows**, becomes ragged, or starts to fall”, iar draftul omite „slows”. |
| 02:125 | OK | `\todo` DECIZIE, fără conținut afirmat. |
| 05_4:93 | OK | Demšar p. 1 (abstract). „În ambele cazuri pe mai multe seturi de date” e corect: titlul articolului și §3.1 („comparisons of two classifiers over multiple data sets”). |
| 05_4:95 | OK | p. 6–7, cele trei motive. Pragul „∼30 data sets” e păstrat. |
| 05_4:98 | OK, imprecis („explicit”) | Partea „observațiile sunt seturi de date independente” e OK (p. 5, p. 26–27), la fel și „eșantioane dependente / varianță deplasată” (p. 5: „Since these samples are usually related … biased estimations of variance”; p. 26: „pestered by the biased variance estimations due to dependencies between the samples”). „Explicit” e justificat pentru **distincție**: „There is a fundamental difference between the tests used … on a single data set and … over multiple data sets” (p. 5). Nu e justificat pentru **excludere**. Articolul nu spune că lasă cazul în afară. Spune doar că problema setului unic „is not related to the comparison on multiple data sets in the sense that we would first have to solve the former problem in order to tackle the latter” (p. 5), iar în §2 trece în revistă lucrările despre setul unic (McNemar, 5×2cv, p. 1–2). |
| 05_4:100 | OK | Extinderea e etichetată ca a noastră. |
| evaluare.md:139 | OK, imprecis | Aceeași problemă cu „explicit în afara articolului”. În plus, „seturi de date **independente** (abstract, p. 1)” nu e în abstract (acolo scrie „over multiple data sets”); „independent” vine de la p. 5 și p. 26–27. |

### Totaluri

| Verdict | Număr de rânduri |
|---|---|
| OK | 11 |
| OK, imprecis | 4 |
| WRONG | 2 |
| NEVERIFICAT | 1 |

### Corecturi propuse (eu n-am modificat fișierele)

1. **02:58** (obligatoriu)
   - Text actual: „la o pierdere pragul \texttt{ssthresh} devine $\max(\mathit{FlightSize}/2,\, 2\cdot\mathit{SMSS})$”
   - Text corect: „la o pierdere pragul \texttt{ssthresh} este setat la cel mult $\max(\mathit{FlightSize}/2,\, 2\cdot\mathit{SMSS})$”
2. **02:71** (obligatoriu)
   - Text actual: „…în timp ce Vegas și BBR folosesc și măsurători ale căii, pentru care nu avem un analog direct în antrenare.”
   - Text corect: „…în timp ce Vegas folosește, pe lângă pierderi, și măsurători ale RTT-ului, iar BBR se bazează numai pe un model măsurat al căii, fără să folosească pierderea ca semnal; pentru aceste măsurători nu avem un analog direct în antrenare.”
3. **02:118** (obligatoriu, sau decizie P3)
   - Text actual: „…și definesc politica 1cycle, pe care o folosim ca baseline (OneCycle): un singur ciclu în care $\eta$ crește liniar și apoi scade liniar, mai scurt decât numărul total de iterații, după care…”
   - Text corect: „…și definesc politica 1cycle ca o modificare a CLR: un singur ciclu (în care, ca în CLR, $\eta$ crește și apoi scade liniar), mai scurt decât numărul total de iterații, după care learning rate-ul scade cu câteva ordine de mărime sub valoarea inițială pentru iterațiile rămase. Baseline-ul nostru OneCycle folosește implementarea \texttt{OneCycleLR} din PyTorch, care urmează aceeași idee, dar ai cărei parametri impliciți diferă (anelare cosinus, LR inițial $\eta_{\max}/25$, momentum ciclat invers față de LR).”
   - În plus: `\todo{DECIZIE P3: parametrii OneCycleLR (anneal_strategy, div_factor, three_phase, cycle_momentum)}`.
   - Alternativa: P3 setează parametrii ca să corespundă cu v3 (de ex. `anneal_strategy='linear'`, `div_factor` 3–4, `three_phase=True`). Atunci propoziția poate rămâne, dar valorile trebuie spuse.
4. **02:68** (recomandat)
   - Text actual: „(maximul ratei de livrare pe câteva RTT-uri) și timpul de propagare dus-întors (minimul RTT pe o fereastră de zeci de secunde până la minute)”
   - Text corect: „(maximul ratei de livrare pe o fereastră de obicei de 6–10 RTT-uri) și timpul de propagare dus-întors (minimul RTT pe o fereastră de obicei de zeci de secunde până la minute)”
5. **02:123** (recomandat)
   - Text actual: „maximul este punctul în care acuratețea devine „ragged” sau începe să scadă”
   - Text corect: „maximul este punctul în care creșterea acurateței încetinește, devine „ragged” sau acuratețea începe să scadă”
6. **05_4:98** (recomandat)
   - Text actual: „…sunt lăsate explicit în afara articolului \cite{demsar2006}.”
   - Text corect: „…sunt distinse explicit de cadrul articolului, care nu le tratează \cite{demsar2006}.”
7. **evaluare.md:139** (recomandat)
   - Text actual: „sunt explicit în afara articolului (p. 5, p. 26–27)”
   - Text corect: „sunt distinse explicit de cadrul articolului, care nu le tratează (p. 5, p. 26–27)”
   - Tot aici: „pe mai multe seturi de date independente (abstract, p. 1)” → „pe mai multe seturi de date (abstract, p. 1), care sunt independente (p. 5)”.

## Verificare analogia rwnd/cwnd (`docs/verificare_analogie_rwnd_cwnd.md`) — 10 Dec 2026

Verificator independent. Surse descărcate în această sesiune (toate HTTP 200, niciun fetch blocat):
- RFC 793: https://www.rfc-editor.org/rfc/rfc793.txt; pagina info: https://www.rfc-editor.org/info/rfc793; Crossref: https://api.crossref.org/works/10.17487/rfc0793 (301 → 200); doi.org: `10.17487/RFC0793` → 301 → `10.17487/RFC793` → 302 → rfc-editor.org/info/rfc793.
- RFC 5681: https://www.rfc-editor.org/rfc/rfc5681.txt
- Jacobson & Karels, LBL nov. 1988: https://ee.lbl.gov/papers/congavoid.pdf (text extras cu PDFKit; paginile PDF = numerele tipărite în antet).
- Pentru punctul „primul rwnd”: https://www.rfc-editor.org/rfc/rfc2581.txt și https://www.rfc-editor.org/rfc/rfc2001.txt.
- Paginile RFC = marcajul `[Page N]` de la finalul paginii.

| # | Afirmație (linie în notițe) | Verdict | Dovadă / corectură |
|---|---|---|---|
| 1 | Metadate RFC 793: Postel, „Transmission Control Protocol”, sept. 1981, RFC Editor, „Obsoleted by RFC 9293” (l. 9) | OK | Antet .txt: „RFC: 793”, „TRANSMISSION CONTROL PROTOCOL”, „September 1981”. Crossref: DOI `10.17487/rfc793`, autor J. Postel, publisher „RFC Editor”, issued 1981-09, type report. Pagina info: „Obsoleted by (1) RFC 9293”, „DOI https://doi.org/10.17487/RFC793”. |
| 2 | RFC 793 §1.5, p. 4, „Flow Control: TCP provides a means for the receiver to govern …” (l. 16) | OK | rfc793.txt l. 452–455, p. 4 (paragraful „Flow Control:” din §1.5 „Operation”, care începe pe p. 3). |
| 3 | RFC 793 §2.6, p. 10, „The receiving TCP reports a "window" …” (l. 17) | OK | rfc793.txt l. 787–791, p. 10. |
| 4 | RFC 793 §3.1, p. 16, câmpul Window „… willing to accept” (l. 18) | OK | rfc793.txt l. 1156–1160, p. 16. |
| 5 | RFC 793 §3.2, p. 19, `SND.WND - send window`, `RCV.WND - receive window` (l. 19) | OK | rfc793.txt l. 1333, 1343, p. 19. |
| 6 | „rwnd” nu apare în RFC 793; „receive window” apare doar ca variabilă a receptorului (`RCV.WND`) (l. 20) | imprecis | 0 apariții „rwnd”: OK. Dar „receive window” apare și în proză, nu doar ca variabilă (pp. 20, 24, 25, 26, 50, 53, 82; ex. p. 20: „The receive window is the portion of the sequence space…”), mereu pe partea receptorului. Corectură: „„Receive window” desemnează mereu fereastra receptorului (`RCV.WND`, p. 19; în text, ex. p. 20)”. Concluzia nu se schimbă. |
| 7 | RFC 793 §3.9, p. 72, „set SND.WND <- SEG.WND” (l. 20) | OK | rfc793.txt l. 4462, p. 72. |
| 8 | Prima apariție a numelui „rwnd” (l. 21, l. 83): NEVERIFICAT, posibil RFC 2581 | OK (NEVERIFICAT corect marcat); completare | RFC 2581 (Allman, Paxson, Stevens, April 1999), l. 99: „RECEIVER WINDOW (rwnd) The most recently advertised receiver window.” RFC 2001 (predecesorul, pe care 2581 îl înlocuiește): 0 apariții „rwnd”. „Primul document” rămâne NEVERIFICAT (n-am verificat alte surse). |
| 9 | Jacobson §1, p. 4: „Add a congestion window, cwnd, …” și „When sending, send the minimum of the receiver's advertised window and cwnd.” (l. 24) | OK | congavoid.pdf p. 4 (antet „1 GETTING TO EQUILIBRIUM: SLOW-START 4”). |
| 10 | Aceeași regulă în §3, p. 11 (l. 25) | OK | p. 11: antetul de pagină e „4 THE GATEWAY SIDE…”, dar bullet-ul e înainte de titlul „4 Future work” de pe aceeași pagină, deci în §3. |
| 11 | Anexa B, p. 20: „The sender's output routine always sends the minimum of cwnd and the window advertised by the receiver.” (l. 25) | OK | p. 20, „B The combined slow-start with congestion avoidance”. |
| 12 | Jacobson nu folosește „rwnd” (l. 26) | OK | 0 apariții în textul extras. |
| 13 | RFC 5681 §2, p. 3: definițiile rwnd și cwnd, „MUST NOT send … minimum of cwnd and rwnd” (l. 29–30) | OK | rfc5681.txt l. 149–154, p. 3. |
| 14 | RFC 5681 §3.1, p. 4: „sender-side limit … receiver-side limit on the amount of outstanding data. The minimum of cwnd and rwnd governs data transmission.” (l. 31) | OK | l. 212–217, p. 4. Precizarea „outstanding, nu rată” (l. 32) e corectă pentru rwnd; pentru cwnd textul spune „amount of data the sender can transmit … before receiving an acknowledgment”, deci tot cantitate, nu rată. |
| 15 | Cod: `src/schedulers/congestion.py:99` `self.lr = min(max(self.lr, self.lr_min), self.lr_max)` (l. 37) | OK, imprecis | Linia 99 e exact așa. Dar e un clip cu podea și plafon, nu doar `min(AIMD, lr_max)`: LR-ul efectiv e `min(max(lr, lr_min), lr_max)`. Corectură l. 37: „LR-ul efectiv este LR-ul propus, limitat între `lr_min` și `lr_max` (…:99)”. Default `lr_max = 1.0` la l. 16. |
| 16 | RFC 793 §3.7, p. 42: „related to the currently available data buffer space” (l. 41) | OK | rfc793.txt l. 2674–2678, p. 42 („Managing the Window”). Textul complet: „There is an assumption that this is related to the currently available data buffer space…”, deci e o ipoteză a RFC-ului, nu o regulă. |
| 17 | RFC 793 p. 42: „If more data arrives than can be accepted, it will be discarded” (l. 45) | OK | l. 2680–2681, p. 42. |
| 18 | Trimitere `docs/decizii.md:21` pentru „plafonul 1.0 e ales intenționat peste limita de instabilitate” (l. 44) | imprecis | Linia 21 e rândul din tabel al D8 și nu spune „peste limita de instabilitate”. Afirmația e la `docs/decizii.md:179` („rămâne 1.0, deci PESTE limita de instabilitate, ca AIMD să găsească singur limita”). Corectură: `docs/decizii.md:179`. Observație: pentru sentiment, `docs/decizii.md:109` spune „instabilitatea începe pe la ~1, treptat”, deci acolo 1.0 e la pragul instabilității, nu clar deasupra lui. |
| 19 | Jacobson p. 11: „the test conditions (e.g., 16 KB windows) were deliberately chosen to stimulate congestion” (l. 46) | OK (citat) | p. 11, înainte de titlul §4. |
| 20 | Interpretarea: „ferestrele (adică rwnd) au fost alese deliberat mai mari decât capacitatea drumului” (l. 46, l. 48) | imprecis | Jacobson nu le numește „receiver's advertised window”, ci „window size for the connection” (fig. 3, p. 5) și „Each connection was given a window of 16 KB” (fig. 7, p. 12). Nici nu spune că **o** fereastră depășește pipesize. Fig. 7 (p. 12): „Thus any two connections could overflow the available buffering and the four connections exceeded the queue capacity by 160%” (depășirea e cumulată, pe coada gateway-ului). Fig. 3 (p. 5): „the pipe plus gateway queue has enough capacity for a full window but the gateway queue alone does not”. Corectură: „în experimentele lui Jacobson, fiecare conexiune a primit o fereastră de 16 KB, aleasă deliberat ca să provoace congestie (p. 11); împreună, conexiunile depășeau capacitatea cozii gateway-ului (fig. 7, p. 12)”. Fără „adică rwnd” și fără „mai mare decât pipesize”. |
| 21 | Jacobson p. 10: `W_max` = „the pipesize … the largest sensible window for the unloaded path” (l. 46) | OK | p. 10: „Wmax is the pipesize (the delay-bandwidth product of the path minus protocol overhead — i.e., the largest sensible window for the unloaded path)”. |
| 22 | RFC 5681 §3.1, p. 5: „The initial value of ssthresh SHOULD be set arbitrarily high … allows the network conditions, rather than some arbitrary host limit, to dictate the sending rate.” (l. 49) | OK | rfc5681.txt l. 267–271, p. 5. Notițele omit „but ssthresh MUST be reduced in response to congestion” cu „…”, ceea ce e acceptabil. |
| 23 | Cod: `src/schedulers/congestion.py:195` `ssthresh = lr_max` implicit (l. 49) | OK | l. 195: `self.ssthresh = ssthresh if ssthresh is not None else self.lr_max`. |
| 24 | Pct. 5: RFC-urile și Jacobson nu spun nimic despre OneCycle (l. 51) | OK | Nici „OneCycle”, nici „learning rate” nu apar (afirmație negativă, verificată prin căutare în textele de mai sus). |
| 25 | Formularea propusă, partea 1: „emițătorul nu poate avea mai multe date nerecunoscute decât minimul dintre cwnd, adaptată prin AIMD, și rwnd \cite{jacobson1988,rfc5681}” (l. 55) | OK | RFC 5681 p. 3–4 (vezi #13, #14); Jacobson p. 4, p. 10 (AIMD), p. 20. |
| 26 | Formularea propusă, partea 2: „LR-ul schedulerelor noastre este minimul dintre valoarea adaptată prin AIMD și un plafon `lr_max` = 1.0” (l. 55) | imprecis | (a) codul aplică și podeaua `lr_min` (#15); (b) nu toate schedulerele TCP sunt AIMD pur: varianta cu slow-start crește multiplicativ sub `ssthresh` (congestion.py:198–200). Corectură: „LR-ul schedulerelor noastre TCP, adaptat prin AIMD (sau slow-start + AIMD), este tăiat la un plafon `lr_max` = 1.0”. |
| 27 | Formularea propusă, partea 3: „rwnd … stabilită de receptor și se schimbă în timp” (l. 55) | OK | RFC 5681 p. 3 („most recently advertised”), p. 4 („receiver-side limit”); RFC 793 p. 4 („returning a "window" with every ACK”). Dacă se păstrează doar \cite{jacobson1988,rfc5681}, sursa e suficientă. |
| 28 | Formularea propusă, partea 4: „plafonul nostru e o constantă aleasă intenționat peste limita de instabilitate” (l. 55) | OK, imprecis | Susținută de D8 (`docs/decizii.md:179`), dar pentru sentiment `docs/decizii.md:109` pune începutul instabilității „pe la ~1”. Variantă sigură: „ales intenționat larg, la sau peste limita de instabilitate găsită de LR range test”. |
| 29 | Formularea propusă, partea 5: „ca la o fereastră a receptorului mai mare decât capacitatea drumului \cite[p.~11]{jacobson1988}, doar mecanismul de congestie ține LR-ul în zona stabilă” (l. 55) | WRONG (atribuire) | Jacobson p. 11 nu vorbește despre o fereastră a **receptorului** mai mare decât capacitatea **drumului** (vezi #20). Corectură: „ca în experimentele lui Jacobson, unde ferestrele de 16 KB au fost alese deliberat ca să provoace congestie \cite{jacobson1988}, …”. Paginile 11–12 sunt ale PDF-ului LBL, nu ale proceedings-ului; nota l. 57 spune corect asta, deci citare fără pagină. |
| 30 | BibTeX `rfc793`: autor, titlu, type, number, institution, year, month, url (l. 67–77) | OK | Corespunde Crossref + antet + pagina info. Stilul e identic cu `rfc5681` din `docs/refs.bib:436–446` (același set de câmpuri, aceeași ordine). Titlul nu are acronime, deci nu are nevoie de `{…}`. |
| 31 | BibTeX `rfc793`: `doi = {10.17487/RFC0793}` (l. 75) | imprecis | DOI-ul canonic e `10.17487/RFC793`: așa apare pe https://www.rfc-editor.org/info/rfc793 și în Crossref (`10.17487/rfc793`). `RFC0793` e doar un alias (doi.org îl redirecționează 301 la `RFC793`). Notițele însele scriu „DOI 10.17487/rfc793” la l. 9 și l. 65. Corectură: `doi = {10.17487/RFC793},`. |
| 32 | NEVERIFICAT: paginile SIGCOMM '88 (pp. 314–329) pentru citatele Jacobson (l. 82) | OK (corect marcat) | N-am avut nici eu acces la versiunea din proceedings. Rămâne NEVERIFICAT. |

### Totaluri (analogia rwnd/cwnd)

| Verdict | Număr | Rânduri |
|---|---|---|
| OK | 24 | #1–5, 7–14, 16, 17, 19, 21–25, 27, 30, 32 |
| imprecis (inclusiv „OK, imprecis”) | 7 | #6, #15, #18, #20, #26, #28, #31 |
| WRONG | 1 | #29 |

La #8 și #32, notițele marchează corect NEVERIFICAT. Rămân NEVERIFICAT: primul document care introduce numele „rwnd” (RFC 2581 îl are, RFC 2001 nu) și paginile din proceedings-ul SIGCOMM '88.

## 10 dec – 05_4/02/evaluare (runda D8)

Verificator independent, 10 Dec 2026. Am verificat doar afirmațiile atribuite literaturii din părțile modificate azi (`git diff HEAD`) din `report/sectiuni/02_related_work.tex`, `report/sectiuni/05_4_evaluare.tex` și `docs/evaluare.md`, plus paragrafele de literatură vecine (nemodificate) pe care noile fraze se sprijină. Numerele interne ale proiectului nu au fost reverificate (claims-auditor).

Surse primare descărcate în această sesiune (text extras cu pypdf):
- Smith, arXiv 1506.01186v6: https://arxiv.org/pdf/1506.01186v6 ; DOI 10.1109/WACV.2017.58 reverificat în Crossref (titlu, autor Smith, Leslie N., WACV 2017, p. 464–472, mar 2017).
- Smith & Topin, arXiv 1708.07120v3: https://arxiv.org/pdf/1708.07120v3 ; DOI 10.1117/12.2520589 reverificat în Crossref (Smith, Topin; 2019-05-10).
- Demšar 2006: https://www.jmlr.org/papers/volume7/demsar06a/demsar06a.pdf (30 de pagini).
- Loshchilov & Hutter, arXiv 1608.03983v5: https://arxiv.org/pdf/1608.03983v5
- Holm 1979: nu are DOI în Crossref (căutarea bibliografică întoarce doar Holland & Copenhaver, Biometrics 1987); JSTOR nu a fost accesat.

Cheile `smith2017`, `smithtopin2019`, `loshchilov2017`, `demsar2006` există în `docs/refs.bib` (r. 125, 162, 138, 216). Nu există nicio intrare Holm.

| # | Loc | Afirmație | Verdict | Dovadă / corecție |
|---|-----|-----------|---------|-------------------|
| D8-1 | 02:101 | La Smith 2017, LR range test-ul e o rulare scurtă în care η **crește liniar**, din care se citesc limitele. | OK | Rezumatul, p. 1: „linearly increasing the learning rate of the network for a few epochs”. §3.3, p. 3: „run your model for several epochs while letting the learning rate increase linearly between low and high LR values”, iar „the learning rate will increase linearly from the minimum value to the maximum value”. Smith & Topin v3, p. 3, spun la fel: „slowly increased linearly throughout a pre-training run”. |
| D8-2 | 02:101 | „îl folosim, într-o variantă proprie descrisă mai jos” | OK | Diferența față de Smith (creștere exponențială și criteriu pe loss) e declarată explicit la 02:127. Precizarea e păstrată. |
| D8-3 | 02:123 (nemodificat, recitit) | La Smith & Topin, max = vârful curbei LR range test, iar min = max / 3 sau 4. | OK | v3, §3, p. 3: „The learning rate at this peak is the largest value to use as the maximum learning rate bound when using CLR. The minimum learning rate can be chosen by dividing the maximum by a factor of 3 or 4.” |
| D8-4 | 02:125 | La Smith & Topin, vârful este cel al **acurateței pe test**. | OK | v3, p. 3: „Figure 2a shows a typical curve from a LR range test, where the test accuracy has a distinct peak.” Legenda Fig. 2a: „a peak to indicate max_lr”. |
| D8-5 | 02:125 | La Smith 2017, maximul e punctul în care creșterea acurateței încetinește, devine „ragged” sau acuratețea începe să scadă (criteriu **pe acuratețe**). | OK | §3.3, p. 3–4: „plot the accuracy versus learning rate. Note the learning rate value when the accuracy starts to increase and when the accuracy slows, becomes ragged, or starts to fall. [...] set base lr to the first value and set max lr to the latter value.” Exemplul de pe p. 4: „above a learning rate of 0.006 the accuracy rise gets rough and eventually begins to drop”. Fig. 3: „Classification accuracy as a function of increasing learning rate”. |
| D8-6 | 02:127 | Criteriul lui P4 „nu este niciunul dintre acestea, pentru că se uită la loss, nu la acuratețe”. | OK (doar partea de literatură) | Ambele criterii din literatură sunt pe acuratețe (D8-4, D8-5), iar ambele surse folosesc creștere liniară (D8-1). Faptul că varianta noastră e exponențială e spus în aceeași frază. Detaliile lui P4 (EMA 0.98, valorile) nu fac parte din această verificare. |
| D8-7 | 02:128 | „lr0* este circa 1/3–1/4 din lr_sigur [...], ca regula lui Smith pentru limita minimă \cite{smith2017}” | imprecis (minor) | Regula există la Smith 2017, dar e prezentată ca **alternativă** la citirea lui base_lr din curbă. Text, p. 4: „Alternatively, one can use the rule of thumb that the optimum learning rate is usually within a factor of two of the largest one that converges [2] and set base lr to 1/3 or 1/4 of max lr.” În plus, la Smith max_lr se citește pe curba de acuratețe, pe când lr_sigur se citește pe loss, deci analogia e doar de proporție. **Text propus:** „Valoarea de pornire \texttt{lr0*} este circa 1/3--1/4 din \texttt{lr\_sigur} (0.03, respectiv 0.05), aceeași proporție ca regula empirică pe care Smith o dă, ca alternativă, pentru limita minimă a ciclului (\texttt{base\_lr} = 1/3 sau 1/4 din \texttt{max\_lr}) \cite{smith2017} și pe care Smith și Topin o reiau \cite{smithtopin2019}; la ei însă \texttt{max\_lr} vine din curba de acuratețe, nu din cea de loss. OneCycle primește $\eta_{\max}$ = \texttt{lr\_sigur}.” Opțional, ca sprijin pentru folosirea lui lr0* ca LR de pornire: Smith & Topin v3, p. 3: „The optimal initial learning rate for a typical (piecewise constant) training regime usually falls between these minimum and maximum values.” |
| D8-8 | 02:132 (comentariu) | „Smith 2017 (§3.3, p. 3-4: base_lr = 1/3 sau 1/4 din max_lr)” | imprecis (minor) | Regula e doar pe p. 4 (arXiv v6). **Corecție:** „Smith 2017 (arXiv v6, §3.3, p. 4: «Alternatively, ... set base lr to 1/3 or 1/4 of max lr»); aceeași regulă la Smith & Topin (v3, §3, p. 3)”. |
| D8-9 | 02:118 (s-a schimbat doar comentariul) | Descrierea 1cycle | OK (neschimbat) | v3, p. 3: „always use one cycle that is smaller than the total number of iterations/epochs and allow the learning rate to decrease several orders of magnitude less than the initial learning rate for the remaining iterations”. Despre CLR liniar: „letting the learning rate change linearly”. |
| D8-10 | 05_4:86, :88; evaluare.md:149, :212 | Wilcoxon e testul primar, iar t-testul e secundar. | OK (nu e atribuit literaturii) | Nu se citează nicio sursă pentru această decizie. Precizarea de la 05_4:117 („extindere a noastră, nu o recomandare a lui Demšar”) și cea de la evaluare.md:163 sunt păstrate. |
| D8-11 | 05_4:91; evaluare.md:152 | „Testul Wilcoxon elimină diferențele nule” | OK, cu observație | Fraza nu e atribuită niciunei surse și descrie corect codul (`analyze.py:932`, `zero_method="wilcox"`). Totuși varianta descrisă de Demšar, pe care o citează §5.4, e alta: §3.1.3, p. 7: „Ranks of di = 0 are split evenly among the sums; if there is an odd number of them, one is ignored.” **Text propus (opțional, după 05_4:91):** „Spre deosebire de varianta descrisă de Demšar, care împarte rangurile diferențelor nule între cele două sume \cite{demsar2006}, noi le eliminăm.” Pe același subiect, Demšar (p. 7) cere ca diferențele să nu fie rotunjite „to, say, one or two decimals”. Rotunjirea noastră la 9 zecimale, folosită doar pentru detectarea zerourilor și a legăturilor, nu intră în conflict cu această cerință. |
| D8-12 | 05_4:95–96; evaluare.md:155–156 | Corecția Holm | NEVERIFICAT / fără citare | Metoda e folosită fără nicio sursă, iar în `refs.bib` nu există nicio intrare Holm. Demšar descrie procedura step-down a lui Holm, p. 12–13: „Holm’s step-down procedure starts with the most significant p value. If p1 is below α/(k − 1) [...]”, și p. 13: „Holm’s procedure is more powerful than the Bonferroni-Dunn’s and makes no additional assumptions about the hypotheses tested”, „they can be used generally for controlling the family-wise error”. **Text propus:** „Corectăm p-urile cu metoda Holm \cite{demsar2006} peste ...”. Varianta cu sursa primară ar fi o intrare nouă, `holm1979`. Bibliografia lui Demšar (p. 29) o dă ca „S. Holm. A simple sequentially rejective multiple test procedure. Scandinavian Journal of Statistics, 6:65–70, 1979.”, dar metadatele **nu sunt verificate la editor**: Crossref nu are DOI, iar JSTOR nu a fost accesat. Dacă se adaugă, trebuie mai întâi verificate. |
| D8-13 | 05_4:101, :103; evaluare.md:154, :204 | Wilcoxon exact bilateral are p minim = 2/2^n (n = 3: 0.25; n = 5: 0.0625; n = 4: 0.125). Aproximarea normală cu legături dă 0.046 pentru 4 diferențe egale și 0.025 pentru 5. | OK (calcul refăcut) | Sub H0 cele 2^n combinații de semne sunt echiprobabile, iar cazul extrem, bilateral, are probabilitatea 2·2^(−n). Cu legături totale, rang 3 la n = 5: W+ = 15, media 7.5, var = 5·6·11/24 − (5³−5)/48 = 11.25, z = 2.236, p = 0.0253. La n = 4: var = 7.5 − 1.25 = 6.25, z = 2, p = 0.0455. Calcul fără corecție de continuitate, ca la scipy cu valorile implicite. Nu e afirmație din literatură. |
| D8-14 | 05_4:108 (nemodificat) | Loshchilov & Hutter: evidențierile din tabel nu se bazează pe teste statistice (prea puține rulări). | OK | arXiv v5, p. 6, legenda Tabelului 1: „Bold text is used only to highlight better results and is not based on statistical tests (too few runs).” |
| D8-15 | 05_4:110; evaluare.md:163 (nemodificate) | Demšar recomandă Wilcoxon pentru 2 clasificatori și Friedman + post-hoc pentru mai mulți, pe mai multe seturi de date. | OK | Rezumatul, p. 1: „the Wilcoxon signed ranks test for comparison of two classifiers and the Friedman test with the corresponding post-hoc tests for comparison of more classifiers over multiple data sets”. |
| D8-16 | 05_4:112; evaluare.md:163 | Argumentele împotriva t-testului: comensurabilitate, normalitate sub circa 30 de seturi de date, outlieri. | OK | §3.1.2: p. 6, „the t-test suffers from three weaknesses. The first is commensurability”; p. 6, „unless the sample size is large enough (∼ 30 data sets)”; p. 7, „the t-test is, just as averaging over data sets, affected by outliers”. |
| D8-17 | 05_4:115; evaluare.md:163 | La Demšar, observațiile sunt seturi de date independente; comparațiile pe un singur set (eșantioane dependente, varianță deplasată) sunt distinse explicit și nu sunt tratate. | OK | p. 5: „Since these samples are usually related, a lot of care is needed [...] biased estimations of variance”, „the problem of correct statistical tests for comparing classifiers on a single data set is not related to the comparison on multiple data sets”, „‘sample size’ [...] will refer to the number of data sets”. p. 26: „comparisons using a single data set are pestered by the biased variance estimations”. |
| D8-18 | 05_4:117; evaluare.md:163 | Wilcoxon pe perechi (seed) sau (seed, lr0) de pe un singur set de date = „extindere a noastră, nu o recomandare a lui Demšar”. | OK (precizarea e păstrată) | Concordă cu D8-17. |

**Totaluri (18 rânduri):** 15 OK (inclusiv „OK, cu observație” la D8-11), 2 imprecise (D8-7, D8-8), 1 NEVERIFICAT sau fără citare (D8-12), 0 WRONG.
