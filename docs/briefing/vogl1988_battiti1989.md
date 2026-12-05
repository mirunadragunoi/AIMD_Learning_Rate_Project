# Briefing – Vogl et al. (1988) și Battiti (1989): regula „bold driver”

bibkeys: `vogl1988`, `battiti1989`. Note detaliate: `docs/literatura.md`.

- **Vogl et al.:** am citit **doar abstractul** (https://scholarsmine.mst.edu/math_stat_facwork/1421). Textul complet e pe Springer, cu autentificare.
- **Battiti:** text complet, https://content.wolfram.com/sites/13/2018/02/03-4-2.pdf, *Complex Systems* 3 (1989) 331–342. Paginile = paginile revistei.

## Ce trebuie să poți explica (5 puncte)

1. **Regula (Battiti, §2, p. 333).** Se urmărește eroarea după fiecare pas:
   - dacă scade, LR-ul se înmulțește cu `ρ ≈ 1.1`;
   - dacă crește, LR-ul se înmulțește cu `σ ≈ 0.5`, **pasul se anulează** și se reîncearcă.

   Aceasta e o **creștere multiplicativă și o scădere multiplicativă** a LR-ului, adică aceeași formă ca varianta noastră MIMD.

2. **Cine a inventat-o.** Battiti o atribuie lui Lapedes & Farber (1986) și Vogl et al. (1988) (refs. [7,16], p. 333 și p. 341). Abstractul lui Vogl confirmă doar că η „is varied dynamically” și că momentum-ul e pus la zero după un pas care nu reduce eroarea. **Factorii 1.1 / 0.5 sunt la Battiti, nu în abstractul lui Vogl.**

3. **De ce creștere exponențială?** Battiti spune că ea *va* provoca un „accident” după câțiva pași, iar accidentele „are productive”, pentru că LR-ul se resetează la o valoare potrivită terenului local (p. 333). Jacobson argumentează exact invers pentru ferestrele TCP („This is a mistake”, Jacobson p. 10). Aceeași formă primește verdicte diferite în cele două comunități, iar asta e un punct bun pentru slide-ul de cronologie.

4. **Robustețe.** `ρ` și `σ` „can be fixed once and for all”, iar performanța nu depinde critic de ele, „provided that the heuristic guidelines given above are respected”. Rezultatul e apropiat sau mai bun decât LR-ul fix optimizat (p. 334). La funcția de paritate, numărul mediu de cicluri:

   | Intrări | Backprop optim | Bold driver |
   |---|---|---|
   | 2 | 95 | 123 |
   | 3 | 265 | 225 |
   | 4 | 1200 | 564 |

   Sursa: Tabelul 4, p. 339.

5. **Ce diferă la noi.**
   - Bold driver anulează pasul greșit; schedulerul nostru doar schimbă LR-ul (`PLAN.md`).
   - Bold driver folosește gradientul pe tot setul de date (p. 333); noi folosim mini-batch-uri, deci semnalul are zgomot.

## Pentru cronologie

1988: Vogl et al. (Biological Cybernetics) și Jacobson (SIGCOMM). 1989: Battiti folosește numele „bold driver” (§2, p. 333), iar Chiu & Jain publică analiza AIMD. Originea numelui e NEVERIFICATĂ: Battiti nu spune că l-a inventat, iar textele complete Vogl et al. (1988) și Lapedes & Farber (1986) nu au fost accesate.
