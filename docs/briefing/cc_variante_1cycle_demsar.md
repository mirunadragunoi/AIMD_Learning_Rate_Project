# Briefing – Vegas, CUBIC, BBR, 1cycle (Smith & Topin), Demšar

Note detaliate și versiunile citite: `docs/literatura.md`, secțiunea „Notițe adăugate 6 dec 2026”. **Paginile sunt ale versiunilor citite:**
- Vegas: manuscris;
- CUBIC: copia autorilor;
- BBR: retipărirea CACM 60(2):58–66;
- Smith & Topin: arXiv v3;
- Demšar: JMLR 7:1–30.

---

## 1. TCP Vegas – Brakmo & Peterson (1995) · `brakmo1995`

1. **Semnalul e bazat pe întârziere / RTT, nu doar pe pierdere.** Reno „needs to create losses to find the available bandwidth” (p. 6). Vegas compară debitul așteptat `WindowSize/BaseRTT` cu cel măsurat, `Actual` (p. 7). `BaseRTT` = minimul RTT-urilor măsurate (p. 7).
2. **Regula de fereastră.** `Diff = Expected − Actual` (p. 7):
   - `Diff < α`: creștere liniară;
   - `Diff > β`: scădere liniară;
   - altfel: fereastra rămâne aceeași.

   Valorile: α = 1, β = 3 buffere (p. 8). Intervalul dintre ele „provides a damping effect” (p. 9).
3. **Pierderea contează în continuare.** Codul de timeout al lui Reno rămâne, iar fereastra se reduce doar pentru pierderi apărute după ultima reducere (p. 5–6). Formularea corectă: semnal bazat pe RTT **în plus față de** pierdere („not only on dropped segments”, p. 7).
4. **Rezultat:** „between 37 and 71% better throughput than Reno”, cu o cincime până la jumătate din retransmisii (p. 1).

## 2. CUBIC – Ha, Rhee & Xu (2008) · `ha2008`

1. **Funcția de creștere:** `W(t) = C(t − K)^3 + W_max`, cu `K = ∛(W_max·β/C)`, unde `t` = timpul de la ultima reducere a ferestrei (ec. 1–2, p. 4). Curba e concavă până la `W_max`, apoi convexă („max probing”) (p. 4–5).
2. **La ce reacționează: tot la pierdere.** „When a packet loss occurs, CUBIC reduces its window size by a factor of β. We set β to 0.2” (p. 5). În pseudocod: `cwnd ← cwnd·(1−β)`, cu `C = 0.4` (Alg. 1, p. 4).
3. **Independent de RTT:** creșterea „depends only on the real time between two consecutive congestion events” (p. 2).
4. **Compatibilitate cu TCP:** dacă TCP standard ar avea o fereastră mai mare, CUBIC folosește fereastra TCP (ec. 4, p. 5).

## 3. BBR – Cardwell et al. (2016) · `cardwell2016` (citit: retipărirea CACM 2017)

1. **Ce măsoară:**
   - `BtlBw` = maximul ratei de livrare pe 6–10 RTT;
   - `RTprop` = minimul RTT pe „tens of seconds to minutes” (p. 61).

   Punctul țintă e `inflight = BtlBw × RTprop` (BDP) (p. 59).
2. **Cum setează rata:** „pacing_rate is BBR’s primary control parameter”. În pseudocod, pasul dintre pachete e `size / (pacing_gain × BtlBw)`, iar `cwnd_gain × BDP` limitează datele în tranzit (p. 61–62).
3. **Sondare:**
   - ProbeBW folosește câștigurile 1.25, 0.75, apoi 1.00 (Fig. 4, p. 62);
   - Startup folosește câștigul `2/ln2`, iar Drain inversul lui (p. 63);
   - ProbeRTT coboară la 4 pachete în tranzit (p. 63–64).
4. **Nu e bazat pe pierderi:** „a direct consequence of BBR not using loss as a congestion indicator” (p. 64). Autorii numesc congestion control-ul bazat pe pierderi „the primary cause” al bufferbloat-ului și al debitului mic (p. 58).
5. **Rezultat:** în rețeaua B4 a Google, „2 to 25 times greater than CUBIC’s” (p. 64).

## 4. 1cycle / super-convergence – Smith & Topin (2019) · `smithtopin2019` (citit: arXiv v3)

1. **Definiția 1cycle** (p. 3): „always use one cycle that is smaller than the total number of iterations/epochs and allow the learning rate to decrease several orders of magnitude less than the initial learning rate for the remaining iterations”. Ciclul înseamnă creștere liniară de la min la max, apoi scădere liniară (p. 3).
2. **Cum se alege maximul** (p. 3): cu LR range test-ul, LR-ul crește liniar de la ~0. „The learning rate at this peak is the largest value to use as the maximum learning rate bound”. Minimul e „the maximum by a factor of 3 or 4”.
   *Atenție:* în Smith 2017, maximul e punctul în care acuratețea „slows, becomes ragged, or starts to fall” (p. 3–4). Trebuie să spunem ce criteriu folosim.
3. **Faza finală și momentum-ul.**
   - În v3, faza de după ciclu e doar „decrease several orders of magnitude”; termenul „annihilation” **nu apare** în v3.
   - Momentum-ul ciclic apare doar ca interval (de ex. 0.95–0.85, Tabelul 2; 0.9–0.85, p. 7). **Direcția lui față de LR e NEVERIFICATĂ în v3.**
4. **Rezultat:** Resnet-56 pe Cifar-10, 92,4% în 10.000 de iterații, față de 91,2% în ~80.000 cu LR constant pe porțiuni (p. 1). Condiția: LR-urile mari regularizează, deci celelalte forme de regularizare trebuie reduse (p. 1, p. 3–4).

## 5. Demšar (2006) · `demsar2006`

1. **Recomandarea** (p. 1): Wilcoxon signed-ranks pentru doi clasificatori; Friedman + post-hoc pentru mai mulți, „over multiple data sets”.
2. **De ce nu testul t pereche** (p. 6–7):
   - comensurabilitatea diferențelor;
   - normalitatea, care e necesară sub ~30 de seturi de date și greu de verificat pe eșantioane mici;
   - outlierii.

   Wilcoxon nu presupune normalitate, e mai puțin sensibil la outlieri și presupune comensurabilitate doar calitativ. Diferențele nu trebuie rotunjite (p. 8).
3. **Mai mulți clasificatori:**
   - ANOVA cu măsurători repetate e respinsă din cauza ipotezelor de normalitate și sfericitate (p. 10);
   - Friedman ordonează metodele pe fiecare set de date (p. 11);
   - post-hoc: Nemenyi pentru toți-contra-toți (CD, p. 11–12); față de o metodă de control, Bonferroni–Dunn sau Holm, mai puternice în acest caz (p. 12–13).
4. **Cadrul lui NU e cadrul nostru.**
   - La Demšar, „sample size” = numărul de seturi de date independente (p. 5).
   - Pentru un singur set de date, eșantioanele sunt dependente și varianța e estimată deplasat; articolul nu tratează acest caz (p. 5, p. 26–27).
   - Noi avem perechi (seed, lr0) pe același dataset.

   **Folosirea lui Wilcoxon / Friedman pe perechi (seed, lr0) e o alegere a noastră, nu o recomandare a lui Demšar.** Trebuie spus deschis în raport.

---

## Referință primară pentru TCP Reno (candidat, nu e în `refs.bib`)

RFC 5681, *TCP Congestion Control* (Allman, Paxson, Blanton, sept. 2009, Standards Track, DOI 10.17487/RFC5681).

- Specifică slow start, congestion avoidance, fast retransmit și fast recovery, „devised in [Jac88] and [Jac90]” (p. 2).
- Congestion avoidance: `cwnd += SMSS*SMSS/cwnd` (ec. 3, p. 7).
- La pierdere: `ssthresh = max(FlightSize/2, 2*SMSS)` (ec. 4, p. 7).
- Fast recovery: `cwnd = ssthresh + 3*SMSS`, apoi „deflating” la `ssthresh` (pașii 3 și 6, p. 9–10).

**Numele „Reno” nu apare în RFC 5681** decât în titlurile a două referințe: [FF96] (p. 16) și, ca „NewReno”, [RFC3782] (p. 17). Descrierea lui Reno ca implementare BSD e la Brakmo & Peterson (p. 1). Nota lui Jacobson din 1990 [Jac90] (end2end-interest, link FTP) nu a putut fi descărcată – NEVERIFICAT.
