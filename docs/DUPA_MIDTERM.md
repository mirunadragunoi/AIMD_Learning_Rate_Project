# După mid-term – direcția proiectului

Mid-term-ul din 18 decembrie evaluează **planul proiectului și rezultatele preliminare**. Proiectul continuă după aceea, cu update-uri regulate și feedback de la echipa de curs. Fișierul ăsta descrie ce ne propunem să facem ca proiectul să fie complet.

**De confirmat cu profesorii (Sergiu, Sasha, Mircea):**
- [ ] data predării finale (raport + prezentare)
- [ ] formatul prezentării finale (durată, cine prezintă)
- [ ] cât de des se fac update-urile intermediare
- [ ] dacă există acces la GPU de la facultate

## Actualizare de la P4 (10 dec)

Direcții noi, din LR range test și simularea detectorului (`docs/decizii.md`, D8):

- **Range test repetat în mai multe momente ale antrenării** (de ex. după 0, 5, 15, 30 de epoci, pornind din checkpoint): coboară limita de instabilitate pe parcurs? Legătură directă cu „edge of stability” (§4) – limita măsurată se poate compara cu 2 / cea mai mare valoare proprie a Hessianei. (P4 + P1)
- **Sensibilitatea la plafon:** AIMD cu `lr_max` = 1.0 vs. ~2 × limita din range test vs. `lr_sigur`. (P4)
- **Prag de detecție adaptat pe tipul de date:** pe CIFAR-10 instabilitatea e o „prăpastie” (0 alarme până lângă explozie), pe sentiment e treptată (alarme de la LR ≈ 0.23). Un singur `thr` pentru ambele poate fi prea sensibil pe unul sau prea lent pe celălalt. (P4)

---

## 0. Feedback-ul de la mid-term (de completat pe 18 dec)

Notăm aici, imediat după prezentare, tot ce ni s-a spus. Fiecare punct devine o sarcină cu un responsabil.

| # | Feedback primit | Ce facem | Cine | Stare |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |

Feedback-ul are prioritate față de tot ce urmează mai jos.

---

## 1. Ce rămâne neterminat de la mid-term

Aici trec automat lucrurile din checklist-urile P1–P4 care n-au apucat să fie gata până pe 18 dec. De exemplu (dacă e cazul):
- Vegas;
- ResNet-18 pe toate metodele;
- 5 seed-uri în loc de 3;
- al doilea set de sentiment.

---

## 2. Experimente extinse (pentru rezultate solide)

| Ce | De ce | Cine (propunere) |
|---|---|---|
| **ResNet-18 pe toate metodele, 3–5 seed-uri** | la mid-term l-am rulat doar pe un subset; un model „real” face rezultatele mai convingătoare | P3 + toți (rulări) |
| **Sensibilitatea la lr0 pe ResNet-18** | ipoteza principală trebuie să țină și pe un model mai mare | P3 + P4 |
| **5 seed-uri** pentru experimentele principale | crește puterea testelor statistice | toți |
| **Adam / AdamW** pe lângă SGD | optimizerele adaptive ajustează deja pasul per parametru – mai ajută AIMD peste ele? | P3 |
| **Un set de date suplimentar** (de ex. CIFAR-100, sau AmazonPolarity) | arată dacă rezultatele se generalizează | P2 |
| **(opțional) Fine-tuning al unui transformer mic** (de ex. DistilBERT) pe sentiment | antrenare NLP „adevărată”, unde LR-ul contează mult mai mult decât la un MLP pe embedding-uri | P2 + P3 |

---

## 3. Extinderi ale metodei (partea de cercetare)

### 3.1 Alte semnale de congestie (P4)
- **Norma gradientului:** spike în norma gradientului în loc de spike în loss. Necesită o mică extindere a interfeței (de ex. `on_batch_end(loss, grad_norm=None)`) – de discutat cu P3.
- **Semnal pe validare:** congestie = `val_loss` a crescut față de epoca anterioară (prin `on_epoch_end`, deja prevăzut în interfață).
- **Detector pentru „rețeaua moartă”:** congestie și dacă EMA-ul curent e mult peste cel mai bun EMA văzut vreodată – rezolvă problema găsită pe digits.

### 3.2 Alți algoritmi de congestion control (P4)
- **Vegas** (dacă nu e gata la mid-term).
- **BBR:** în loc să reacționeze la pierderi, își construiește un model al rețelei (lățime de bandă maximă, întârziere minimă) și sondează periodic. Analog: estimează „cel mai bun ritm de scădere a loss-ului” și LR-ul la care a apărut, apoi sondează periodic în jurul lui.
- **DCTCP:** scăderea e proporțională cu **fracția** de pachete marcate, nu e mereu la jumătate. Analog natural: scade LR-ul proporțional cu fracția de batch-uri peste prag din ultima fereastră. Ar putea rezolva problema alarmelor false.

### 3.3 Mai multe „fluxuri”: AIMD per strat (P4 + P1, mai ambițios)
În TCP, AIMD împarte corect lățimea de bandă între mai multe fluxuri (rezultatul lui Chiu & Jain). Analog: câte un LR separat pentru fiecare strat sau grup de parametri (fiecare strat e un „flux”). Rămâne valabilă proprietatea de echitate? Ce LR-uri ajung să aibă straturile?

---

## 4. Analiză mai profundă (P1 + P4)

- **Legătura cu „edge of stability”** (Cohen et al. 2021): există un LR maxim stabil, aproximativ 2 / (cea mai mare valoare proprie a Hessianei). Măsurăm această valoare (prin power iteration) în momentele de congestie și verificăm dacă AIMD găsește singur limita asta – cum TCP găsește singur capacitatea rețelei. Ar fi rezultatul cel mai interesant al proiectului.
- **Sensibilitatea la parametrii proprii:** AIMD scapă de alegerea lui lr0, dar introduce α, β, prag, cooldown. Cât de sensibil e la *ei*? (ablație pe fiecare parametru, ceilalți ficși)
- **Analiza erorilor:** pe ce clase greșesc metodele (matrice de confuzie), diferă între ele?
- **Costul:** overhead-ul în timp al schedulerelor (ar trebui să fie neglijabil – de verificat și raportat).
- **Teste statistice mai solide:** cu 5 seed-uri și mai multe seturi de date, comparații pe mai multe seturi (Demšar 2006).

---

## 5. Reproductibilitate și curățenie (P3)

- `README.md`: instalare, o comandă per experiment, de unde se descarcă datele și embedding-urile.
- Toate configurațiile în `configs/`, toate rezultatele (CSV) arhivate pe Drive cu link în README.
- Testele trec (`python -m pytest teste/`).
- Un singur script care regenerează toate figurile și tabelele din raport din CSV-uri (`analyze.py`).
- Versiunile bibliotecilor fixate în `requirements.txt`.

---

## 6. Raportul și prezentarea finală

- Raportul de mid-term devine baza celui final: se actualizează §6 (rezultate complete), §7 devine „Limitări”, se adaugă §Discuție.
- Prezentarea finală: povestea completă – problema → analogia TCP → istoria ideii → ce am construit → ce a ieșit → ce înseamnă.
- Același principiu: textul îl scriem noi.

---

## 7. Plan pe faze (datele exacte după ce aflăm termenul final)

| Fază | Ce | Durată estimată |
|---|---|---|
| **A. Feedback + ce a rămas** | §0 și §1 | ~1 săptămână după 18 dec |
| **B. Experimente extinse** | §2 + semnalele/algoritmii noi din §3.1–3.2 | ~2 săptămâni |
| **C. Analiză** | §4 + eventual §3.3 | ~1–2 săptămâni |
| **D. Scriere + prezentare** | §5, §6 | ultima săptămână înainte de termen |

Vacanța de iarnă cade între fazele A și B. Experimentele lungi (ResNet-18, 5 seed-uri) se pot rula și atunci, împărțite pe conturile tuturor.

**Rolurile după mid-term:** rămân în mare aceleași (P1 analiză + raport, P2 date noi, P3 experimente extinse, P4 metode noi), dar se pot reîmpărți după feedback și după cine ce vrea să aprofundeze.
