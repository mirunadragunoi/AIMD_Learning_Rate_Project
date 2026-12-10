# Briefing – Loshchilov & Hutter (2017), *SGDR: Stochastic Gradient Descent with Warm Restarts*

bibkey: `loshchilov2017` · Text citit: arXiv:1608.03983v5 („Published as a conference paper at ICLR 2017”). Paginile = paginile PDF. Note detaliate: `docs/literatura.md`.

## Ce trebuie să poți explica (4 puncte)

1. **Cosine annealing.**
   - În fiecare rulare `i`, LR-ul scade după `η_t = η_min + ½(η_max − η_min)(1 + cos(π·T_cur/T_i))` (ec. 5, p. 4).
   - La restart, LR-ul sare înapoi la `η_max`, dar ponderile se păstrează („warm”) (§3, p. 4).
   - `T_mult` lungește perioada după fiecare restart (p. 4).
   - **Cosine e baseline-ul nostru de referință** în testele statistice.

2. **Rezultatul.** Rezultate comparabile sau mai bune cu „2× to 4× fewer epochs” decât programul cu trepte, pe WRN-28-10 și CIFAR (p. 2, p. 6). Ansamblul din snapshot-uri ajunge la 3,14% / 16,21% eroare (Tabelul 2, p. 7).

3. **Legătura cu lr0.** Pe ImageNet 32×32, autorii sugerează, ca interpretare posibilă („An interpretation of this might be that … SGDR reduces the problem of improper selection of the [initial learning rate]”, §4.5, p. 9; „might also reduce the problem of learning rate selection”, p. 11), că parcurgerea valorilor de la LR-ul inițial la 0 reduce problema alegerii LR-ului inițial; e o ipoteză apropiată de a noastră, nu un rezultat demonstrat.

4. **Restart pe ceas vs restart pe semnal.**
   - SGDR face restart după un număr fix de epoci.
   - În related work (§2.2, p. 3) se citează o schemă care face restart „whenever the objective function increases” (O'Donoghue & Candès). Aceasta e mai apropiată de un semnal de congestie.

## Detalii utile la întrebări

- Setup-ul lor (SGD cu momentum 0,9, weight decay 0,0005, batch 128; §4.1, p. 4) coincide cu al nostru la momentum și weight decay.
- Autorii notează că evidențierea cu bold din Tabelul 1 „is not based on statistical tests (too few runs)” (p. 6). Acest argument e util pentru partea noastră de evaluare.
