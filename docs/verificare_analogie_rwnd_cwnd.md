# Verificare: analogia plafon 1.0 ≈ rwnd, AIMD ≈ cwnd (D8)

Verificat pe 2026-12-10 (agent P1); corecturile citation-verifier (`docs/verificare_surse.md`, secțiunea „analogia rwnd/cwnd”) aplicate de orchestrator. Afirmația verificată e cea propusă de P4 în `docs/P1_literatura_evaluare.md:18`.

## Surse citite (text complet)

| Sursă | URL | Pagini folosite |
|---|---|---|
| RFC 793 (Postel, sept. 1981) | https://www.rfc-editor.org/rfc/rfc793.txt (HTTP 200); metadate: https://api.crossref.org/works/10.17487/rfc0793 (DOI 10.17487/rfc793, autor J. Postel, „RFC Editor”, 1981-09); pagina info https://www.rfc-editor.org/info/rfc793 („Obsoleted by RFC 9293”) | paginile RFC-ului (`[Page N]`) |
| Jacobson & Karels, versiunea revizuită LBL (nov. 1988) a articolului SIGCOMM '88 (`jacobson1988`) | https://ee.lbl.gov/papers/congavoid.pdf (HTTP 200), text extras cu PDFKit | paginile PDF-ului LBL, **nu** pp. 314–329 din proceedings |
| RFC 5681 (`rfc5681`) | https://www.rfc-editor.org/rfc/rfc5681.txt (HTTP 200) | paginile RFC-ului |

## Verdict pe sub-afirmații

**1. „rwnd e controlul de flux din TCP-ul original (RFC 793, 1981)”: OK pe fond, imprecis la nume.**
- RFC 793 §1.5, p. 4 („Flow Control”): „TCP provides a means for the receiver to govern the amount of data sent by the sender. This is achieved by returning a "window" with every ACK”.
- §2.6, p. 10: „The receiving TCP reports a "window" to the sending TCP. This window specifies the number of octets ... that the receiving TCP is currently prepared to receive.”
- §3.1, p. 16, câmpul „Window: 16 bits”, adică numărul de octeți „which the sender of this segment is willing to accept”.
- §3.2, p. 19: la emițător, `SND.WND - send window`; la receptor, `RCV.WND - receive window`.
- Termenul „rwnd” **nu apare** în RFC 793 (căutare în text: 0 apariții). „Receive window” apare doar pentru partea receptorului: variabila `RCV.WND` și în text (pp. 20, 24–26, 50, 53, 82). La emițător, aceeași valoare se numește „send window” (`SND.WND`), actualizată din `SEG.WND` (§3.9, p. 72: „set SND.WND <- SEG.WND”).
- Numele `rwnd` cu definiția „RECEIVER WINDOW” apare în RFC 5681 (vezi punctul 3). Nu am verificat prima apariție istorică a numelui (NEVERIFICAT, posibil RFC 2581).

**2. „cwnd vine din Jacobson (1988)” + regula min: OK.**
- Jacobson, §1 (slow-start), p. 4: „Add a congestion window, cwnd, to the per-connection state.” și „When sending, send the minimum of the receiver's advertised window and cwnd.”
- Aceeași regulă e repetată în §3 (congestion avoidance), p. 11, și în Anexa B, p. 20: „The sender's output routine always sends the minimum of cwnd and the window advertised by the receiver.”
- Jacobson nu folosește termenul „rwnd”, ci „receiver's advertised window”.

**3. Formularea „cel mult min(cwnd, rwnd)” și numele cwnd/rwnd: OK, cu sursa RFC 5681.**
- RFC 5681 §2, p. 3: „RECEIVER WINDOW (rwnd): The most recently advertised receiver window.”
- Tot acolo: „CONGESTION WINDOW (cwnd): ... a TCP MUST NOT send data with a sequence number higher than the sum of the highest acknowledged sequence number and the minimum of cwnd and rwnd.”
- §3.1, p. 4: „The congestion window (cwnd) is a sender-side limit ... while the receiver's advertised window (rwnd) is a receiver-side limit on the amount of outstanding data. The minimum of cwnd and rwnd governs data transmission.”
- Precizare: limita e pe datele **nerecunoscute încă** (outstanding), nu pe rata de trimitere.

**4. „Plafonul 1.0 ≈ rwnd (limită fixă, largă), AIMD ≈ cwnd”: imprecis.**

*Unde analogia e exactă:*
- Structura de min între două limite: LR-ul propus, limitat între `lr_min` și `lr_max` (`src/schedulers/congestion.py:99`: `self.lr = min(max(self.lr, self.lr_min), self.lr_max)`), la fel cum TCP trimite min(cwnd, rwnd) (RFC 5681 §3.1, p. 4).
- Rolurile celor două limite: una e adaptivă, controlată de semnalul de congestie (cwnd ↔ AIMD), iar cealaltă e o limită exterioară acestui mecanism (rwnd ↔ `lr_max`).

*Unde analogia nu ține:*
- **„Fixă” e greșit pentru rwnd.** rwnd e „the most recently advertised receiver window” (RFC 5681 p. 3) și vine cu fiecare ACK (RFC 793 p. 4). Reflectă spațiul de buffer disponibil „currently” (RFC 793 §3.7, p. 42: „related to the currently available data buffer space”), deci se schimbă în timp. `lr_max` = 1.0 e o constantă aleasă de noi.
- **Cine o fixează.** rwnd e stabilită de receptor, adică de cealaltă parte a conexiunii. `lr_max` e un hiperparametru al aceluiași scheduler, deci nu există un al doilea agent.
- **Ce limitează.** rwnd protejează receptorul (buffer), nu rețeaua. Este control de flux, nu de congestie (RFC 793 §1.5, p. 4; RFC 5681 §3.1, p. 4: „receiver-side limit”). Nu e o limită de instabilitate a rețelei.
  - Plafonul 1.0 e ales intenționat **peste** limita de instabilitate (D8, `docs/decizii.md:179`), deci nu corespunde unei capacități reale. Pe sentiment însă, `docs/decizii.md:109`: „instabilitatea începe pe la ~1, treptat”, deci acolo 1.0 e la limită, nu clar peste ea.
  - Depășirea rwnd ar duce la pierderea datelor la receptor (RFC 793 p. 42: „If more data arrives than can be accepted, it will be discarded”). Dar emițătorul nu are voie să o depășească, deci rwnd nu e un prag de instabilitate pe care algoritmul îl „descoperă”, cum e în cazul nostru.
- **Paralela mai precisă pentru „1.0, peste limita de instabilitate”:** în experimentele lui Jacobson, fiecare conexiune a primit o fereastră de 16 KB, aleasă deliberat ca să provoace congestie (p. 11); împreună, conexiunile depășeau capacitatea cozii gateway-ului (fig. 7, p. 12). Jacobson, p. 11: „the test conditions (e.g., 16 KB windows) were deliberately chosen to stimulate congestion”. Limita capacității drumului e `W_max`, „the pipesize ... the largest sensible window for the unloaded path” (p. 10). Prin analogie:
  - `lr_sigur` ≈ pipesize (limita de stabilitate);
  - `lr_max` = 1.0 ≈ fereastra aleasă deliberat ca să provoace congestie, astfel încât AIMD/cwnd e singurul mecanism care ține LR-ul sub limita de instabilitate.
- **O paralelă suplimentară, utilă:** RFC 5681 §3.1, p. 5: „The initial value of ssthresh SHOULD be set arbitrarily high (e.g., to the size of the largest possible advertised window) ... Setting ssthresh as high as possible allows the network conditions, rather than some arbitrary host limit, to dictate the sending rate.” Asta corespunde direct cu `ssthresh = lr_max` implicit (`src/schedulers/congestion.py:195`) și cu motivul pentru care plafonul e larg.

**5. „Plafonul 1.0” vs. OneCycle cu `lr_sigur`:** RFC-urile și Jacobson nu spun nimic despre OneCycle. Partea despre OneCycle din D8 se justifică doar prin Smith (`smith2017`, LR range test), nu prin analogia TCP.

## Formulare propusă (o frază, pentru §4 Metode)

> Ca în TCP, unde emițătorul nu poate avea mai multe date nerecunoscute decât minimul dintre fereastra de congestie (cwnd), adaptată prin AIMD, și fereastra anunțată de receptor (rwnd) \cite{jacobson1988,rfc5681}, LR-ul schedulerelor noastre TCP, adaptat prin AIMD (sau slow-start + AIMD), este tăiat la un plafon `lr_max` = 1.0; spre deosebire de rwnd, care e stabilită de receptor și se schimbă în timp, plafonul nostru e o constantă aleasă intenționat larg, la sau peste limita de instabilitate găsită de LR range test, astfel încât, ca în experimentele lui Jacobson, unde ferestrele de 16 KB au fost alese deliberat ca să provoace congestie \cite{jacobson1988}, doar mecanismul de congestie ține LR-ul în zona stabilă.

Notă: citare fără pagină; dacă se adaugă pagini, ele sunt ale PDF-ului LBL, nu ale proceedings-ului (vezi `docs/literatura.md:23`).

Dacă P4 vrea să menționeze originea controlului de flux, se poate adăuga RFC 793 (BibTeX mai jos), cu formularea „fereastra anunțată de receptor (controlul de flux din RFC 793)”, nu „rwnd din RFC 793”.

## BibTeX propus pentru RFC 793 (de adăugat în `refs.bib` de Alin, nu de mine)

```bibtex
% verificat: https://www.rfc-editor.org/rfc/rfc793.txt (antet: „RFC: 793”, „TRANSMISSION CONTROL PROTOCOL”, „September 1981”, Jon Postel, ISI)
%            https://api.crossref.org/works/10.17487/rfc0793 (DOI 10.17487/rfc793, autor J. Postel, publisher „RFC Editor”, 1981-09)
%            https://www.rfc-editor.org/info/rfc793 (Obsoleted by RFC 9293)
@techreport{rfc793,
  author      = {Postel, J.},
  title       = {Transmission Control Protocol},
  type        = {Request for Comments},
  number      = {793},
  institution = {RFC Editor},
  year        = {1981},
  month       = sep,
  doi         = {10.17487/RFC793},
  url         = {https://www.rfc-editor.org/info/rfc793}
}
```

## NEVERIFICAT

- Paginile din proceedings-ul SIGCOMM '88 (pp. 314–329) pentru citatele Jacobson. Am citit doar versiunea LBL.
- Primul document care introduce numele „rwnd”.
