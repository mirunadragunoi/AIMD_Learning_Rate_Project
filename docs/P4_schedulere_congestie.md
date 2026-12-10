# P4 – Schedulere inspirate din congestion control

**Persoana:** `<nume>`
**Rol pe scurt:** implementezi și înțelegi schedulerele „de rețea” (AIMD, Reno, CUBIC etc.), alegi parametrii lor, explici în raport și la prezentare de unde vine fiecare și de ce se comportă cum se comportă.

Ești „proprietarul” ideii centrale a proiectului. Ceilalți construiesc în jurul ei: P2 aduce datele, P3 bucla de antrenare și baseline-urile, P1 literatura și evaluarea.

---

## 1. Ce e deja făcut ✅

| Fișier | Ce conține | Stare |
|---|---|---|
| `src/schedulers/congestion.py` | clasa de bază `SchedulerCongestie` + AIMD, MIMD, AIAD, Reno (cu opțiune Tahoe), CUBIC + `make_scheduler()` | gata, comentat |
| `teste/test_congestion.py` | 9 teste pe loss-uri false (spike, NaN, cooldown, warmup, limite, Reno, CUBIC) | toate trec |
| `src/experiment_digits.py` | experiment de jucărie: MLP pe sklearn digits, traiectorii LR + sensibilitate la lr0 | rulează (~1 min, CPU) |
| `rezultate/toy/` | CSV-uri în formatul comun + `traiectorii.png`, `sensibilitate.png` | generate |

**Ce am aflat deja din experimentul de jucărie** (asta intră în raport, la rezultate preliminare):

- AIMD produce fierăstrăul clasic: ~22 de congestii în 30 de epoci; LR-ul se stabilizează între ~0.1 și ~0.2.
- **AIMD e aproape insensibil la lr0**: ~0.98 acuratețe de la lr0 = 1e-4 până la 1e-1, ~0.93 la lr0 = 1. LR constant: 0.49 la 1e-4 și se prăbușește la lr0 = 1. Asta e ipoteza principală a proiectului.
- Reno și CUBIC se comportă asemănător cu AIMD.
- **MIMD și AIAD cedează** (~0.1–0.2 acuratețe). Cauze:
  - parametrii aleși (MIMD: +2%/pas e prea agresiv; AIAD: scăderea fixă de 0.05 e prea mică față de un LR care ajunge la 1);
  - **o problemă reală a detectorului:** după ce rețeaua „moare”, loss-ul rămâne blocat sus (~2.3), EMA-ul se adaptează la noua valoare și nu mai vede congestie → LR-ul urcă liniștit la plafon.

**Interfața comună** (din `PLAN.md`) – nu se schimbă fără discuție cu P3 și P1:
`on_batch_end(loss)`, `on_epoch_end(val_loss)`, `get_lr()`, `congestion_event()`, `make_scheduler(name, optimizer, lr0, **kw)`.
Parametrii constructorilor (`alpha`, `beta`, `thr`, `cooldown`...) rămân în engleză, pentru că îi folosesc și alte fișiere.

---

## 2. Dependențe și ordine

```
Tu (P4) ──make_scheduler()──► P3 (train.py)        ✅ deja livrat, P3 nu e blocat de tine
Tu (P4) ◄──train.py pe CIFAR── P3                   până atunci lucrezi pe digits
Tu (P4) ──lr_max, alpha pentru CIFAR──► P3 (configs) trebuie până pe Lun 7 dec
Tu (P4) ──figuri LR + secțiunea Metode──► P1 (raport)
```

- **Nu ești blocat de nimeni** până pe Lun 7 dec: tot ce ai de făcut în săptămâna asta merge pe `experiment_digits.py`.
- **P3 are nevoie de la tine**, până pe Lun 7 dec, de valorile `lr_max` și `alpha` pentru CIFAR (vezi sarcina 3). Fără ele, prima rulare pe CIFAR se face cu valori ghicite.
- **De la Lun 7 dec** depinzi de `train.py` al lui P3 pentru rulările reale.

---

## 3. Sarcini până la mid-term (în ordinea recomandată)

### Sarcina 1 – Reglarea corectă a MIMD și AIAD (Vin 4 – Sâm 5 dec)

**De ce:** acum comparația e nedreaptă. AIMD are parametri buni, MIMD/AIAD au parametri proști. Un profesor va observa imediat.

**Cum:**
1. În `experiment_digits.py`, în `METODE`, încearcă câteva valori:
   - MIMD: `gamma` ∈ {1.001, 1.002, 1.005}
   - AIAD: `delta` ∈ {0.1, 0.2, 0.5}
2. **Regulă de corectitudine:** fiecare metodă primește **același număr de încercări** (de ex. 3 configurații). Dacă încerci 3 valori la MIMD, încearcă 3 și la AIMD (`alpha` ∈ {1e-3, 2e-3, 5e-3}).
3. Notează rezultatele într-un tabel în `docs/decizii.md` (configurație → acuratețe → nr. congestii → a explodat da/nu).

**Gata când:** fiecare metodă are o configurație aleasă, cu motivare scrisă. Dacă MIMD/AIAD tot nu merg cu nicio valoare, **e un rezultat valid** – îl raportezi și îl legi de Chiu & Jain (1989), care arată că doar AIMD converge spre echilibru.

### Sarcina 2 – Sunt congestiile reale sau doar zgomot? (Sâm 5 – Dum 6 dec)

**De ce:** loss-ul pe un batch de 32 de exemple e foarte zgomotos. Dacă detectorul reacționează la zgomot, AIMD nu e „congestion control”, ci doar un fierăstrău aproape periodic. Trebuie să știm asta înainte de CIFAR.

**Analogia din rețele (bună pentru raport):** în rețelele wireless se pierd pachete din cauza interferențelor, nu a congestiei, iar TCP-ul clasic le interpretează greșit și scade viteza degeaba. Zgomotul dintre batch-uri e exact echivalentul acestor „pierderi false”.

**Cum:**
1. Fă un script mic `src/analiza_alarme.py` care:
   - rulează antrenarea cu **LR constant** (nu se schimbă nimic în funcție de detector);
   - pe loss-urile obținute, calculează EMA-ul și numără de câte ori `loss > EMA * (1 + thr)` – adică de câte ori **ar fi** declanșat detectorul;
   - repetă pentru `thr` ∈ {0.1, 0.15, 0.25, 0.5} și `ema` ∈ {0.9, 0.98, 0.99}.
2. Rezultatul: un tabel „rata de alarme false” (procent din pași) pentru fiecare combinație.
3. Compară cu numărul de congestii din rularea AIMD. Dacă rata la LR constant e similară, detectorul vede în mare parte zgomot.

**Gata când:** ai tabelul și o recomandare de `thr`/`ema` pentru CIFAR, scrisă în `docs/decizii.md`.

### Sarcina 3 – Parametri care se transferă între seturi de date (Dum 6 – Lun 7 dec)

**Problema:** `alpha = 2e-3` înseamnă „+0.002 pe pas”. Pe digits sunt ~45 de pași pe epocă; pe CIFAR cu batch 128 sunt ~350. Același `alpha` ar urca LR-ul de 8 ori mai repede pe epocă.

**Cum:**
1. Exprimă `alpha` „pe epocă” în config și convertește-l: `alpha_pas = alpha_epoca / pasi_pe_epoca`. La fel `cooldown` și `K` (CUBIC): în fracțiuni de epocă.
   - Variantă simplă: o funcție `parametri_pe_pas(params, pasi_pe_epoca)` în `congestion.py`, apelată de P3 în `train.py`.
2. **Alegerea lui `lr_max` – LR range test** (Smith 2017):
   - pornești cu LR foarte mic (1e-6) și îl crești exponențial la fiecare pas, timp de ~1 epocă, până la 10;
   - desenezi loss-ul în funcție de LR (axă log);
   - `lr_max` = LR-ul puțin înainte de punctul unde loss-ul începe să explodeze.
   - Faci asta o dată pe CIFAR (SmallCNN) și o dată pe sentiment (MLP). Script: `src/lr_range_test.py`.
   - **Important pentru corectitudine:** același `lr_max` îl folosește și P3 ca `max_lr` la OneCycle. Așa nicio metodă nu are un avantaj de plafon.
3. Trimite lui P3 valorile: `lr_max`, `alpha_epoca`, `beta`, `thr`, `ema`, `cooldown` pentru CIFAR și pentru sentiment.

**Gata când:** P3 are valorile în `configs/` și graficul range test-ului e salvat în `rezultate/`.

### Sarcina 4 – Integrarea cu `train.py` (Lun 7 – Mar 8 dec, împreună cu P3)

1. Verificați împreună că în `train.py`:
   - `sched.on_batch_end(loss.item())` se apelează **după** `opt.step()`;
   - `sched.on_epoch_end(val_loss)` se apelează după evaluarea pe **validare** (nu pe test);
   - LR-ul logat e `sched.get_lr()`, iar coloana `congestion` e `sched.congestion_event()`.
2. Prima rulare reală: CIFAR, SmallCNN, LR constant vs AIMD, 10 epoci, 1 seed.
3. Uită-te la traiectoria LR-ului: arată ca pe digits? Câte congestii pe epocă?

**Gata când:** există două CSV-uri reale de la CIFAR, citibile de `analyze.py` al lui P1.

### Sarcina 5 – TCP Vegas (Mar 8 – Joi 10 dec)

**Ideea din rețele:** Vegas nu așteaptă pierderea unui pachet. Compară viteza **așteptată** cu viteza **reală** și reacționează **înainte** de congestie: dacă diferența e mică → crește; dacă e mare → scade puțin; altfel → păstrează.

**Analogia pentru LR:** în loc de „spike în loss”, uită-te la **cât de repede scade loss-ul**:
- calculezi îmbunătățirea relativă a EMA-ului pe ultimii N pași: `progres = (EMA_acum_N_pasi - EMA_acum) / EMA_acum_N_pasi`;
- `progres > prag_sus` → LR crește aditiv (învățăm bine, putem accelera);
- `progres < prag_jos` (stagnare sau creștere) → LR scade aditiv sau puțin multiplicativ;
- între praguri → LR rămâne la fel.

**Cum:**
1. Clasa `Vegas(SchedulerCongestie)` în `congestion.py`. Are 3 stări (crește / păstrează / scade), deci rescrie `on_batch_end`, dar **păstrează** tratarea NaN ca congestie.
2. Ține ultimele N valori EMA într-un `collections.deque(maxlen=N)`.
3. Adaug-o în `SCHEDULERE` ca `"vegas"`.
4. 2–3 teste noi în `teste/test_congestion.py`: loss care scade constant → LR crește; loss plat → LR scade; NaN → congestie.
5. Rulează pe digits și adaug-o în graficul de traiectorii.

**Gata când:** testele trec și Vegas apare în `traiectorii.png`.

### Sarcina 6 – `docs/metode.md` (pe parcurs, final până pe Joi 10 dec)

Pentru fiecare scheduler:
- formula de creștere și de scădere (aceleași ca în cod);
- parametrii și valorile alese, cu motivarea (din `docs/decizii.md`);
- mecanismul TCP din care vine și anul (AIMD/Jacobson 1988, Chiu & Jain 1989, Reno, Tahoe, CUBIC 2008, Vegas 1994–95);
- ce înseamnă în antrenare (de ex. slow start ≈ warmup).

Din fișierul ăsta scrii apoi secțiunea „Metode” din Overleaf. **Scrie-l cu cuvintele tale.**

### Sarcina 7 – Rularea experimentelor (Mar 8 – Dum 13 dec)

P3 împarte grila de experimente în 4 bucăți (`--shard`). Tu rulezi bucata ta pe contul tău de Colab/Kaggle și urci CSV-urile pe Drive. Vezi `P3_pipeline_baseline.md`.

### Sarcina 8 – Figurile tale pentru raport (Lun 14 – Mar 15 dec)

1. **Traiectoriile LR pe CIFAR:** AIMD, Reno, CUBIC (și Vegas) față de cosine și OneCycle, pe același grafic sau pe rânduri, cu punctele de congestie marcate.
2. **Distribuția congestiilor în timp:** câte congestii pe epocă (histogramă). Apar mai ales la început? Uniform?
3. **(opțional)** LR-ul mediu la care apar congestiile – arată „unde e plafonul real” pe care îl găsește AIMD.

P1 face figurile comparative (tabele, sensibilitate); tu le faci pe cele despre comportamentul schedulerelor.

---

## 4. Ce scrii în Overleaf

| Secțiune | Ce conține | Lungime orientativă |
|---|---|---|
| **Metode – semnalul de congestie** | ce considerăm congestie (EMA + prag, NaN), cooldown, warmup, limitele lr_min/lr_max; de ce am ales așa | ~0.5 pagini |
| **Metode – schedulerele** | câte un paragraf + formula pentru AIMD, MIMD, AIAD, Reno, CUBIC, Vegas; legătura cu TCP; un tabel cu parametrii aleși | ~1 pagină |
| **Rezultate – comportamentul schedulerelor** | figurile din sarcina 8 + 1–2 paragrafe de interpretare | ~0.5 pagini |
| **Probleme și blocaje** (împreună cu ceilalți) | alarme false din zgomot, problema „rețelei moarte” pe care EMA-ul nu o vede, transferul parametrilor între seturi de date | câteva bullet-uri |

Profesorii au cerut explicit să nu folosim LLM-uri pentru text. Ce scrii în Overleaf scrii tu, din notițele tale din `docs/metode.md` și `docs/decizii.md`.

## 5. Ce prezinți la mid-term (propunere)

- **Slide „Analogia TCP”:** fereastra de congestie ↔ LR, pachet pierdut ↔ spike/NaN, fierăstrăul AIMD.
- **Slide „Schedulerele noastre”:** tabel cu cele 5–6 variante, formula pe scurt.
- **Slide „Cum arată în practică”:** `traiectorii.png` (CIFAR, dacă e gata; altfel digits).
- **(împreună cu P1) Slide „Sensibilitate la lr0”.**

## 6. Capcane de evitat

- **Nu schimba numele interfeței** (`on_batch_end` etc.) – strici codul lui P3 și analiza lui P1.
- **Rulează testele** (`python teste/test_congestion.py`) după fiecare modificare în `congestion.py`.
- **Notează orice decizie** (valoare aleasă, variantă abandonată) în `docs/decizii.md`, cu data. La raport n-o să-ți mai amintești de ce ai ales `thr = 0.15`.
- **Nu regla parametrii pe setul de test.** Alegerile se fac pe validare; testul se folosește doar pentru numerele finale.

## 7. Checklist

- [x] `congestion.py`: AIMD, MIMD, AIAD, Reno/Tahoe, CUBIC
- [x] teste unitare (9 inițial, 13 acum)
- [x] experiment pe digits + grafice
- [x] numele parametrilor din interfață: `on_batch_end(loss)`, `on_epoch_end(val_loss)` (8 dec)
- [x] NaN/inf trece peste cooldown + test (8 dec; D6, de confirmat cu echipa)
- [x] `docs/decizii.md` creat (D1–D8)
- [ ] MIMD/AIAD reglate cu buget egal de încercări → `docs/decizii.md`
- [ ] analiza alarmelor false → recomandare `thr`/`ema`
- [x] parametri „pe epocă” (`parametri_pe_pas()` + 3 teste) + LR range test (`src/lr_range_test.py`; CIFAR-10, tweet, imdb) → valori pentru P3 (10 dec)
- [x] decizia D8: `lr_sigur`, `lr0*`, `alpha_epoca`, plafon 1.0 pentru TCP / `lr_sigur` pentru OneCycle; simularea detectorului pe range test (10 dec)
- [ ] valorile D8 trimise lui P3: scrise în `P3_pipeline_baseline.md` („Actualizare de la P4”); **de trimis / de confirmat că le-a primit**
- [ ] integrare cu `train.py`, prima rulare CIFAR (constant vs AIMD)
- [ ] Vegas + teste
- [ ] `docs/metode.md`
- [ ] bucata ta de experimente rulată, CSV-uri pe Drive
- [ ] figurile de traiectorii și congestii pe CIFAR
- [ ] secțiunile tale din Overleaf
- [ ] slide-urile tale
