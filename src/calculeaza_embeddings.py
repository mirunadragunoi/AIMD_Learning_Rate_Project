import argparse
import json
import os
from datetime import datetime

import numpy as np
import torch
from datasets import load_dataset
from sentence_transformers import SentenceTransformer
from sklearn.model_selection import train_test_split

DATASETS_CONFIG = {
    "tweet_sentiment_extraction": {
        "hf_name": "mteb/tweet_sentiment_extraction",
        "num_classes": 3,
        "val_ratio": 0.1, #procentul extras din train pentru setul de validare (10%)
    },
    "imdb": {
        "hf_name": "mteb/imdb",
        "num_classes": 2,
        "val_ratio": 0.1,
    },
}

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# seed fix pentru ca impartirea train/val sa fie identica la fiecare rulare
SPLIT_SEED = 12345


def proceseaza_dataset(nume: str, model: SentenceTransformer, output_dir: str, batch_size: int):
    """
    descarca un set de date MTEB, calculeaza embedding-urile pentru train si test,
    extrage setul de validare din train si salveaza fisierele .npy + info.json
    """
    cfg = DATASETS_CONFIG[nume]
    print(f"\n{'='*60}")
    print(f"Procesare dataset: {nume} ({cfg['hf_name']})")
    print(f"{'='*60}")

    # 1. descarcam dataset-ul de pe Hugging Face si extragem listele de texte si labels
    ds = load_dataset(cfg["hf_name"])
    texte_train_full = [str(t) for t in ds["train"]["text"]]
    y_train_full = np.array(ds["train"]["label"], dtype=np.int64)

    texte_test = [str(t) for t in ds["test"]["text"]]
    y_test = np.array(ds["test"]["label"], dtype=np.int64)

    # 2. calculam embedding-urile pentru setul complet de train
    # normalize_embeddings=True aduce vectorii la lungime 1 (standard pentru all-MiniLM-L6-v2)
    print(f"Calculare embedding-uri pentru train ({len(texte_train_full)} texte)...")
    X_train_full = model.encode(
        texte_train_full,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype(np.float32)

    # 3. calculam embedding-urile pentru setul de test 
    print(f"Calculare embedding-uri pentru test ({len(texte_test)} texte)...")
    X_test = model.encode(
        texte_test,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype(np.float32)

    # 4. impartim train-ul in 90% train si 10% validation
    X_train, X_val, y_train, y_val = train_test_split(
        X_train_full,
        y_train_full,
        test_size=cfg["val_ratio"],
        random_state=SPLIT_SEED,
        stratify=y_train_full, #pastreaza exact aceeasi proportie a claselor in train si in val
    )

    # 5. salvam cei 6 vectori in format numPy 
    save_path = os.path.join(output_dir, nume)
    os.makedirs(save_path, exist_ok=True)

    np.save(os.path.join(save_path, "X_train.npy"), X_train)
    np.save(os.path.join(save_path, "y_train.npy"), y_train)
    np.save(os.path.join(save_path, "X_val.npy"), X_val)
    np.save(os.path.join(save_path, "y_val.npy"), y_val)
    np.save(os.path.join(save_path, "X_test.npy"), X_test)
    np.save(os.path.join(save_path, "y_test.npy"), y_test)

    # 6. salvam metadatele in info.json pentru reproductibilitate si documentare
    info = {
        "dataset": nume,
        "hf_name": cfg["hf_name"],
        "model": MODEL_NAME,
        "embedding_dim": int(X_train.shape[1]),        # 384 dimensiuni
        "max_seq_length": int(model.max_seq_length),   # 256 tokeni
        "normalize_embeddings": True,
        "split_seed": SPLIT_SEED,
        "val_ratio": cfg["val_ratio"],
        "num_classes": cfg["num_classes"],
        "num_train": int(len(y_train)),
        "num_val": int(len(y_val)),
        "num_test": int(len(y_test)),
        "data_generare": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    with open(os.path.join(save_path, "info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)

    print(f"Salvat cu succes in: {save_path}")
    print(f"Dimensiuni -> Train: {X_train.shape} | Val: {X_val.shape} | Test: {X_test.shape}")


def main():
    #citim argumentele din linia de comanda 
    parser = argparse.ArgumentParser(description="Calculeaza si salveaza embedding-uri MTEB.")
    parser.add_argument(
        "--dataset",
        type=str,
        default="all",
        choices=["all", "tweet_sentiment_extraction", "imdb"],
        help="Setul de date de procesat (implicit: all)",
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="date/embeddings",
        help="Directorul unde se salveaza fisierele .npy si info.json",
    )
    parser.add_argument(
        "--batch_size",
        type=int,
        default=128,
        help="Cate texte proceseaza modelul simultan",
    )
    args, _ = parser.parse_known_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Incarcare model {MODEL_NAME} pe device: {device}")

    model = SentenceTransformer(MODEL_NAME, device=device)
    model.max_seq_length = 256

    seturi = list(DATASETS_CONFIG.keys()) if args.dataset == "all" else [args.dataset]
    for nume in seturi:
        proceseaza_dataset(nume, model, args.output_dir, args.batch_size)


if __name__ == "__main__":
    main()