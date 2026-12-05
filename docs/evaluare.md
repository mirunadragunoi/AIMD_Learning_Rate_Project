# Evaluare – specificația metodelor (P1)

**Ce e acest fișier:** descrierea exactă a ce calculează `src/analyze.py`. E referința comună pentru echipă și pentru cod. Dacă se schimbă codul, se schimbă și fișierul (și invers). Textul `DEFINITII` din `src/analyze.py` (r. 66–124), afișat la fiecare rulare, spune același lucru pe scurt.

**Stare:** DRAFT, 5 dec 2026, actualizat 6 dec 2026 (R1 decis și implementat), scris după `src/analyze.py` așa cum e în acest moment (1090 de rânduri), `teste/test_analyze.py` și revizia statistică locală din 5 dec (fișier necomis) (rundele 1–3 și verificarea R1). Numerele de rând se referă la această versiune. Deciziile încă deschise sunt în §12. Nu conține rezultate.

**Rulare:**
```
python -m src.analyze <folder> [--referinta cosine] [--prag 0.9] [--marja 0.10]
                               [--nr-clase DATASET=K ...] [--baselines constant,step,cosine,onecycle,plateau]
                               [--epoci N | METODA=N ...] [--val-este-test] [--doar-valideaza]
                               [--out rezultate] [--eticheta NUME]
```
Pe CIFAR se rulează **întotdeauna** cu `--epoci N` (numărul planificat de epoci), vezi §3.

---

## 1. Datele de intrare

- Un CSV per rulare, cu cele 12 coloane din `PLAN.md` §3: `method, dataset, model, seed, lr0, step, epoch, lr, train_loss, val_loss, val_acc, congestion` (`COLOANE`, r. 28–29). Coloanele în plus (de ex. `test_acc`) sunt păstrate.
- Toate CSV-urile din folder sunt citite recursiv (`incarca_tot`, r. 265–308). Metoda, lr0 și seed-ul se iau **din coloane**, nu din numele fișierului.
- **Rulare** = cheia `(dataset, model, method, lr0, seed)` (`CHEIE`, r. 32). **Configurație** = `(dataset, model, method, lr0)` (rulările ei diferă doar prin seed). Toate comparațiile se fac separat pe fiecare `(dataset, model)`.
- Un fișier fără cele 12 coloane e sărit, cu mesaj (nu e log de rulare). Aceeași rulare în două fișiere → eroare.

## 2. Convenția CSV și validatorul (`valideaza_csv`, r. 162–251)

Convenția (decizia lui Alin, 5 dec 2026; e ce scrie deja `src/experiment_digits.py` cu `csv.DictWriter`):

- **celulă goală = neevaluat** la acel pas;
- o valoare **nefinită reală** se scrie literal `nan`, `inf` sau `-inf`;
- `train_loss`, `lr`, `step`, `epoch` **nu sunt niciodată goale**;
- `val_loss`, `val_acc` (și `test_acc`, dacă există) pot fi negoale **doar pe ultimul rând (după `step`) al unei epoci**. Acolo `nan` = valoare nefinită reală, gol = neevaluat.

Validatorul verifică fiecare fișier **înainte** de analiză. Dacă există cel puțin o eroare în oricare fișier, programul se oprește și afișează toate erorile, cu fișier / rând / step / coloană. Nu există euristici de reparare.

Erori, în ordinea în care le verifică codul:
0. Fișier care nu se poate citi (corupt / gol) (r. 182–185).
1. `train_loss`, `lr`, `step` sau `epoch` goale (r. 195–198).
2. Text care nu se poate citi ca număr într-o coloană numerică (r. 199–201); valoare neîntreagă în `seed`, `step`, `epoch`, `congestion` (r. 202–207).
3. `val_loss` și `val_acc` nu sunt ambele goale sau ambele scrise pe același rând (r. 208–210).

Dacă un fișier are erori de tipurile 1–3, verificările de mai jos nu se mai fac pentru el (au nevoie de `step`/`epoch` valide, r. 211–212). Următoarele se verifică per rulare, cu rândurile sortate după `step`:

4. Același `step` de mai multe ori în aceeași rulare (de ex. o rulare reluată și adăugată în același fișier) (G1, r. 216–221).
5. O epocă ce scade când `step` crește (G1, r. 222–225).
6. Epoci neconsecutive (de ex. 0, 1, 3) (G3, r. 226–231).
7. **Prima epocă a rulării diferită de 0** (de ex. 1..3, sau 3..4 dintr-un log căruia îi lipsește începutul) (R1, r. 232–236). Epocile încep de la 0 și sunt consecutive; altfel e eroare de validare. Motivul: time-to-accuracy se calculează ca `eticheta epocii + 1`, iar „neatins” = epoci planificate + 1; cu epoci numerotate de la 1, TTA ar ieși decalat cu o epocă, fără nicio eroare (`DEFINITII`, r. 76).

Dacă o rulare are erori de tipurile 4–7, verificările 8–9 nu se mai fac pentru ea (r. 237–238), fiindcă „ultimul rând al epocii” nu mai e bine definit:

8. Ultimul rând al unei epoci fără `val_acc`, **cu excepția ultimei epoci a rulării** (așa se recunoaște o rulare tăiată, §3) (r. 239–244).
9. O valoare negoală (inclusiv `nan`) în `val_loss`, `val_acc` sau `test_acc` pe un rând care **nu** e ultimul al epocii (r. 245–250). Asta respinge fișierele scrise cu `pandas.to_csv(na_rep='nan')`.

Numai validare: `python -m src.analyze <folder> --doar-valideaza` (cod de ieșire 0 = ok, 1 = erori).

**Ce NU verifică validatorul:** că alte coloane (`seed`, `lr0`, `method` etc.) nu sunt goale. (Începutul de la 0 e verificat din 6 dec 2026, regula 7.)

## 3. Epoci complete, rulări incomplete, epoci planificate

- **Epocă completă** = ultimul ei rând are `val_acc` scris (inclusiv `nan`) (`epoci`, r. 318–334). Validarea unei epoci se ia de pe acel rând; `test_acc` = ultima valoare scrisă în epocă.
- **Rulare incompletă** (`rulari`, r. 413): ultima ei epocă nu are validare (rulare tăiată la mijlocul epocii, de ex. timeout) **sau** are mai puține epoci complete decât epocile planificate ale metodei.
- O rulare incompletă **se evaluează la ultima epocă completă**, rămâne în toate tabelele și e numărată în `n_incomplete`. **Nu** devine divergentă din acest motiv (dar poate fi divergentă după §4).
- **Epoci planificate** (`epoci_planificate_per_rulare`, r. 344–354): `--epoci N` pentru toate metodele și/sau `--epoci METODA=N`. Fără `--epoci`, implicitul e maximul de epoci complete din același `(dataset, model, metodă)`; atunci o metodă tăiată la aceeași epocă în toate rulările NU apare ca incompletă. Programul avertizează dacă maximele diferă între metode (avertismentul G4, r. 404–412).
- Rulările cu mai multe epoci complete decât cele planificate sunt semnalate cu avertisment.

## 4. Rulări divergente (`rulari`, r. 357–426)

**Nivelul șansei** = `1/K`, cu `K` = numărul de clase al setului de date (`NR_CLASE`, r. 39: `digits` 10, `cifar10` 10, `tweet` 3, `imdb` 2; un set nou se adaugă cu `--nr-clase NUME=K`, altfel eroare).

O rulare e **divergentă** dacă cel puțin un criteriu e adevărat (coloana `criterii`):

| Criteriu | Condiție |
|---|---|
| `nefinit` | `train_loss` nefinit (`nan`/`inf`) la **orice** pas, sau `val_loss` nefinit la finalul **oricărei** epoci complete |
| `acc_lipsa` | `val_acc` scris `nan` la **ultima** epocă completă |
| `acc` | `val_acc` la **ultima** epocă completă ≤ `1/K + marja + 1e-6`, cu `marja` = 0.10 implicit (`--marja`); toleranța `1e-6` (`TOL_ACC`, r. 61) acoperă zgomotul float32 (de ex. 72/360 scris `0.20000000298`) |

- Divergența se decide pe `train_loss`, `val_loss` și `val_acc`, **niciodată pe `test_acc`**.
- Criteriul vechi pe mărimea `train_loss` a fost scos (dădea alarme false). `loss_ultima_epoca` apare doar informativ.
- **Înlocuire cu șansa:** o rulare divergentă primește acuratețea = `1/K` în mediile și minimele de acuratețe finală (M1, M4, tuned lr0), în ținta TTA și în selecția tuned lr0; nu și în aria sub curbă (M3) și în TTA per rulare, care folosesc val_acc brut (§11) (coloanele `val_acc_c` și `acc`). Nicio rulare nu e scoasă; `n_div` spune câte au fost înlocuite.
- O rulare **nedivergentă fără nicio epocă completă** are acuratețe NaN: e exclusă din medii (cu avertisment) și din selecția tuned lr0.

## 5. Metrica finală (`metrica_finala`, r. 337–341)

- Dacă CSV-urile au coloana `test_acc` cu valori: acuratețea finală raportată = `test_acc` la ultima epocă completă (coloana `metrica` = `test_acc`).
- Altfel: `val_acc` la ultima epocă completă (`metrica` = `val_acc`) și un avertisment. În raport, aceste numere se etichetează **„pe validare”**.
- `--val-este-test` (pentru digits, unde `val_acc` e calculat pe test): adaugă nota „val = test” în consolă, în legendele tuturor tabelelor, în figuri și în coloana `val_este_test` a fiecărui CSV exportat.

## 6. Metrici

Peste tot, „medie ± std” = media și abaterea standard **cu `ddof=1`** pe seed-uri (`_medie_std`, r. 437–440); cu un singur seed, std nu se calculează (apare `--`).

### M1. Acuratețea finală, grid-wide (`tabel_final`, r. 447–457)
Per configurație `(dataset, model, metodă, lr0)`: `acc_medie ± acc_std` pe seed-uri (divergent → șansă), plus `n_rulari`, `n_div`, `n_incomplete` și `train_loss_final_medie` (informativ).

### M2. Time-to-accuracy (`tinta_tta` r. 497–513, `epoca_stabila` r. 516–526, `time_to_accuracy` r. 529–573)
- **Ținta**, per `(dataset, model)`: `prag ×` maximul, peste configurațiile baseline `(metodă, lr0)`, al mediei pe seed-uri a `val_acc` finale (divergent → șansă). `prag` = 0.9 implicit (`--prag`). Baseline-urile: `constant, step, cosine, onecycle, plateau` (`--baselines`). **Ținta folosește doar `val_acc`, niciodată `test_acc`.** Dacă un `(dataset, model)` nu are niciun baseline, TTA se sare (cu mesaj). O metodă care nu e nici baseline, nici TCP cunoscută produce un avertisment și nu intră în țintă.
- **Per rulare**, pe epocile complete: `epoca` = prima epocă, **numărată de la 1** (`eticheta epocii + 1`), de la care `val_acc ≥ țintă` **până la ultima epocă completă** (începutul ultimei serii neîntrerupte peste țintă). Dacă la ultima epocă completă `val_acc < țintă` (sau NaN) → `atins = False`, `epoca` = NaN. Se raportează și `epoca_prima_atingere` (prima epocă ≥ țintă, chiar dacă apoi scade).
- **Cenzurare:** `epoca_cenzurata` = `epoca` dacă e atinsă, altfel `E + 1`, cu `E` = epocile planificate ale metodei rulării (§3). E o margine inferioară a timpului real și nu depinde de care rulări au atins ținta.
- **Agregare** per configurație (`tta_*.csv`) și per metodă peste toată grila (`tta_gridwide_*.csv`): `n_rulari`, `n_atins`, `n_neatins`, `frac_atins`, `epoca_medie_cenzurata`, `epoca_mediana_cenzurata`, `valoare_cenzura`, plus `epoca_medie_atinse ± epoca_std_atinse` = **media condiționată** pe rulările care ating ținta. Media condiționată favorizează metodele care eșuează des; în raport se dă întotdeauna împreună cu `frac_atins` și cu media/mediana cenzurată, și se etichetează „condiționată”.
- TTA folosește valorile `val_acc` brute ale fiecărei epoci; eticheta de divergență (§4) **nu** intră în TTA (vezi §11).

### M3. Aria sub curba de validare (`aria_sub_curba`, r. 576–586)
Per rulare: media `val_acc` pe **toate** epocile rulării; o epocă fără `val_acc` finit (inclusiv ultima epocă a unei rulări tăiate) contează ca șansă. Apoi medie ± std pe seed-uri, per configurație. Rularea divergentă **nu** e înlocuită în întregime cu șansa aici (vezi §11). Consecință: o rulare tăiată primește pentru epoca tăiată valoarea șansei, deci e penalizată (decizie deschisă, §12).

### M4. Robustețea la lr0, grid-wide (`robustete_lr0`, r. 474–487)
Per `(dataset, model, metodă)`: la fiecare lr0, media pe seed-uri a acurateței finale (divergent → șansă); apoi `acc_medie_grila` = media acestor valori peste grila de lr0, `acc_minima` = minimul lor, `lr0_cel_mai_slab` = lr0 la care apare minimul, plus `n_lr0`, `n_div`, `n_rulari`. E măsura directă pentru a doua întrebare a proiectului (sensibilitatea la lr0).

### M5. Rulări divergente și incomplete (`divergente`, r. 460–471)
Per `(dataset, model, metodă)`: `n_rulari`, `n_div`, câte rulări a prins fiecare criteriu (`n_nefinit`, `n_acc`, `n_acc_lipsa`; o rulare poate avea mai multe) și `n_incomplete`.

## 7. Cele două comparații (raportate separat, și în numele fișierelor)

| | Grid-wide (all lr0) | Tuned lr0 (selected on validation) |
|---|---|---|
| Ce rulări | toate rulările din grilă | per `(metodă, seed)`, o singură rulare |
| Întrebarea | cât contează lr0 / performanța fără reglarea lui lr0 | cât de bună e metoda când lr0 e ales bine |
| Fișiere | `final_gridwide_*`, `robustete_gridwide_*`, `tta_gridwide_*`, `teste_gridwide_*` | `tuned_lr0_selectie_*`, `tuned_lr0_final_*`, `tuned_lr0_teste_*` |
| Perechi în teste | `(seed, lr0)` | `seed` |

**Selecția tuned lr0** (`selectie_tuned_lr0`, r. 743–765): pentru fiecare `(dataset, model, metodă, seed)`, lr0 = argmax al `val_acc` finale (divergent → șansă), cu valorile rotunjite la 9 zecimale doar pentru comparație. **La egalitate se alege lr0 cel mai mic.** Dacă toate lr0 ale unui seed diverg, toate sunt la egalitate (șansă), se alege lr0 minim și se raportează șansa. Se raportează metrica finală (§5) a rulării alese; `tabel_tuned_lr0` (r. 768–779) dă media ± std pe seed-uri, `n_div_alese` și lr0 ales pentru fiecare seed.

Fără `test_acc`, lr0 e ales și raportat pe același `val_acc` → estimare **optimistă** (programul avertizează, r. 1015–1017).

## 8. Teste statistice (`test_pereche` r. 645–705, `_compara` r. 708–734, `holm` r. 591–606)

- Fiecare metodă vs **referința** (`--referinta`, implicit `cosine`), per `(dataset, model)`, pe perechile comune (§7). Dacă referința lipsește dintr-un `(dataset, model)`, programul se oprește înainte de orice export, cu lista metodelor disponibile.
- Mărimea comparată: acuratețea finală (§5), divergent → șansă. Perechile cu NaN pe oricare parte sunt excluse și numărate (`n_excluse_nan`). Sub 2 perechi → fără teste.
- **Diferențe:** `metodă − referință`. Se raportează `dif_medie`, `dif_mediana`, `castiga` / `pierde` / `egal`. Pentru zerouri și legături, diferențele se rotunjesc la 9 zecimale; t se calculează pe diferențele **nerotunjite**.
- **t-test pereche** (bilateral; `scipy.stats.ttest_1samp` pe diferențe, `df_t = n − 1`). Dacă `std(dif, ddof=1) < 1e-6`, t nu e definit: `t_degenerat = True`, `p_ttest` = NaN (sau 1 dacă toate diferențele sunt 0).
- **Wilcoxon signed-rank** (bilateral): zerourile se scot. Dacă nu există legături între |diferențele| nenule și sunt cel mult 50 de diferențe nenule (`WILCOXON_EXACT_MAX`, r. 614) → p **exact**, din distribuția celor 2^n combinații de semne (`wilcoxon_exact`, r. 617–642), `metoda_wilcoxon = 'exact'`. Altfel → aproximarea normală din scipy, `metoda_wilcoxon = 'approx'`, cu mesaj; la n mic, p aproximativ poate ieși sub minimul exact posibil. Toate diferențele 0 → `W = 0`, `p = 1`, `'toate egale'`.
- `p_minim_posibil = 2 / 2^n` (n = diferențe nenule; `p_minim_wilcoxon`, r. 609–611). Dacă e > 0.05, programul spune că p < 0.05 e imposibil. **Cu 3 seed-uri (comparația tuned), p minim = 2/2³ = 0.25.**
- **Holm** (`p_ttest_holm`, `p_wilcoxon_holm`): familia = metodele comparate cu referința în același `(dataset, model)`, **separat** pentru t și pentru Wilcoxon și **separat** pentru grid-wide și tuned lr0. Mărimea familiei e **fixă**: un p lipsă/nedefinit se numără ca p = 1 (nu micșorează familia), dar rămâne NaN în ieșire.

**Cum se citesc testele în raport:**
- Cu n = 3 seed-uri puterea e foarte mică; se spune deschis.
- În grid-wide, perechile `(seed, lr0)` ale aceluiași seed **nu sunt independente** (aceeași inițializare, același split), deci gradele de libertate supraestimează informația (revizia statistică locală din 5 dec (fișier necomis), S7).
- Un rezultat nesemnificativ nu înseamnă echivalență; nu facem afirmații de echivalență.
- **Demšar (2006):** recomandă Wilcoxon signed-ranks pentru doi clasificatori și Friedman + post-hoc pentru mai mulți, **pe mai multe seturi de date** (abstract, p. 1), care sunt independente (p. 5), și argumentează împotriva t-testului pereche în acel cadru (comensurabilitate, normalitate sub ~30 de seturi de date, outlieri; p. 6–7). Comparațiile pe un singur set de date (eșantioane dependente, varianță estimată deplasat) sunt distinse explicit de cadrul articolului, care nu le tratează (p. 5, p. 26–27). Folosirea lui Wilcoxon pe perechi `(seed)` sau `(seed, lr0)` de pe același set de date e **extinderea noastră**, nu recomandarea lui Demšar (`docs/literatura.md`, „Notițe adăugate 6 dec 2026”).
- Grid-wide și tuned lr0 se raportează separat. O metodă poate fi „mai puțin sensibilă la lr0” (grid-wide) fără să fie „mai bună” (tuned).
- Testul principal trebuie fixat **înainte** de a vedea rezultatele (§12).

## 9. Ieșiri

`<out>/tabele/<nume>_<eticheta>.csv` + `.tex` (pentru Overleaf) și `<out>/figuri/*.pdf` + `.png`.

| Fișier | Conținut |
|---|---|
| `final_gridwide_*` | M1 |
| `divergente_*` | M5 |
| `rulari_*` | un rând per rulare: criterii, acuratețe finală, `val_acc_c`, `acc`, incompletă, epoci planificate |
| `robustete_gridwide_*` | M4 |
| `tta_rulari_*`, `tta_*`, `tta_gridwide_*` | M2 per rulare / per configurație / per metodă |
| `arie_*` | M3 |
| `teste_gridwide_*` | §8, perechi `(seed, lr0)` |
| `tuned_lr0_selectie_*`, `tuned_lr0_final_*`, `tuned_lr0_teste_*` | §7–8, tuned lr0 |
| `sensibilitate_<eticheta>_<dataset>_<model>` (figură) | acuratețea finală medie pe seed-uri vs lr0 (axa x logaritmică), bandă ± std; marker gol = cel puțin o rulare divergentă înlocuită cu șansa; linia orizontală = șansa |
| `curbe_<eticheta>_<dataset>_<model>_lr<lr0>` (figură) | `val_acc` brut, medie pe seed-uri pe epoci (axa x de la 1), bandă ± std, o figură per lr0 |

- Fiecare CSV are coloana `val_este_test`; legendele `.tex` repetă regula de divergență, regula de selecție și regula Holm acolo unde se aplică.
- **Tabelele `.tex` au 3 zecimale** (`float_format="%.3f"`); CSV-urile au precizie completă. Dacă două metode diferă sub 0.0005, comparația se face pe CSV, nu pe `.tex`.

## 10. Corectitudinea comparației (ce trebuie să fie adevărat ca rezultatele să fie corecte; `analyze.py` NU poate verifica)

- Același `lr_max` (din LR range test, Smith 2017) pentru toate metodele cu plafon: AIMD & co. și OneCycle (`PLAN.md` §4; `P3_pipeline_baseline.md:87`).
- Toate deciziile (selecția lr0, ținta TTA, divergența) se iau pe **split-ul fix de validare** (5.000 de imagini scoase din train-ul CIFAR-10, `split_seed=12345`, `docs/date.md`). Testul se folosește **doar** pentru numerele finale.
- **Același buget de reglare** a hiperparametrilor pentru fiecare metodă (`P1_literatura_evaluare.md`, Sarcina 4; `P4_schedulere_congestie.md:181`).
- **NEVERIFICAT:** P4 a reglat MIMD/AIAD pe digits (`PLAN.md`, calendarul Vin 4 – Dum 6 dec), dar nu există un jurnal al reglării. Dacă reglarea s-a făcut pe split-ul folosit și la evaluare, metodele TCP au primit buget de reglare în plus → trebuie spus în raport (revizia statistică locală din 5 dec (fișier necomis), S8).
- Pe CIFAR: `--epoci N` mereu, același număr planificat de epoci pentru toate metodele (altfel mediile TTA cenzurate nu sunt comparabile).

## 11. Limite cunoscute ale implementării (comportament actual, documentat, nereparat)

1. **R1 (rezolvat, decizia lui Alin, 6 dec 2026):** validatorul cere acum ca prima epocă a fiecărei rulări să fie 0 (§2, regula 7), deci TTA = `eticheta + 1` e corect și un log fără primele epoci e respins. Rămâne aici doar ca istoric.
2. **R2 (acceptat așa):** o metodă cu zero epoci complete și fără --epoci primește TTA 1; semnalat de avertismentul G4; pe CIFAR --epoci N e obligatoriu.
3. Aria sub curbă (M3) folosește `val_acc` brut pentru rulările divergente (nu șansa pe toată rularea), spre deosebire de M1/M4 (revizia statistică locală din 5 dec (fișier necomis), S9).
4. TTA (M2) folosește `val_acc` brut: o rulare divergentă doar prin criteriul `nefinit` (de ex. un `train_loss` = `inf` la un pas) dar cu `val_acc` mare la final poate apărea ca „atinsă”.
5. Wilcoxon cu legături și foarte puține diferențe nenule dă un p „approx” fără sens statistic (dar care nu poate ieși semnificativ); recomandarea reviewer-ului: la sub 6 diferențe nenule, raportare „nu se poate testa” (S9). Neimplementat.
6. Pe digits (sanity check): `val_acc` e calculat pe test (`src/experiment_digits.py:150`), split-ul se schimbă cu seed-ul (`:56`), iar aceleași rulări diferă între mașini (cauză neconfirmată; raportul local de validare a grilei toy (necomis)). Numerele digits nu susțin afirmațiile principale.

## 12. Decizii deschise (pentru Alin / echipă)

1. **Testul principal:** t-test pereche sau Wilcoxon? (Trebuie fixat înainte de rezultate; altfel există libertatea de a alege p-ul convenabil.)
2. **Referința pentru afirmația principală:** `cosine` (implicit în cod) sau `onecycle`, cu același `lr_max`?
3. **Aria sub curbă pentru rulări tăiate** (stats-reviewer, revizia statistică locală din 5 dec, exemplul AUC, LOW): `epoci()` dă epocii finale tăiate `val_acc` = NaN, iar aria o numără ca epocă la nivelul șansei. Exemplu din review (10 clase): epocile 0.5 și 0.9 plus o a treia epocă tăiată dau aria (0.5 + 0.9 + 0.1)/3 = 0.50, nu 0.70 cât ar da epocile complete. Asta penalizează rulările incomplete, contrar principiului S1 (incompletă ≠ divergentă). Variante: aria calculată doar pe epocile complete, sau penalizarea păstrată și spusă explicit în raport. În așteptarea deciziei lui Alin.
4. **Rulări tăiate:** rămân, evaluate la ultima epocă completă (comportamentul actual), sau se exclud și se re-rulează?
5. (echipă) Coloana `test_acc` în formatul din `PLAN.md` §3. Fără ea, toate numerele finale sunt pe validare.
