import json
import os
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score


# scorurile oficiale de referinta din leaderboard-ul MTEB pentru sentence-transformers/all-MiniLM-L6-v2
# (metoda oficiala MTEB: LogisticRegression(max_iter=100) peste embedding-uri normalizate)
MTEB_REFERINTA = {
    "tweet_sentiment_extraction": {
        "accuracy": 0.5621,  # ~56.2% in benchmark-ul oficial MTEB
    },
    "imdb": {
        "accuracy": 0.7793,  # ~77.9% in benchmark-ul oficial MTEB
    },
}


def verifica_dataset(nume: str, base_dir: str = "date/embeddings"):
    folder = os.path.join(base_dir, nume)
    if not os.path.exists(folder):
        raise FileNotFoundError(f"Nu am gasit folderul '{folder}'.")

    # incarcam embedding-urile si etichetele salvate 
    X_train = np.load(os.path.join(folder, "X_train.npy"))
    y_train = np.load(os.path.join(folder, "y_train.npy"))
    X_val = np.load(os.path.join(folder, "X_val.npy"))
    y_val = np.load(os.path.join(folder, "y_val.npy"))
    X_test = np.load(os.path.join(folder, "X_test.npy"))
    y_test = np.load(os.path.join(folder, "y_test.npy"))

    # verificam integritatea datelor (fara valori NaN/Inf, vectori normalizati la norma 1)
    assert not np.isnan(X_train).any() and not np.isnan(X_test).any(), "Exista valori NaN in embedding-uri!"
    norme = np.linalg.norm(X_train[:10], axis=1)
    assert np.allclose(norme, 1.0, atol=1e-4), f"Vectorii nu sunt normalizati! Norme: {norme}"

    # antrenam Logistic Regression exact ca in protocolul MTEB:
    # 1) pe train-ul de 90% (cel folosit si de reteaua neuronala din proiect)
    clf_90 = LogisticRegression(max_iter=100, random_state=12345)
    clf_90.fit(X_train, y_train)
    pred_test_90 = clf_90.predict(X_test)
    acc_90 = accuracy_score(y_test, pred_test_90)
    f1_90 = f1_score(y_test, pred_test_90, average="macro")

    # 2) pe tot setul de train initial (train + val = 100%, ca la evaluarea oficiala MTEB)
    X_train_full = np.vstack([X_train, X_val])
    y_train_full = np.concatenate([y_train, y_val])
    clf_full = LogisticRegression(max_iter=100, random_state=12345)
    clf_full.fit(X_train_full, y_train_full)
    pred_test_full = clf_full.predict(X_test)
    acc_full = accuracy_score(y_test, pred_test_full)
    f1_full = f1_score(y_test, pred_test_full, average="macro")

    # calculam diferenta fata de benchmark-ul oficial MTEB
    ref_acc = MTEB_REFERINTA[nume]["accuracy"]
    diferenta = (acc_full - ref_acc) * 100

    print(f"\n{'='*65}")
    print(f"VERIFICARE PIPELINE: {nume}")
    print(f"{'='*65}")
    print(f"  Dimensiune embedding : {X_train.shape[1]} | Norma L2 medie: {norme.mean():.4f}")
    print(f"  Train (90%) -> Test  : Accuracy = {acc_90*100:.2f}% | F1 macro = {f1_90*100:.2f}%")
    print(f"  Full (100%) -> Test  : Accuracy = {acc_full*100:.2f}% | F1 macro = {f1_full*100:.2f}%")
    print(f"  Referinta MTEB       : Accuracy = {ref_acc*100:.2f}% (diferenta: {diferenta:+.2f} puncte procentuale)")

    return {
        "dataset": nume,
        "acc_train_90": round(float(acc_90), 4),
        "f1_macro_train_90": round(float(f1_90), 4),
        "acc_train_100_mteb": round(float(acc_full), 4),
        "f1_macro_train_100_mteb": round(float(f1_full), 4),
        "mteb_leaderboard_acc": ref_acc,
    }


def main():
    rezultate = {}
    for nume in ["tweet_sentiment_extraction", "imdb"]:
        rezultate[nume] = verifica_dataset(nume)

    # salvam rezultatele verificarii in rezultate/ 
    os.makedirs("rezultate", exist_ok=True)
    cale_json = os.path.join("rezultate", "verificare_embeddings_mteb.json")
    with open(cale_json, "w", encoding="utf-8") as f:
        json.dump(rezultate, f, indent=2)
    print(f"\nRezultatele au fost salvate in: {cale_json}")


if __name__ == "__main__":
    main()