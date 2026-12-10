# Evaluare – specificația metodelor (P1)

**Ce e acest fișier:** descrierea exactă a ce calculează `src/analyze.py`. E referința comună pentru echipă și pentru cod. Dacă se schimbă codul, se schimbă și fișierul (și invers). Textul `DEFINITII` din `src/analyze.py` (r. 89–187), afișat la fiecare rulare, spune același lucru pe scurt.

**Stare:** DRAFT, 5 dec 2026, actualizat 6 dec (R1) și 10 dec 2026 (D7, congestii, ablația `aimd_sigur`, Wilcoxon primar, deciziile lui P1). Scris după `src/analyze.py` necomis din 10 dec (1436 de rânduri, versiunea finală) și după `reviews/2026-12-10_stats.md` (rundele 1 și 2). Numerele de rând se referă la această versiune. Deciziile încă deschise sunt în §12. Nu conține rezultate.

**Rulare:**
```
python -m src.analyze <folder> [--referinta cosine] [--prag 0.9] [--marja 0.10]
                               [--nr-clase DATASET=K ...] [--baselines constant,step,cosine,onecycle,plateau]
                               [--metode-tcp aimd,aimd_sigur,reno,cubic,mimd,aiad,vegas]
                               [--epoci N | METODA=N ...] [--val-este-test] [--doar-valideaza]
                               [--out rezultate] [--eticheta NUME]
```
- **Un folder per experiment** (E1–E5, `P3_pipeline_baseline.md:147–151`), nu doar per set de date: E1 și E2 au același `(cifar10, smallcnn)` și, în același folder, s-ar amesteca în aceleași perechi grid-wide și în aceeași selecție tuned lr0. În plus, `--epoci` nu se poate da per set de date (`reviews/2026-12-10_stats.md`, R2-1).
- Pe CIFAR se rulează **întotdeauna** cu `--epoci N` (numărul planificat de epoci), vezi §3.
- Numele metodelor sunt configurabile (`--metode-tcp`, `--baselines`, r. 1225–1232); `aimd_sigur` (ablația „AIMD cu `lr_max` = `lr_sigur`”) e un **nume provizoriu**, de stabilit cu echipa (`ABLATIE_AIMD`, r. 46–48).

---

## 1. Datele de intrare

- Un CSV per rulare, cu cele 12 coloane din `PLAN.md` §3: `method, dataset, model, seed, lr0, step, epoch, lr, train_loss, val_loss, val_acc, congestion` (`COLOANE`, r. 29–30). Coloanele în plus (de ex. `test_acc`) sunt păstrate.
- Toate CSV-urile din folder sunt citite recursiv (`incarca_tot`, r. 351–394). Metoda, lr0 și seed-ul se iau **din coloane**, nu din numele fișierului.
- **Rulare** = cheia `(dataset, model, method, lr0, seed)` (`CHEIE`, r. 33). **Configurație** = `(dataset, model, method, lr0)` (rulările ei diferă doar prin seed). Toate comparațiile se fac separat pe fiecare `(dataset, model)`.
- Un fișier fără cele 12 coloane e sărit, cu mesaj (nu e log de rulare). Aceeași rulare în două fișiere → eroare (r. 389–393).
- **Fiecare nume de metodă e o metodă separată** (rând propriu în tabele, linie proprie în figuri). O **variantă** = nume `părinte + separator + sufix`, separatori `_ - . +` (`parinte`, r. 559–564; `SEPARATORI_VARIANTA`, r. 63), de ex. `aimd_sigur` → părintele `aimd`. Varianta apare imediat după părinte (`ordine_metode`, r. 567–589) și **nu e unită niciodată** cu el.

## 2. Convenția CSV și validatorul (`valideaza_csv`, r. 240–337)

Convenția (decizia lui Alin, 5 dec 2026; e ce scrie deja `src/experiment_digits.py` cu `csv.DictWriter`):

- **celulă goală = neevaluat** la acel pas;
- o valoare **nefinită reală** se scrie literal `nan`, `inf` sau `-inf`;
- `train_loss`, `lr`, `step`, `epoch` **nu sunt niciodată goale**;
- `val_loss`, `val_acc` (și `test_acc`, dacă există) pot fi negoale **doar pe ultimul rând (după `step`) al unei epoci**. Acolo `nan` = valoare nefinită reală, gol = neevaluat.

Validatorul verifică fiecare fișier **înainte** de analiză. Dacă există cel puțin o eroare în oricare fișier, programul se oprește și afișează toate erorile, cu fișier / rând / step / coloană. Nu există euristici de reparare.

Erori, în ordinea în care le verifică codul:
0. Fișier care nu se poate citi (corupt / gol) (r. 264–267).
1. `train_loss`, `lr`, `step` sau `epoch` goale (r. 277–280).
2. Text care nu se poate citi ca număr într-o coloană numerică (r. 281–283); valoare neîntreagă în `seed`, `step`, `epoch`, `congestion` (r. 284–289); `congestion` diferit de 0/1 (r. 290–291) sau gol (r. 292–293).
3. `val_loss` și `val_acc` nu sunt ambele goale sau ambele scrise pe același rând (r. 294–296).

Dacă un fișier are erori de tipurile 1–3, verificările de mai jos nu se mai fac pentru el (au nevoie de `step`/`epoch` valide, r. 297–298). Următoarele se verifică per rulare, cu rândurile sortate după `step`:

4. Același `step` de mai multe ori în aceeași rulare (de ex. o rulare reluată și adăugată în același fișier) (G1, r. 302–307).
5. O epocă ce scade când `step` crește (G1, r. 308–311).
6. Epoci neconsecutive (de ex. 0, 1, 3) (G3, r. 312–317).
7. **Prima epocă a rulării diferită de 0** (de ex. 1..3, sau 3..4 dintr-un log căruia îi lipsește începutul) (R1, r. 318–322). Motivul: time-to-accuracy se calculează ca `eticheta epocii + 1`, iar „neatins” = epoci planificate + 1; cu epoci numerotate de la 1, TTA ar ieși decalat cu o epocă, fără nicio eroare (`DEFINITII`, r. 98–99).

Dacă o rulare are erori de tipurile 4–7, verificările 8–9 nu se mai fac pentru ea (r. 323–324), fiindcă „ultimul rând al epocii” nu mai e bine definit:

8. Ultimul rând al unei epoci fără `val_acc`, **cu excepția ultimei epoci a rulării** (așa se recunoaște o rulare tăiată, §3) (r. 325–330).
9. O valoare negoală (inclusiv `nan`) în `val_loss`, `val_acc` sau `test_acc` pe un rând care **nu** e ultimul al epocii (r. 331–336). Asta respinge fișierele scrise cu `pandas.to_csv(na_rep='nan')`.

**D7 (oprire la primul loss nefinit; propunerea lui P4, `decizii.md:84–89`, încă neaprobată de echipă):** reprezentarea în CSV pe care o citește analiza e: **ultimul rând** al rulării are `train_loss` scris literal `nan`/`inf`, iar `val_loss`/`val_acc` (și `test_acc`) `nan` sau goale. **Fără coloană nouă.** Validatorul o acceptă fără regulă specială (e ultimul rând al ultimei epoci, unde ambele forme sunt permise; r. 259–261); interpretarea e în §3–4.

Numai validare: `python -m src.analyze <folder> --doar-valideaza` (cod de ieșire 0 = ok, 1 = erori; r. 1271–1280).

**Ce NU verifică validatorul:** că alte coloane (`seed`, `lr0`, `method` etc.) nu sunt goale; că un rând cu `train_loss` nefinit are validarea `nan`/goală (un `val_acc` finit pe rândul de oprire e acceptat, §3).

## 3. Epoci complete, rulări oprite, rulări incomplete, epoci planificate

- **Epocă completă** = ultimul ei rând are `val_acc` scris (inclusiv `nan`) (`epoci`, r. 404–429). Validarea unei epoci se ia de pe acel rând; `test_acc` = ultima valoare scrisă în epocă (r. 418–419).
- **Rulare oprită (D7, `oprita_nefinit`)**: ultimul rând al rulării are `train_loss` nefinit (r. 422–425). Dacă `val_acc` de pe acel rând e `nan` sau gol, epoca de oprire **nu** e completă (`nan` acolo e marcaj, nu evaluare; r. 426–428). Un `val_acc` finit pe rândul de oprire e o evaluare reală: epoca rămâne completă, rularea e tot oprită. O rulare oprită e **divergentă** (criteriul `nefinit`, §4) și **nu** e incompletă (r. 512–513).
- **Rulare incompletă** (`rulari`, r. 513): ultima ei epocă nu are validare (rulare tăiată la mijlocul epocii, de ex. timeout, cu `train_loss` finit) **sau** are mai puține epoci complete decât epocile planificate ale metodei, **și** nu e oprită D7.
- O rulare incompletă **rămâne în analiză** (decizia lui P1, 10 dec), **se evaluează la ultima epocă completă**, apare în toate tabelele și e numărată în `n_incomplete`. **Nu** devine divergentă din acest motiv (dar poate fi divergentă după §4).
- **Tăiată și divergentă doar pe acuratețe** (`taiata_divergenta_reluare`, r. 518–520): o rulare incompletă, divergentă și fără oprire D7 (de ex. `val_acc` sub prag după 2 din 30 de epoci) **nu** primește șansa pe epocile lipsă (ar fi discontinuu: 0.199 vs 0.201 la epoca 2 mută aria cu ~0.07, r. 518–519); acuratețea ei finală e totuși șansa (§4). E semnalată (`n_taiate_div_reluare`, mesaj „RELUATI-LE”, r. 533–538) și **trebuie re-rulată**.
- **Epoci planificate** `E` (`epoci_planificate_per_rulare`, r. 439–449): `--epoci N` pentru toate metodele și/sau `--epoci METODA=N`. Fără `--epoci`, implicitul e maximul de epoci complete din același `(dataset, model, metodă)`.
- **`--epoci` obligatoriu (F2, `EPOCI_OBLIGATORII`, r. 80; verificarea r. 1289–1305):** fără `--epoci`, dacă există cel puțin o rulare oprită D7 **sau** maximele de epoci complete diferă între metode în același `(dataset, model)`, programul se oprește cu **eroare** (nu avertisment), înainte de orice export. Motiv: cu implicitul, o metodă care se oprește mereu devreme ar părea completă și rapidă (`reviews/2026-12-10_stats.md`, finding 2).
- **Ce nu prinde F2:** un folder în care toate metodele sunt tăiate la aceeași epocă (de ex. toate rulările CIFAR oprite de Colab la 20 din 30) are maxime egale și nicio oprire D7, deci nu dă eroare și `n_incomplete` = 0 (R2-2). Doar `--epoci N` rezolvă cazul.
- Rulările cu mai multe epoci complete decât cele planificate sunt semnalate cu avertisment (r. 521–524).

## 4. Rulări divergente (`rulari`, r. 452–543)

**Nivelul șansei** = `1/K`, cu `K` = numărul de clase al setului de date (`NR_CLASE`, r. 40: `digits` 10, `cifar10` 10, `tweet` 3, `imdb` 2; un set nou se adaugă cu `--nr-clase NUME=K`, altfel eroare, r. 397–401).

O rulare e **divergentă** dacă cel puțin un criteriu e adevărat (coloana `criterii`, r. 484–492):

| Criteriu | Condiție |
|---|---|
| `nefinit` | `train_loss` nefinit (`nan`/`inf`) la **orice** pas (inclusiv rândul de oprire D7), sau `val_loss` nefinit la finalul **oricărei** epoci complete |
| `acc_lipsa` | `val_acc` scris `nan` la **ultima** epocă completă |
| `acc` | `val_acc` la **ultima** epocă completă ≤ `1/K + marja + 1e-6`, cu `marja` = 0.10 implicit (`--marja`, r. 1222); toleranța `1e-6` (`TOL_ACC`, r. 72) acoperă zgomotul float32 (de ex. 72/360 scris `0.20000000298`) |

- Divergența se decide pe `train_loss`, `val_loss` și `val_acc`, **niciodată pe `test_acc`**.
- Criteriul vechi pe mărimea `train_loss` a fost scos (dădea alarme false). `loss_ultima_epoca` apare doar informativ.
- **Înlocuire cu șansa:** o rulare divergentă primește acuratețea = `1/K` în mediile și minimele de acuratețe finală (M1, M4, tuned lr0), în ținta TTA și în selecția tuned lr0 (coloanele `val_acc_c` și `acc`, r. 499–500). În TTA per rulare e mereu „neatinsă” (M2). Aria sub curbă (M3) are regula ei. Nicio rulare nu e scoasă; `n_div` spune câte au fost înlocuite.
- O rulare **nedivergentă fără nicio epocă completă** are acuratețe NaN: e exclusă din medii (cu avertisment, r. 539–542) și din selecția tuned lr0.

## 5. Metrica finală (`metrica_finala`, r. 432–436)

- Dacă CSV-urile au coloana `test_acc` cu valori: acuratețea finală raportată = `test_acc` la ultima epocă completă (coloana `metrica` = `test_acc`).
- Altfel: `val_acc` la ultima epocă completă (`metrica` = `val_acc`) și un avertisment. În raport, aceste numere se etichetează **„pe validare”**.
- `--val-este-test` (pentru digits, unde `val_acc` e calculat pe test): adaugă nota „val = test” în consolă, în legendele tuturor tabelelor, în figuri și în coloana `val_este_test` a fiecărui CSV exportat (r. 1179–1190, 1427).

## 6. Metrici

Peste tot, „medie ± std” = media și abaterea standard **cu `ddof=1`** pe seed-uri (`_medie_std`, r. 596–599); cu un singur seed, std nu se calculează (apare `--`).

### M1. Acuratețea finală, grid-wide (`tabel_final`, r. 606–616)
Per configurație `(dataset, model, metodă, lr0)`: `acc_medie ± acc_std` pe seed-uri (divergent → șansă), plus `n_rulari`, `n_div`, `n_incomplete` și `train_loss_final_medie` (informativ).

### M2. Time-to-accuracy (`tinta_tta` r. 660–676, `epoca_stabila` r. 679–689, `time_to_accuracy` r. 692–741)
- **Ținta**, per `(dataset, model)`: `prag ×` maximul, peste configurațiile baseline `(metodă, lr0)`, al mediei pe seed-uri a `val_acc` finale (divergent → șansă). `prag` = 0.9 implicit (`--prag`, r. 1220). Baseline-urile: `constant, step, cosine, onecycle, plateau` (`--baselines`). **Ținta folosește doar `val_acc`, niciodată `test_acc`.** Dacă un `(dataset, model)` nu are niciun baseline, TTA se sare (cu mesaj, r. 670–672). O metodă care nu e nici baseline, nici TCP, nici variantă a unei metode TCP produce un avertisment și nu intră în țintă (`metode_necunoscute`, r. 650–657; r. 1322–1327).
- **Per rulare**, pe epocile complete plus, la rulările oprite D7, câte o epocă cu `val_acc` = șansă pentru fiecare epocă planificată lipsă (`epoci_completate`, r. 744–757): `epoca` = prima epocă, **numărată de la 1** (`eticheta epocii + 1`), de la care `val_acc ≥ țintă` **până la ultima epocă** (începutul ultimei serii neîntrerupte peste țintă). Dacă la ultima epocă `val_acc < țintă` (sau NaN) → `atins = False`, `epoca` = NaN. Se raportează și `epoca_prima_atingere` (prima epocă ≥ țintă, chiar dacă apoi scade; valoare **brută**).
- **Orice rulare divergentă e „neatinsă”** (F4, `TTA_DIVERGENT_NEATINS`, r. 82; r. 718–719), oricâte epoci ar fi terminat, ca la acuratețea finală (divergent → șansă). Atenție la citirea `tta_rulari_*`: o rulare divergentă poate avea `atins = False` și totuși `epoca_prima_atingere` completat (R2-4).
- **Cenzurare:** `epoca_cenzurata` = `epoca` dacă e atinsă, altfel `E + 1`, cu `E` = epocile planificate ale metodei rulării (§3; r. 720). E o margine inferioară a timpului real și nu depinde de care rulări au atins ținta.
- **Agregare** per configurație (`tta_*.csv`) și per metodă peste toată grila (`tta_gridwide_*.csv`): `n_rulari`, `n_atins`, `n_neatins`, `frac_atins`, `epoca_medie_cenzurata`, `epoca_mediana_cenzurata`, `valoare_cenzura`, plus `epoca_medie_atinse ± epoca_std_atinse` = **media condiționată** pe rulările care ating ținta (r. 728–741). Media condiționată favorizează metodele care eșuează des; în raport se dă întotdeauna împreună cu `frac_atins` și cu media/mediana cenzurată, și se etichetează „condiționată”.

### M3. Aria sub curba de validare (`aria_sub_curba`, r. 760–784)
- Per rulare: media `val_acc` pe **epocile complete** (decizia lui P1, 10 dec). O epocă tăiată **nu** intră; un `val_acc` nefinit pe o epocă completă contează ca șansă (r. 772).
- Exemplu (10 clase): epocile 0.5 și 0.9 plus o a treia epocă tăiată dau aria (0.5 + 0.9)/2 = 0.70 (înainte de 10 dec dădeau 0.50, cu epoca tăiată numărată ca șansă).
- **Rulare oprită D7** cu mai puține epoci complete decât `E`: fiecare epocă planificată de după ultima epocă completă primește șansa (`COMPLETARE_SANSA = "d7"`, r. 78; r. 514–517), deci media e pe `E` epoci și o metodă instabilă nu e avantajată de faptul că s-a oprit devreme (`n_completate_sansa`). Exemplu din revizie (digits, `E` = 4): epocile 0.8 și 0.9, apoi oprire D7 → (0.8 + 0.9 + 0.1 + 0.1)/4 = 0.475.
- Orice altă rulare (incompletă nedivergentă, tăiată și divergentă pe acuratețe): doar epocile complete. O rulare divergentă care a terminat toate epocile are aria pe `val_acc` **brut**, necorectată (spre deosebire de M1 și M2).
- Apoi medie ± std pe seed-uri, per configurație, cu `n_div`, `n_incomplete`, `n_completate_sansa`, `n_fara_arie` (rulări nedivergente fără nicio epocă completă: arie NaN).

### M4. Robustețea la lr0, grid-wide (`robustete_lr0`, r. 634–647)
Per `(dataset, model, metodă)`: la fiecare lr0, media pe seed-uri a acurateței finale (divergent → șansă); apoi `acc_medie_grila` = media acestor valori peste grila de lr0, `acc_minima` = minimul lor, `lr0_cel_mai_slab` = lr0 la care apare minimul, plus `n_lr0`, `n_div`, `n_rulari`. E măsura directă pentru a doua întrebare a proiectului (sensibilitatea la lr0).

### M5. Rulări divergente, oprite și incomplete (`divergente`, r. 619–631)
Per `(dataset, model, metodă)`: `n_rulari`, `n_div`, câte rulări a prins fiecare criteriu (`n_nefinit`, `n_acc`, `n_acc_lipsa`; o rulare poate avea mai multe), `n_incomplete`, `n_oprite_nefinit` (D7) și `n_taiate_div_reluare` (de re-rulat).

### M6. Congestii (cerut de P4; `congestii_per_rulare` r. 787–805, `tabel_congestii` r. 808–840)
- Per rulare, pe **toate** rândurile (inclusiv o epocă tăiată și rândul de oprire D7): `n_pasi` = numărul de rânduri logate; `n_congestii` = suma coloanei `congestion`; `congestii_la_1000_pasi` = 1000 × `n_congestii` / `n_pasi` (normalizare la lungimea rulării; rulările D7 sunt mai scurte).
- `lr_mediu_congestie` = media lr-ului **înainte** de scădere pe pașii cu `congestion` = 1, adică lr-ul de pe **rândul anterior** al rulării (lr0 pentru primul rând) (r. 797–799). Presupune că lr e logat **după** pasul schedulerului, ca în `src/experiment_digits.py:142` (`on_batch_end`), `:145` (log `get_lr()`). **Pentru `train.py` e de confirmat** (fișierul nu există încă; NEVERIFICAT). `lr_mediu_dupa_congestie` = lr de pe rândul cu congestia (după scădere), secundar.
- Rândul de oprire D7 intră și el: dacă `train.py` loghează după `on_batch_end`, acel rând are `congestion` = 1 (loss-ul nefinit forțează o scădere) și lr-ul lui intră în medie (`reviews/2026-12-10_stats.md`, finding 5).
- Apoi, per `(dataset, model, metodă, lr0)`: medie ± std (ddof=1) pe seed-uri pentru `n_pasi`, `n_congestii`, `congestii_la_1000_pasi`, `lr_mediu_congestie`, plus media `lr_mediu_dupa_congestie`. **Mediile de lr sunt doar peste cele `n_cu_congestii` rulări care au congestii; `n_fara_congestii` spune câte lipsesc** (r. 825–827).
- O metodă care nu e TCP (`--metode-tcp` sau variantă a uneia) și nu are niciun rând cu `congestion` = 1 în `(dataset, model)` apare cu `status` = `n.a.` și valori de congestie NaN (r. 817–819, 833–838).

## 7. Cele două comparații (raportate separat, și în numele fișierelor)

| | Grid-wide (all lr0) | Tuned lr0 (selected on validation) |
|---|---|---|
| Ce rulări | toate rulările din grilă | per `(metodă, seed)`, o singură rulare |
| Întrebarea | cât contează lr0 / performanța fără reglarea lui lr0 | cât de bună e metoda când lr0 e ales bine |
| Fișiere | `final_gridwide_*`, `robustete_gridwide_*`, `tta_gridwide_*`, `teste_gridwide_*`, `ablatie_gridwide_*` | `tuned_lr0_selectie_*`, `tuned_lr0_final_*`, `tuned_lr0_teste_*`, `tuned_lr0_ablatie_*` |
| Perechi în teste | `(seed, lr0)` | `seed` |

**Selecția tuned lr0** (`selectie_tuned_lr0`, r. 1024–1046): pentru fiecare `(dataset, model, metodă, seed)`, lr0 = argmax al `val_acc` finale (divergent → șansă), cu valorile rotunjite la 9 zecimale doar pentru comparație. **La egalitate se alege lr0 cel mai mic.** Dacă toate lr0 ale unui seed diverg, toate sunt la egalitate (șansă), se alege lr0 minim și se raportează șansa. Se raportează metrica finală (§5) a rulării alese; `tabel_tuned_lr0` (r. 1049–1060) dă media ± std pe seed-uri, `n_div_alese` și lr0 ales pentru fiecare seed.

Fără `test_acc`, lr0 e ales și raportat pe același `val_acc` → estimare **optimistă** (programul avertizează, r. 1338–1340).

## 8. Teste statistice (`test_pereche` r. 899–959, `_compara` r. 968–1008, `holm` r. 845–860)

- **Referința = `cosine`** (decizia lui P1, 10 dec; `--referinta`, implicit `cosine`, r. 1218), fixată înainte de rezultatele CIFAR (tabelele de verificare pe digits folosesc `--referinta constant`, fiindcă acolo nu există cosine). Dacă referința lipsește dintr-un `(dataset, model)`, programul se oprește înainte de orice export, cu lista metodelor disponibile (r. 1307–1312).
- **Testul primar = Wilcoxon signed-rank; t-testul pereche = secundar** (decizia lui P1, 10 dec). În tabele, coloanele Wilcoxon vin înaintea celor de t-test (`COLOANE_TESTE`, r. 1011–1015; `NOTA_TESTE`, r. 198–199). Ambele bilaterale.
- Mărimea comparată: acuratețea finală (§5), divergent → șansă. Perechile cu NaN pe oricare parte sunt excluse și numărate (`n_excluse_nan`). Sub 2 perechi → fără teste (r. 926–928).
- **Diferențe:** `metodă − referință`. Se raportează `dif_medie`, `dif_mediana`, `castiga` / `pierde` / `egal`. Pentru zerouri și legături, diferențele se rotunjesc la 9 zecimale; t se calculează pe diferențele **nerotunjite** (r. 913–915).
- **Wilcoxon signed-rank:** zerourile se scot. Dacă nu există legături între |diferențele| nenule și sunt cel mult 50 de diferențe nenule (`WILCOXON_EXACT_MAX`, r. 868) → p **exact**, din distribuția celor 2^n combinații de semne (`wilcoxon_exact`, r. 871–896), `metoda_wilcoxon = 'exact'`. Altfel → aproximarea normală din scipy, `metoda_wilcoxon = 'approx'`, cu mesaj (r. 938–944); la n mic, p aproximativ poate ieși sub minimul exact posibil. Toate diferențele 0 → `W = 0`, `p = 1`, `'toate egale'` (r. 929–930).
- **t-test pereche** (`scipy.stats.ttest_1samp` pe diferențe, `df_t = n − 1`). Dacă `std(dif, ddof=1) < 1e-6`, t nu e definit: `t_degenerat = True`, `p_ttest` = NaN (sau 1 dacă toate diferențele sunt 0) (r. 945–955).
- `p_minim_posibil = 2 / 2^n` (n = diferențe nenule; `p_minim_wilcoxon`, r. 863–865). Dacă e > 0.05, programul spune că p exact < 0.05 e imposibil și că un p aproximativ (cu legături) nu e interpretabil (r. 956–958). **Cu 3 seed-uri (comparația tuned pe tweet și imdb, E4/E5), p minim Wilcoxon = 2/2³ = 0.25: niciun test Wilcoxon tuned lr0, nici în familia principală, nici în ablație, nu poate ajunge la 0.05 (t-testul secundar poate, cu df = 2).** Pe CIFAR-10, în grila lui P3 (`P3_pipeline_baseline.md:147–151`): tuned lr0 n-are sens în E1/E3 (un singur lr0) și n-are perechi în E2 (un seed); grid-wide, p Wilcoxon exact minim = 0.25 în E1 (3 seed-uri) și 2/2⁵ = 0.0625 în E2 (5 lr0, 1 seed); cu legături, p aproximativ poate ieși sub 0.05 în E2 (0.025 la 5 diferențe egale, `metoda_wilcoxon = 'approx'`). Dacă grila nu se schimbă (întrebare deschisă pentru echipă), testele pe CIFAR-10 sunt doar indicative.
- **Holm, familia principală** (procedura Holm: Demšar 2006, pp. 12–13; `p_ttest_holm`, `p_wilcoxon_holm`, r. 1000–1001): metodele comparate cu referința în același `(dataset, model)`, **fără variante** (F7, `FAMILIE_FARA_VARIANTE`, r. 84; r. 981–983), **separat** pentru t și pentru Wilcoxon și **separat** pentru grid-wide și tuned lr0. Mărimea familiei e **fixă**: un p lipsă/nedefinit se numără ca p = 1 (nu micșorează familia), dar rămâne NaN în ieșire.
- **Holm, familia ablațiilor** (r. 984–989; exportate în `ablatie_gridwide_*` și `tuned_lr0_ablatie_*`, r. 1416–1424): fiecare variantă vs părintele ei (`tip_comparatie` = `vs parinte`) și vs referință (`vs referinta`, dacă referința nu e chiar părintele); Holm doar în această familie, per `(dataset, model)`, separat pentru t și Wilcoxon, grid-wide și tuned. Ablația `aimd_sigur` **nu** e testată direct față de `onecycle`.
- Variantă = nume `părinte + separator + sufix` **cu părintele prezent în același `(dataset, model)`** (`variante`, r. 962–965). O variantă al cărei părinte lipsește într-un `(dataset, model)` trece acolo în familia principală (R2-5).

**Cum se citesc testele în raport:**
- Cu n = 3 seed-uri puterea e foarte mică; se spune deschis.
- În grid-wide, perechile `(seed, lr0)` ale aceluiași seed **nu sunt independente** (aceeași inițializare, același split), deci gradele de libertate supraestimează informația (revizia statistică locală din 5 dec (fișier necomis), S7).
- Un rezultat nesemnificativ nu înseamnă echivalență; nu facem afirmații de echivalență.
- **Demšar (2006):** recomandă Wilcoxon signed-ranks pentru doi clasificatori și Friedman + post-hoc pentru mai mulți, **pe mai multe seturi de date** (abstract, p. 1), care sunt independente (p. 5), și argumentează împotriva t-testului pereche în acel cadru (comensurabilitate, normalitate sub ~30 de seturi de date, outlieri; p. 6–7). Comparațiile pe un singur set de date (eșantioane dependente, varianță estimată deplasat) sunt distinse explicit de cadrul articolului, care nu le tratează (p. 5, p. 26–27). Folosirea lui Wilcoxon pe perechi `(seed)` sau `(seed, lr0)` de pe același set de date e **extinderea noastră**, nu recomandarea lui Demšar (`docs/literatura.md`, „Notițe adăugate 6 dec 2026”).
- Grid-wide și tuned lr0 se raportează separat. O metodă poate fi „mai puțin sensibilă la lr0” (grid-wide) fără să fie „mai bună” (tuned).

## 9. Ieșiri

`<out>/tabele/<nume>_<eticheta>.csv` + `.tex` (pentru Overleaf) și `<out>/figuri/*.pdf` + `.png`.

| Fișier | Conținut |
|---|---|
| `final_gridwide_*` | M1 |
| `divergente_*` | M5 |
| `rulari_*` | un rând per rulare: criterii, acuratețe finală, `val_acc_c`, `acc`, incompletă, oprită D7, `taiata_divergenta_reluare`, epoci planificate, `epoci_completate_sansa` |
| `robustete_gridwide_*` | M4 |
| `tta_rulari_*`, `tta_*`, `tta_gridwide_*` | M2 per rulare / per configurație / per metodă |
| `arie_*` | M3 |
| `congestii_*` | M6 |
| `teste_gridwide_*` | §8, familia principală, perechi `(seed, lr0)` |
| `ablatie_gridwide_*` | §8, familia ablațiilor, perechi `(seed, lr0)` |
| `tuned_lr0_selectie_*`, `tuned_lr0_final_*`, `tuned_lr0_teste_*`, `tuned_lr0_ablatie_*` | §7–8, tuned lr0 |
| `sensibilitate_<eticheta>_<dataset>_<model>` (figură) | acuratețea finală medie pe seed-uri vs lr0 (axa x logaritmică), bandă ± std; marker gol = cel puțin o rulare divergentă înlocuită cu șansa; linia orizontală = șansa (r. 1108–1146) |
| `curbe_<eticheta>_<dataset>_<model>_lr<lr0>` (figură) | `val_acc` brut, medie pe seed-uri pe epoci (axa x de la 1), bandă ± std, o figură per lr0 (r. 1149–1174) |

- Fiecare CSV are coloana `val_este_test`; legendele `.tex` repetă regula de divergență, regula de selecție și regula Holm acolo unde se aplică.
- **Tabelele `.tex` au 3 zecimale** (`float_format="%.3f"`, r. 1198); CSV-urile au precizie completă. Dacă două metode diferă sub 0.0005, comparația se face pe CSV, nu pe `.tex`.
- Variantele (de ex. `aimd_sigur`) au în figuri culoarea părintelui, linie `-.` și marker romb (`_stil`, r. 1075–1086).

## 10. Corectitudinea comparației (ce trebuie să fie adevărat ca rezultatele să fie corecte; `analyze.py` NU poate verifica)

- **Plafoanele nu sunt egale (D8, `decizii.md:171–185`; decis de P4, încă de anunțat echipei, `decizii.md:21`):** OneCycle are `max_lr` = `lr_sigur` (CIFAR-10 0.1, tweet/imdb 0.2), iar schedulerele TCP `lr_max` = 1.0 (`src/schedulers/congestion.py:16`), peste limita de instabilitate pe CIFAR-10 (~0.17, `decizii.md:167`) și peste minimul loss-ului netezit pe sentiment (0.40 tweet, 0.60 imdb, `decizii.md:116`), unde detectorul dă deja alarme de la ~0.23–0.25 (`decizii.md:138–139`; P4 scrie „instabilitatea începe pe la ~1, treptat”, `decizii.md:109`, și „detectorul vede limita la ~0.3–0.5”, `decizii.md:183`). Comparația principală **nu** e la plafoane egale.
- **Comparația la plafoane egale** = ablația „AIMD cu `lr_max` = `lr_sigur`” (E1 și E4, `P3_pipeline_baseline.md:27`), raportată ca **rând propriu lângă AIMD** în toate tabelele, testată în familia separată (§8).
- Toate deciziile (selecția lr0, ținta TTA, divergența) se iau pe **split-ul fix de validare** (CIFAR-10: 5.000 de imagini scoase din train, `split_seed=12345`, `docs/date.md`, D4; tweet și imdb: split-ul train/val/test fix din `docs/date.md`). Testul se folosește **doar** pentru numerele finale.
- **Același buget de reglare** a hiperparametrilor pentru fiecare metodă (`P1_literatura_evaluare.md`, Sarcina 4, r. 131; `P4_schedulere_congestie.md:59`).
- **NEVERIFICAT:** reglarea MIMD/AIAD cu buget egal pe digits (`PLAN.md`, calendarul Vin 4 – Dum 6 dec; `P4_schedulere_congestie.md:51–62`) nu e încă făcută (nebifată, `P4_schedulere_congestie.md:184`; `progres_P4.md:52`, „Data viitoare”). Dacă se face pe split-ul folosit și la evaluare, metodele TCP primesc buget de reglare în plus → trebuie spus în raport (revizia statistică locală din 5 dec (fișier necomis), S8).
- Pe CIFAR: `--epoci N` mereu, același număr planificat de epoci pentru toate metodele (altfel mediile TTA cenzurate nu sunt comparabile).
- **NEVERIFICAT:** `train.py` trebuie să logheze lr-ul după `on_batch_end` (ca `experiment_digits.py`), altfel `lr_mediu_congestie` (M6) trebuie schimbat.

## 11. Limite cunoscute ale implementării (comportament actual, documentat, nereparat)

1. **R1 (rezolvat, decizia lui Alin, 6 dec 2026):** validatorul cere ca prima epocă a fiecărei rulări să fie 0 (§2, regula 7). Rămâne aici doar ca istoric.
2. **R2 (acceptat așa):** o metodă cu zero epoci complete și fără `--epoci` ar primi TTA cenzurat la 1; acum F2 oprește programul dacă există o oprire D7 sau dacă maximele de epoci diferă între metode (§3); rămâne cazul R2-2 (toate metodele tăiate la fel).
3. Aria sub curbă (M3) folosește `val_acc` brut pentru rulările divergente care au terminat toate epocile, spre deosebire de M1/M2.
4. Wilcoxon cu legături și foarte puține diferențe nenule dă un p „approx” fără sens statistic, care de la 4 diferențe nenule poate ieși sub 0.05 (4 diferențe egale: p = 0.046; 5: p = 0.025), deși p exact minim e 0.125, respectiv 0.0625; recomandarea reviewer-ului: la sub 6 diferențe nenule, raportare „nu se poate testa” (S9). Neimplementat.
5. `--epoci` nu se poate da per set de date (R2-1) → un folder per experiment (E1–E5).
6. Cu `--referinta` setat pe o variantă (de ex. `aimd_sigur`), perechea `aimd` vs `aimd_sigur` apare în ambele familii Holm (R2-3). Nu se folosește așa.
7. Pe digits (sanity check): `val_acc` e calculat pe test (`src/experiment_digits.py:151`), split-ul se schimbă cu seed-ul (`:56`), iar aceleași rulări diferă între mașini (cauză neconfirmată; raportul local de validare a grilei toy (necomis)). Numerele digits nu susțin afirmațiile principale.

## 12. Decizii

**Luate de P1 (10 dec 2026):**
1. Testul principal: **Wilcoxon signed-rank** (exact la ≤ 50 de diferențe nenule fără legături, altfel aproximare normală, marcată); t-test pereche secundar.
2. Referința pentru afirmația principală: **`cosine`**, fixată înainte de rezultate.
3. Rulările tăiate **rămân**, evaluate la ultima epocă completă, numărate (`n_incomplete`). Tăiată + divergentă doar pe acuratețe → nu se completează, se re-rulează (`taiata_divergenta_reluare`).
4. Aria sub curbă **doar pe epocile complete**; rulările oprite D7 primesc șansa pe fiecare epocă planificată lipsă (arie și TTA); orice rulare divergentă = „neatinsă” la TTA.
5. Cele patru valori implicite din `analyze.py:78–84` sunt confirmate: `COMPLETARE_SANSA = "d7"`, `EPOCI_OBLIGATORII = True`, `TTA_DIVERGENT_NEATINS = True`, `FAMILIE_FARA_VARIANTE = True`.
6. Ablația se testează și direct față de OneCycle (rând în plus în familia ablațiilor) – de implementat.
7. Holm se citează prin Demšar 2006; problemele minore R2-1…R2-5 se amână până la primele CSV-uri reale.

**Încă deschise:**
1. (echipă) Grila CIFAR: planul E1/E2 sau grila completă din `configs/grila_midterm.yaml` (P3); recomandarea P1: grila completă, dacă timpul măsurat pe GPU permite.
2. (echipă) Coloana `test_acc` în formatul din `PLAN.md` §3. Fără ea, toate numerele finale sunt pe validare.
3. (echipă) Aprobarea D7 și a reprezentării ei în CSV (§2); numele final al ablației (`aimd_sigur` e provizoriu).
4. (P3) `train.py` loghează lr după `on_batch_end` (M6).
5. (P1, după primele CSV-uri reale) `--epoci` per set de date (R2-1) sau rămâne regula „un folder per experiment”.
