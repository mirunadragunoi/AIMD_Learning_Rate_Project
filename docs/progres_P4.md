# Progres P4 – notă de predare între sesiuni

Notă internă (nu intră în raport). Ultima actualizare: 10 dec.

## Gata

| Sarcină | Ce | Fișiere | Commit |
|---|---|---|---|
| A1 | dependențe lipsă: torchvision, pandas, datasets, transformers, sentence-transformers, pyyaml | `requirements.txt` | 7831da6 |
| A2 | jurnal de decizii: D1–D5 din PLAN.md (aprobat), D6–D7 propuneri P4 | `docs/decizii.md` | 27d2d0c |
| B1 | `on_batch_end(self, loss)`, `LRConstant.on_epoch_end(self, val_loss)` | `src/schedulers/congestion.py`, `src/experiment_digits.py` | 99aa867 |
| B2 | NaN/inf scade LR-ul și în cooldown, cooldown-ul repornește; test `test_nan_in_cooldown_scade_iar` | `congestion.py`, `teste/test_congestion.py`, `docs/decizii.md` | b644c8d |
| B3 | `parametri_pe_pas(params, pasi_pe_epoca)`: `alpha_epoca` → /pași; `cooldown_epoca`, `warmup_epoca`, `K_epoca` → ×pași, min 1; 3 teste | `congestion.py`, `teste/test_congestion.py` | b644c8d |
| B4 (cod) | `lr_range_test.py`: funcția generică, 2 candidați, modele temporare MLP/SmallCNN, CSV + PNG; argument `--nr_pasi` | `src/lr_range_test.py` | 3c99f23, 6336737 |
| B4 (sentiment) | range test pe tweet și imdb, cu o epocă și cu 1000 de pași | `rezultate/lr_range/` (tweet, imdb: 4 CSV + 4 PNG), `docs/decizii.md` | afc32e1 |
| B4 (CIFAR-10) | range test pe Colab (batch 128, 1000 de pași, oprit la pasul 762); puncte din CSV + simularea detectorului | `rezultate/lr_range/cifar10_s0_p1000.*`, `docs/decizii.md` | e564210 |
| B4 (documentație echipă) | secțiunea „Actualizare de la P4 (10 dec)” în P1, P2, P3, OVERLEAF_SCHITA, DUPA_MIDTERM; checklist-ul din P4 bifat | `docs/*.md` | commit-urile din 10 dec |
| B5 | alarme false la LR constant: digits (lr 0.01), tweet și imdb (lr 0.05 și 0.2), 3 seed-uri; grilă thr × ema, fără cooldown și cu cooldown 50; tabele + grafic; comparație cu AIMD pe digits și cu range test-ul | `src/analiza_alarme.py`, `rezultate/alarme/` (CSV, PNG, PDF), `docs/decizii.md`, `.gitignore` (`rezultate/alarme/rulari/`) | 74a8091, cf99e7a |
| Detector v2 | în `SchedulerCongestie`: `detector` (relativ / zscore), `k`, `confirmari`; implicitele păstrează exact v1 (verificat pe teste, pe `rezultate/toy/` și pe B5); 4 teste noi; comparație v1 vs v2 pe 36 de configurații, fără antrenări noi; 4 configurații trec ambele criterii (toate zscore) | `src/schedulers/congestion.py`, `teste/test_congestion.py`, `src/compara_detectoare.py`, `rezultate/detectoare/`, `docs/decizii.md` | commit-urile din 10 dec |
| D9 + verificare | D9 decis (zscore, k 3, confirmari 2, ema 0.98, cooldown 50); `experiment_digits.py --detector v2` (implicit v1, neschimbat) → `rezultate/toy_v2/` + sensibilitatea v1 recalculată; `verificare_aimd_sentiment.py` (AIMD + D9 pe tweet / imdb, plafon 1.0 și 0.2); bullet D9 în `P3_pipeline_baseline.md` | `src/experiment_digits.py`, `src/verificare_aimd_sentiment.py`, `rezultate/toy_v2/`, `rezultate/verificare_sentiment/rezumat.csv`, `.gitignore`, `docs/decizii.md`, `docs/P3_pipeline_baseline.md` | următorul commit |
| B4 (decizii) | D8: `lr_sigur` / `lr0*` (CIFAR 0.1 / 0.03; tweet, imdb 0.2 / 0.05), OneCycle `max_lr` = `lr_sigur`, plafon TCP 1.0, `alpha_epoca` = 0.1 CIFAR / 0.2 sentiment; regula de plafon din PLAN.md schimbată | `docs/decizii.md`, `docs/PLAN.md` | e564210 + următorul commit |

Teste: `python teste/test_congestion.py` → 17 teste trecute.
`.venv`: instalat `torchvision 0.29.2+cpu` (torch rămâne 2.15.0+cpu); `python -c "import src.data"` merge.
Embedding-uri: în `date/embeddings/` (link Drive: https://drive.google.com/file/d/11lSYDL_iS1IpiHrkth8vjyIaKX-3zaZY/view). Dimensiuni train / val / test: tweet 24.058 / 2.674 / 3.432 (376 pași/epocă la batch 64), imdb 22.413 / 2.491 / 24.678 (351 pași/epocă).

**B4 e complet** (sentiment + CIFAR-10 + decizia D8).

## Fapte de reținut din B4, B5 și detectorul v2

- Cu netezire 0.98 și puțini pași, candidații ies deplasați spre LR mai mare (digits, tweet, imdb). Pe sentiment, la 1000 de pași candidații sunt de 2–6 ori mai mici decât la o epocă.
- Pe sentiment, nicio rulare nu a atins oprirea la 4 × minim; toate au mers până la LR = 10.
- Pe CIFAR-10, detectorul v1 (EMA 0.98, thr 0.15, warmup 20, fără cooldown) simulat pe loss-ul brut: 0 alarme înainte de minim; prima alarmă la pasul 746 (LR 0.169), cu 15 pași înaintea saltului brusc de la pasul 761 (LR 0.215).
- Pe sentiment (1000 de pași), același detector: 0 alarme sub LR 0.23; prima alarmă la LR 0.253 (tweet) și 0.233 (imdb), înainte de minimul netezit (2, respectiv 7 alarme înainte de minim); între LR 0.3 și 2, alarme la ~23% din pași (tweet 22.9%, imdb 23.7%). Tabelul complet e în `decizii.md`.
- B5, la LR constant cu `thr` 0.15, `ema` 0.98 (D2) și cooldown 50: scăderile false sunt la 78% (digits), 84–85% (tweet) și 89–92% (imdb) din maximul permis de cooldown. Pe digits, AIMD din `rezultate/toy/` are 0.73 congestii pe epocă, iar zgomotul singur dă 0.69. Alarmele false sunt rare în prima epocă și cresc după (digits: de la 0% la 27.6% din pași).

- Detector v2 (cooldown 50): 4 din 36 configurații trec ambele criterii, toate zscore (k 2 sau 3, confirmari 2 sau 3): 0–0.03 scăderi false pe epocă, alarmă pe CIFAR la LR 0.174–0.177 cu 12–13 pași înainte de explozie. Pe range test-urile de sentiment, niciuna nu semnalează sub LR 1.0 (prima scădere la LR ≥ 1.589 pe tweet; pe imdb, 7.242 sau deloc).

- Verificarea D9: pe digits (lr0 0.01) toate metodele TCP cu D9 ajung la 0.100 acuratețe, cu 1–2 congestii în 30 de epoci și 56–78% din pași la plafonul 1.0 (v1: AIMD 0.972, 22 de congestii). Pe sentiment, AIMD + D9 cu plafon 1.0: tweet 0.519, imdb 0.579 (LR constant: 0.665–0.683, 0.800–0.812); cu plafon 0.2: 0.663, 0.802. D6 nu a schimbat sensibilitatea v1 (0 pași NaN/inf).

## Decizii care așteaptă răspuns

| Ce | De la cine | Unde |
|---|---|---|
| D9 după verificare: pe digits toate metodele TCP cu D9 ajung la 0.100 acuratețe; pe sentiment AIMD cu D9 și plafon 1.0 pierde 0.13–0.16 față de LR constant (`decizii.md`, „Verificarea D9 cu rulări reale”); motivarea D9 și ce urmează | P4 | `docs/decizii.md` |
| link Drive pentru rulările brute de la verificarea pe sentiment (`rezultate/verificare_sentiment/tweet/` și `imdb/`, 5.7 MB) | P4 urcă | `docs/decizii.md`, „Verificarea D9” |
| D9 anunțat lui P3 (bullet în `P3_pipeline_baseline.md`); de actualizat dacă D9 se schimbă după verificare | P4 → P3 | `docs/P3_pipeline_baseline.md` |
| D8 – de anunțat echipei (mai ales P3: `max_lr` la OneCycle, plafon 1.0 pentru TCP, `alpha_epoca` 0.1 / 0.2 în `configs/`); scris în secțiunile „Actualizare de la P4” | echipa | `docs/decizii.md`, `docs/PLAN.md` |
| D6 – NaN trece peste cooldown (deja implementat; se revine dacă nu e aprobat) | echipa | `docs/decizii.md` |
| D7 – oprire la primul NaN în `train.py` + cum se marchează divergența în CSV (D8 se bazează pe ea) | P3, P1 | `docs/decizii.md` |
| motivările pentru D6, D7 | P4 | `docs/decizii.md` |
| batch fixat la 128 CIFAR, 64 sentiment (implicitele din `data.py`); `lr_sigur` e valabil doar pentru ele | P3 | `docs/decizii.md`, „În așteptare” |
| propunere: `SmallCNNTemporar` din `lr_range_test.py` devine `SmallCNN` în `models.py` | P3 | `docs/decizii.md`, „În așteptare” |
| `pyyaml` rămâne în requirements doar dacă P3 alege YAML pentru `configs/` | P3 | `requirements.txt` |

Probleme găsite la colegi (raportate, nereparate):
- P2: validarea din `notebooks/eda_cifar.ipynb` (`random_split`, ultimele 5.000) ≠ validarea din `src/data.py` (primele 5.000); 0 imagini comune → media/std din `data.py` includ validarea reală.
- P2: `get_embedding_loaders` are seed de amestecare fix (12345) dacă nu i se dă seed-ul rulării (`lr_range_test.py` îl dă).

## Data viitoare

1. Decizia după verificarea D9 (P4): rezultatele sunt în `decizii.md`, „Verificarea D9 cu rulări reale”.
2. **B6** – `src/reglare_digits.py` (buget egal, alegere pe validare; METODE nu se schimbă fără confirmare).
3. **B7** – Vegas în `congestion.py` + 3 teste + rulare digits (regenerează `rezultate/toy/`).
4. **B8** – `src/figuri_schedulere.py`.

Când apare `src/models.py` (P3): se șterg `MLPTemporar` și `SmallCNNTemporar` din `lr_range_test.py`; dacă SmallCNN-ul lui P3 diferă de cel temporar, range test-ul pe CIFAR se repetă.
