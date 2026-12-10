# Progres P3 – pipeline baseline

## Scope

Implementarea urmeaza `P3_pipeline_baseline.md`. `DUPA_MIDTERM.md` este consultat doar pentru a exclude explicit experimentele si extinderile de dupa prezentare. In proiect exista `P3_pipeline_baseline.md`; nu exista o varianta separata `p3_pipeline_nbaseline.md`.

## Livrat in repository

- `src/models.py`: SmallCNN, ResNet-18 adaptat la 32×32 si MLP pentru embedding-urile MiniLM.
- `src/train.py`: antrenare CIFAR-10/sentiment, seed-uri, GPU/CPU, validare separata si CSV cu schema agreata in `PLAN.md`.
- `src/schedulers/baseline.py` si `src/schedulers/__init__.py`: constant, step, cosine, OneCycle si ReduceLROnPlateau prin interfata comuna, impreuna cu schedulerele P4 existente.
- `src/run_grid.py` si `configs/grila_midterm.yaml`: extindere determinista a grilei, sharding, reluare prin sarirea CSV-urilor complete si output configurabil.
- `notebooks/colab_runner.ipynb`: instalare, copiere embedding-uri din Drive si rulare shard cu rezultate scrise direct in Drive.
- `src/lr_range_test.py`: foloseste modelele comune din `src/models.py`, nu copii temporare ale acestora.
- `teste/test_baseline.py`, `teste/test_models.py`, `teste/test_train.py`, `teste/test_run_grid.py`: teste pe schedulere, formele modelelor, contractul CSV si reluarea grilei.

## Inca necesar inainte de rezultatele finale

- P4 nu a ales inca `lr_max` final pentru CIFAR-10/sentiment si nici toti parametrii de experiment. YAML-ul foloseste valori initiale; `lr_max: 1.0` este doar valoarea implicita existenta in scheduler, nu o recomandare finala. Actualizati `configs/grila_midterm.yaml` dupa deciziile din `docs/decizii.md`.
- Pe GPU rezultatele pot varia putin chiar cu acelasi seed, conform deciziei din `docs/PLAN.md`.
- Datele CIFAR-10 se descarca la prima rulare. Embedding-urile tweet/IMDB nu sunt incluse in repository (sunt ignorate de Git); copiati-le in `date/embeddings/` sau in folderul Drive setat in notebook.
- Notebook-ul asteapta ca `REPO_URL` sa fie completat cu URL-ul HTTPS al repository-ului.
- Rularile reale CIFAR-10/sentiment si masurarea timpului pe GPU trebuie executate in Colab/Kaggle; nu sunt rezultate validate de testele unitare.
- Validarea end-to-end cu `analyze.py` asteapta componenta P1; acest script nu exista in repository inca.
- Configuratia extinde grila D5 la 450 de combinatii (3 seturi × 10 metode × 3 seed-uri × 5 valori `lr0`). Masurati mai intai timpul pe epoca pe GPU si reduceti grila/epocile daca bugetul Colab nu ajunge.
- Oprirea la primul NaN si marcarea divergenței nu sunt implementate: D7 din `docs/decizii.md` este inca o propunere si ar cere o schema CSV noua, neaprobata.
- ResNet-18 este implementat si testat ca arhitectura, dar nu este inclus in grila implicita: documentul `DUPA_MIDTERM.md` rezerva extinderea ResNet-18 pentru etapa ulterioara.

## Verificare locala

Din radacina proiectului:

```powershell
python -m pytest teste/
python -m src.train --dataset cifar10 --model smallcnn --method constant --lr0 0.01 --seed 0 --epochs 5
```

Prima comanda verifica modelele, baseline-urile, bucla pe date sintetice si validarea CSV-urilor. A doua descarca CIFAR-10 daca lipseste si trebuie sa creeze `rezultate/cifar10/constant_lr0.01_s0.csv`. Fisierul trebuie sa aiba exact coloanele `method,dataset,model,seed,lr0,step,epoch,lr,train_loss,val_loss,val_acc,congestion`, cate un `val_loss`/`val_acc` doar pe ultimul batch al fiecarei epoci si valori finite de validare.

Pentru grila de pe Colab, impartiti shard-urile astfel:

```text
python -m src.run_grid --config configs/grila_midterm.yaml --shard 0 --num-shards 4
python -m src.run_grid --config configs/grila_midterm.yaml --shard 1 --num-shards 4
python -m src.run_grid --config configs/grila_midterm.yaml --shard 2 --num-shards 4
python -m src.run_grid --config configs/grila_midterm.yaml --shard 3 --num-shards 4
```

Un CSV e considerat complet doar daca are schema asteptata, pasii consecutivi, toate epocile si markerii de validare la finalul fiecarei epoci. Relansarea grilei trebuie sa afiseze `SKIP complet` pentru aceste fisiere.
