# Briefing – Smith (2017), *Cyclical Learning Rates for Training Neural Networks*

bibkey: `smith2017` · Text citit: arXiv:1506.01186v6. **Paginile = paginile PDF arXiv, nu pp. 464–472 din WACV.** Note detaliate: `docs/literatura.md`.

## Ce trebuie să poți explica (4 puncte)

1. **Ideea.** LR-ul nu mai scade monoton, ci urcă și coboară între `base_lr` și `max_lr` (§3.1, p. 2). Forma e triunghiulară, aleasă pentru că e „the simplest function that incorporates this idea”; alte forme (Welch, Hann) au dat rezultate „equivalent” (p. 2, Fig. 2). Variante: `triangular2` și `exp_range` (p. 3).

2. **LR range test (îl folosim și noi pentru `lr_max`).** Se face o rulare scurtă cu LR-ul crescut liniar și se urmărește acuratețea:
   - `base_lr` = valoarea la care acuratețea începe să crească;
   - `max_lr` = valoarea la care curba devine „ragged” sau începe să scadă (§3.3, p. 3–4).

3. **Rezultatul pe care îl poți cita.**
   - Pe CIFAR-10, `triangular2` atinge 81,4% în 25.000 de iterații; LR-ul fix are nevoie de 70.000 (Tabelul 1, p. 4).
   - Dacă LR-ul doar scade (`decay`), rezultatul e 78,5%. Autorul conchide că sunt necesare și creșterea, și scăderea (p. 5).

4. **Diferența față de noi.** CLR e un program fix în timp și nu reacționează la loss. AIMD crește LR-ul până primește un semnal, apoi îl taie. Smith scrie că „CLR is likely most similar to the SGDR method” (§2, p. 2).

## Întrebări probabile

- *De ce acest articol și nu doar SGDR?* Pentru că de aici vine LR range test-ul, iar CLR are și faze de creștere a LR-ului, ca AIMD.
- *Afirmă Smith că CLR elimină reglarea LR-ului?* Da: „practically eliminates the need to tune the learning rate” (§1, p. 1). Aceeași întrebare stă la baza ipotezei noastre despre lr0.
