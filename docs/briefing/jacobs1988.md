# Briefing – Jacobs (1988), *Increased Rates of Convergence Through Learning Rate Adaptation* (delta-bar-delta)

bibkey: `jacobs1988` · Text citit: **raportul tehnic COINS 87-117 (UMass, 2 nov. 1987)**, https://web.cs.umass.edu/publication/docs/1987/UM-CS-1987-117.pdf. **Articolul din *Neural Networks* 1(4):295–307 nu a fost accesat.** Paginile = paginile raportului și trebuie re-verificate în revistă înainte de a fi citate. Note detaliate: `docs/literatura.md`.

## Ce trebuie să poți explica (4 puncte)

1. **De ce e lentă coborârea pe gradient.** Când suprafața de eroare e alungită, LR-ul trebuie ales după direcția cea mai abruptă (`λ_max`). Pe direcția plată pașii rămân atunci prea mici (§4, p. 5–6).

2. **Cele patru euristici (§6, p. 8–9):**
   1. fiecare pondere are LR-ul ei;
   2. LR-urile variază în timp;
   3. dacă semnul derivatei rămâne același, LR-ul crește;
   4. dacă semnul alternează, LR-ul scade.

3. **Delta-bar-delta (§11, ec. 4, p. 15).** Regula de actualizare a LR-ului:
   - `Δε = +κ` dacă derivata curentă are același semn ca media exponențială a derivatelor anterioare;
   - `Δε = −φ·ε` dacă semnele sunt opuse.

   În cuvintele lui: „increments learning rates linearly, but decrements them exponentially” (p. 15). **Este forma AIMD, aplicată per pondere, din 1987–88**, cu justificarea: creșterea liniară evită LR-uri prea mari, iar scăderea exponențială ține LR-urile pozitive și reduce repede (p. 15).

4. **Diferența față de noi.**
   - Semnalul lui e concordanța de semn a gradientului, per pondere. Semnalul nostru e un salt al loss-ului, pentru un LR global (`PLAN.md`).
   - Jacobs testează aceiași parametri pe trei sarcini (§13.5, Tabelul 8, p. 28–29), adică tot o întrebare de robustețe.

## Rezultat pe care îl poți da (din raport)

Pe sarcina binary-to-local, numărul mediu de epoci până la soluție (Tabelul 7, p. 28):

| Metodă | Epoci (medie) |
|---|---|
| Steepest descent | 58.144,1 |
| Momentum | 7.212,3 |
| Delta-bar-delta | 2.154,2 |
| Hibrid | 871,5 |

## Pentru prezentare

Delta-bar-delta (1987–88) are **forma AIMD în optimizarea rețelelor neuronale**, în același interval în care Jacobson o introduce în TCP, iar Chiu & Jain o analizează pentru DECnet / OSI TP4 (Chiu & Jain, abstract p. 1: „Digital Networking Architecture and OSI Transport Class 4 Networks”). Că forma a apărut *independent* e deducția noastră: bibliografia raportului lui Jacobs (p. 30–31) nu citează nicio lucrare de rețele, ceea ce e consistent cu afirmația, dar nu o dovedește. Diferă însă semnalul și granularitatea: per pondere, nu global.
