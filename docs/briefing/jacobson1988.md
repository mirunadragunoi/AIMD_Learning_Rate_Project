# Briefing – Jacobson (1988), *Congestion Avoidance and Control*

bibkey: `jacobson1988` · Text citit: https://ee.lbl.gov/papers/congavoid.pdf (versiunea revizuită LBL, nov. 1988, Jacobson & Karels). **Paginile = paginile acestui PDF, nu pp. 314–329 din SIGCOMM '88.** Note detaliate: `docs/literatura.md`.

## Ce trebuie să poți explica (4 puncte)

1. **De unde vine problema.** În oct. 1986 debitul LBL → UC Berkeley a scăzut de la 32 Kbps la 40 bps („congestion collapse”) (p. 1). Autorii scriu că „much of the cause lies in transport protocol implementations (not in the protocols themselves)” (p. 1).

2. **Semnalul.** Pierderea din cauza deteriorării e rară, deci un pachet pierdut / un timeout înseamnă aproape mereu congestie. Avantaj: semnalul există deja în orice rețea, fără modificări (p. 8–9).
   *Legătura cu noi:* în proiect, „pachetul pierdut” e un salt al loss-ului peste EMA sau un NaN (`PLAN.md`). Corespondența e alegerea noastră, nu a lui Jacobson.

3. **AIMD, cu constantele lui.**
   - La congestie: `W ← d·W`, cu `d = 0.5` (p. 9–10).
   - Fără congestie: `W ← W + u`, cu `u = 1` pachet pe RTT; în cod, `cwnd += 1/cwnd` la fiecare ack (p. 10).
   - Creșterea multiplicativă e respinsă explicit: „This is a mistake. The result will oscillate wildly” (p. 10).
   - Recunoaște că a preluat schema lui Jain (nota 7, p. 9) → legătura cu Chiu & Jain.

4. **Slow-start ≠ congestion avoidance.** Slow-start pornește de la `cwnd = 1` și crește exponențial până la `ssthresh`, apoi intră AIMD; sunt „independent algorithms with completely different objectives” (p. 4, p. 11, Anexa B p. 20).
   *Atenție:* slow-start crește exponențial, iar warmup-ul din deep learning e de obicei liniar. Analogia „slow start ≈ warmup” trebuie formulată cu grijă.

## Un număr pe care îl poți da (verificat)

Patru conexiuni TCP pe aceeași legătură:
- fără congestion avoidance, 4.000 din 11.000 de pachete au fost retransmisii (Fig. 8, p. 13);
- cu congestion avoidance, 89 din 8.281 (Fig. 9, p. 14).

## Întrebări probabile

- *De ce 0.5?* Argumentul e specific rețelelor: dacă a apărut o conexiune nouă, ți-a rămas jumătate din lățimea de bandă (Anexa D, p. 22–23). Pentru LR, factorul trebuie justificat altfel.
- *Ce versiune citezi?* SIGCOMM '88, cum cer autorii (p. 1).
