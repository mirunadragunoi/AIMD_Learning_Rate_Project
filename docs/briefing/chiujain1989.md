# Briefing – Chiu & Jain (1989), *Analysis of the Increase and Decrease Algorithms for Congestion Avoidance in Computer Networks*

bibkey: `chiujain1989` · Text citit: scanul de pe https://www.cse.wustl.edu/~jain/papers/ftp/cong_av.pdf (versiunea din revistă, *Computer Networks and ISDN Systems* 17:1–14). Paginile = paginile revistei. Note detaliate: `docs/literatura.md`.

## Ce trebuie să poți explica (5 puncte)

1. **Cadrul.** `n` utilizatori împart o resursă și primesc un singur bit de feedback (supraîncărcat / subîncărcat). Feedbackul e sincron și există un singur bottleneck (p. 3–4). Ținta e „knee”, nu „cliff” (Fig. 1, p. 2).

2. **Cele patru politici liniare.** `x ← a_I + b_I·x` la creștere și `x ← a_D + b_D·x` la scădere. De aici vin cazurile MIMD, AIAD, AIMD, MIAD (p. 4). **Trei dintre ele (AIMD, MIMD, AIAD) sunt ablațiile noastre; MIAD nu e implementat** (`docs/P4_schedulere_congestie.md:14`).

3. **Criteriile.** Eficiență, echitate (indicele `(Σx)²/(nΣx²)`), distributivitate și convergență (p. 4–5). Convergența se măsoară prin două lucruri: timpul până la echilibru („responsiveness”) și mărimea oscilațiilor („smoothness”) (Fig. 3, p. 5).

4. **Rezultatul.**
   - Desenul cu doi utilizatori: AIMD ajunge la punctul optim (Fig. 5, p. 7). AIAD oscilează și nu devine echitabil (Fig. 6, p. 7).
   - Propoziția 1 (p. 9): scăderea trebuie să fie multiplicativă, iar creșterea trebuie să aibă o componentă aditivă.
   - Propoziția 3 (p. 12): AI + MD e optim pentru echitate.
   - MIMD nu îmbunătățește echitatea: câștigul depinde de `c = a/b`, iar la MIMD `a = 0` (ec. 7, p. 8). Aceasta e o deducție din ecuație, nu o frază din articol.

5. **Compromisul.** Un `a` sau un `b` mai mare înseamnă convergență mai rapidă, dar și depășiri mai mari: formulele pentru `t_e` și `s_e` (p. 12). Asta corespunde alegerii lui `alpha` și a factorului de scădere la noi.

## Limita pe care trebuie s-o spui deschis

Rezultatele de convergență sunt despre **echitatea între mai mulți utilizatori** (p. 3–5). Noi avem **un singur** LR. Criteriul de eficiență are un analog direct, cel de echitate nu are.

Articolul lasă deschise problemele feedbackului întârziat și ale funcționării asincrone (§5.1, p. 13–14). Semnalul nostru (loss pe mini-batch) are zgomot, ceea ce articolul nu tratează.

Formularea din `P1_literatura_evaluare.md` („arată de ce AIMD converge, iar AIAD și MIMD nu”) trebuie deci precizată: **converge la eficiență *și echitate*, în modelul cu n utilizatori.**
