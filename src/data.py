import os
import numpy as np
import torch
from torch.utils.data import DataLoader, Subset, TensorDataset
from torchvision import datasets, transforms


# statisticile calculate pe cele 45.000 de imagini de train (cu split_seed=12345)
CIFAR10_MEAN = (0.4911, 0.4820, 0.4463)
CIFAR10_STD = (0.2470, 0.2434, 0.2615)


def get_cifar10_loaders(batch_size=128, augment=True, val_size=5000, split_seed=12345, num_workers=2, data_dir="./data"):
    """va intoarce (train_loader, val_loader, test_loader) pentru CIFAR-10

    - Split fix: acelasi split_seed pentru toate rularile, independent de seed-ul global.
    - Augmentare doar pe train (RandomCrop(32, padding=4), RandomHorizontalFlip), normalizare pe toate trei.
    - Validarea se ia din train-ul original, fara augmentare.
    """
    normalize = transforms.Normalize(mean=CIFAR10_MEAN, std=CIFAR10_STD)

    eval_transform = transforms.Compose([
        transforms.ToTensor(),
        normalize,
    ])

    if augment:
        train_transform = transforms.Compose([
            transforms.RandomCrop(32, padding=4),
            transforms.RandomHorizontalFlip(p=0.5),
            transforms.ToTensor(),
            normalize,
        ])
    else:
        train_transform = eval_transform

    # 2 instante separate pentru a aplica augmentari doar pe train, nu si pe val
    full_train_aug = datasets.CIFAR10(root=data_dir, train=True, download=True, transform=train_transform)
    full_train_eval = datasets.CIFAR10(root=data_dir, train=True, download=False, transform=eval_transform)
    test_dataset = datasets.CIFAR10(root=data_dir, train=False, download=True, transform=eval_transform)

    # split fix cu generator separat, ca sa nu depinda de torch.manual_seed() global
    generator = torch.Generator().manual_seed(split_seed)
    indices = torch.randperm(len(full_train_aug), generator=generator).tolist()

    val_indices = indices[:val_size]
    train_indices = indices[val_size:]

    train_dataset = Subset(full_train_aug, train_indices)
    val_dataset = Subset(full_train_eval, val_indices)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=num_workers)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=num_workers)
    test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False, num_workers=num_workers)

    return train_loader, val_loader, test_loader




def get_embedding_loaders(nume: str, batch_size: int = 64, base_dir: str = "date/embeddings", seed: int = 12345):
    """
    incarca embedding-urile precalculate (.npy) pentru un dataset MTEB 
    si returneaza (train_loader, val_loader, test_loader)
    """
    # acceptam atat numele complet, cat si prescurtari pt comoditate
    nume_map = {
        "tweet": "tweet_sentiment_extraction",
        "tweet_sentiment": "tweet_sentiment_extraction",
        "tweet_sentiment_extraction": "tweet_sentiment_extraction",
        "imdb": "imdb",
    }
    if nume not in nume_map:
        raise ValueError(f"Dataset necunoscut: {nume}. Optiuni valide: {list(nume_map.keys())}")

    # verificam daca folderul cu fisierele .npy exista local
    folder = os.path.join(base_dir, nume_map[nume])
    if not os.path.exists(folder):
        raise FileNotFoundError(
            f"Nu am gasit embedding-urile in '{folder}'. "
            "Ruleaza `python src/calculeaza_embeddings.py` sau descarca arhiva din Google Drive."
        )

    # incarcam matricele din numpy si le convertim in tensori PyTorch:
    # - float32 pentru vectorii de intrare (embedding-urile de 384 de dimensiuni)
    # - long (int64) pentru etichete (cerut de functia de loss CrossEntropyLoss din PyTorch)
    X_train = torch.tensor(np.load(os.path.join(folder, "X_train.npy")), dtype=torch.float32)
    y_train = torch.tensor(np.load(os.path.join(folder, "y_train.npy")), dtype=torch.long)

    X_val = torch.tensor(np.load(os.path.join(folder, "X_val.npy")), dtype=torch.float32)
    y_val = torch.tensor(np.load(os.path.join(folder, "y_val.npy")), dtype=torch.long)

    X_test = torch.tensor(np.load(os.path.join(folder, "X_test.npy")), dtype=torch.float32)
    y_test = torch.tensor(np.load(os.path.join(folder, "y_test.npy")), dtype=torch.long)

    # generator cu seed fix pentru ca shuffle sa fie reproductibil la fiecare epoch
    generator = torch.Generator().manual_seed(seed)

    # construim cele 3 DataLoaders:
    # - train_loader are shuffle=True pentru antrenare
    # - val_loader si test_loader au shuffle=False pentru evaluare determinista
    train_loader = DataLoader(
        TensorDataset(X_train, y_train),
        batch_size=batch_size,
        shuffle=True,
        generator=generator,
    )
    val_loader = DataLoader(
        TensorDataset(X_val, y_val),
        batch_size=batch_size,
        shuffle=False,
    )
    test_loader = DataLoader(
        TensorDataset(X_test, y_test),
        batch_size=batch_size,
        shuffle=False,
    )

    return train_loader, val_loader, test_loader



if __name__ == "__main__":
    train_loader, val_loader, test_loader = get_cifar10_loaders(batch_size=64, num_workers=0)
    x, y = next(iter(train_loader)) #creeaza un iterator peste train_loader si ia primul batch de date

    print(f"Train: {len(train_loader.dataset)} | Val: {len(val_loader.dataset)} | Test: {len(test_loader.dataset)}")
    print("Batch shape:", x.shape, y.shape)
    