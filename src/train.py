import argparse
import csv
import math
import random
import time
from pathlib import Path
from typing import Dict, List, Union

import numpy as np
import torch
import torch.nn as nn
import yaml

from src.models import construieste_model
from src.schedulers import BASELINE_NAMES, SCHEDULER_NAMES, make_scheduler
from src.schedulers.congestion import parametri_pe_pas


CSV_COLUMNS = [
    "method",
    "dataset",
    "model",
    "seed",
    "lr0",
    "step",
    "epoch",
    "lr",
    "train_loss",
    "val_loss",
    "val_acc",
    "congestion",
]
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_CLASSES = {"cifar10": 10, "tweet": 3, "imdb": 2}
DATASET_ALIASES = {
    "cifar10": "cifar10",
    "tweet": "tweet_sentiment_extraction",
    "imdb": "imdb",
}


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def resolve_path(path: Union[str, Path]) -> Path:
    path = Path(path)
    return path if path.is_absolute() else PROJECT_ROOT / path


def load_config(path: Union[str, Path]) -> dict:
    config_path = resolve_path(path)
    with config_path.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    if not isinstance(config, dict):
        raise ValueError(f"Configuratia trebuie sa fie un mapping YAML: {config_path}")
    return config


def get_data_loaders(dataset: str, batch: int, seed: int, config: dict):
    from src.data import get_cifar10_loaders, get_embedding_loaders

    if dataset == "cifar10":
        data_config = config.get("data", {})
        return get_cifar10_loaders(
            batch_size=batch,
            augment=True,
            split_seed=int(data_config.get("split_seed", 12345)),
            num_workers=int(data_config.get("num_workers", 2)),
            data_dir=str(resolve_path(data_config.get("cifar10_dir", "data"))),
        )

    embedding_config = config.get("data", {})
    return get_embedding_loaders(
        DATASET_ALIASES[dataset],
        batch_size=batch,
        base_dir=str(resolve_path(embedding_config.get("embeddings_dir", "date/embeddings"))),
        seed=seed,
    )


def evaluate(model, loader, loss_fn, device):
    model.eval()
    loss_total = 0.0
    corecte = 0
    exemple_total = 0

    with torch.no_grad():
        for inputs, targets in loader:
            inputs = inputs.to(device)
            targets = targets.to(device)
            logits = model(inputs)
            loss = loss_fn(logits, targets)
            batch_size = targets.size(0)
            loss_total += float(loss.item()) * batch_size
            corecte += int((logits.argmax(dim=1) == targets).sum().item())
            exemple_total += batch_size

    if exemple_total == 0:
        raise ValueError("Loader-ul de validare nu contine exemple")
    return loss_total / exemple_total, corecte / exemple_total


def train_model(
    model,
    train_loader,
    val_loader,
    optimizer,
    scheduler,
    *,
    method: str,
    dataset: str,
    model_name: str,
    seed: int,
    lr0: float,
    epochs: int,
    device,
):
    device = torch.device(device)
    if epochs <= 0:
        raise ValueError(f"epochs trebuie sa fie pozitiv, nu {epochs}")
    if len(train_loader) == 0:
        raise ValueError("Loader-ul de antrenare nu contine batch-uri")

    loss_fn = nn.CrossEntropyLoss()
    model.to(device)
    rows = []
    global_step = 0

    for epoch in range(epochs):
        model.train()
        train_loss_total = 0.0
        train_example_total = 0
        if device.type == "cuda":
            torch.cuda.synchronize(device)
        epoch_started = time.perf_counter()

        for inputs, targets in train_loader:
            inputs = inputs.to(device)
            targets = targets.to(device)

            optimizer.zero_grad(set_to_none=True)
            logits = model(inputs)
            loss = loss_fn(logits, targets)
            loss.backward()
            optimizer.step()

            loss_value = float(loss.detach().item())
            batch_size = targets.size(0)
            train_loss_total += loss_value * batch_size
            train_example_total += batch_size
            scheduler.on_batch_end(loss_value)
            rows.append(
                {
                    "method": method,
                    "dataset": dataset,
                    "model": model_name,
                    "seed": seed,
                    "lr0": lr0,
                    "step": global_step,
                    "epoch": epoch,
                    "lr": scheduler.get_lr(),
                    "train_loss": loss_value,
                    "val_loss": "",
                    "val_acc": "",
                    "congestion": int(scheduler.congestion_event()),
                }
            )
            global_step += 1

        val_loss, val_acc = evaluate(model, val_loader, loss_fn, device)
        scheduler.on_epoch_end(val_loss)
        rows[-1]["val_loss"] = val_loss
        rows[-1]["val_acc"] = val_acc
        if train_example_total == 0:
            raise ValueError("Loader-ul de antrenare nu contine exemple")
        if device.type == "cuda":
            torch.cuda.synchronize(device)
        epoch_seconds = time.perf_counter() - epoch_started
        print(
            f"epoch {epoch + 1}/{epochs}: "
            f"train_loss={train_loss_total / train_example_total:.4f}, "
            f"val_loss={val_loss:.4f}, val_acc={val_acc:.4f}, "
            f"lr={scheduler.get_lr():.6g}, time={epoch_seconds:.2f}s"
        )

    return rows


def save_csv(rows: List[Dict], output_path: Union[str, Path]) -> Path:
    output_path = resolve_path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_suffix(output_path.suffix + ".tmp")
    with temporary_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    temporary_path.replace(output_path)
    return output_path


def get_scheduler_params(config: dict, method: str, steps_per_epoch: int) -> dict:
    scheduler_config = config.get("scheduler", {})
    method_params = dict(scheduler_config.get("methods", {}).get(method, {}))
    if method in BASELINE_NAMES:
        params = {
            "lr_min": float(scheduler_config.get("lr_min", 0.0)),
            "lr_max": scheduler_config.get("lr_max"),
        }
        params.update(method_params)
        return params

    common_params = {
        key: value
        for key, value in scheduler_config.items()
        if key not in {"methods", "lr_max", "lr_min"}
    }
    common_params["lr_max"] = float(scheduler_config.get("lr_max", 1.0))
    common_params["lr_min"] = float(scheduler_config.get("lr_min", 1e-5))
    common_params.update(method_params)
    return parametri_pe_pas(common_params, steps_per_epoch)


def default_output_path(dataset: str, method: str, lr0: float, seed: int) -> Path:
    return Path("rezultate") / dataset / f"{method}_lr{lr0:g}_s{seed}.csv"


def run(args) -> Path:
    config = load_config(args.config)
    if args.dataset not in DATASET_CLASSES:
        raise ValueError(f"Dataset necunoscut: {args.dataset}")
    if not math.isfinite(args.lr0) or args.lr0 <= 0:
        raise ValueError(f"lr0 trebuie sa fie pozitiv si finit, nu {args.lr0}")

    set_seed(args.seed)
    dataset_config = config.get("datasets", {}).get(args.dataset, {})
    model_name = args.model or dataset_config.get("models", [None])[0]
    if model_name is None:
        raise ValueError(f"Nu este configurat un model pentru dataset-ul {args.dataset}")
    if args.dataset == "cifar10" and model_name == "mlp":
        raise ValueError("CIFAR-10 necesita modelul smallcnn sau resnet18")
    if args.dataset != "cifar10" and model_name != "mlp":
        raise ValueError(f"Dataset-ul {args.dataset} necesita modelul mlp")

    epochs = (
        args.epochs
        if args.epochs is not None
        else int(config.get("defaults", {}).get("epochs", 5))
    )
    batch = (
        args.batch
        if args.batch is not None
        else int(dataset_config.get("batch", 64))
    )
    if epochs <= 0 or batch <= 0:
        raise ValueError("epochs si batch trebuie sa fie pozitive")
    train_loader, val_loader, _ = get_data_loaders(
        args.dataset, batch, args.seed, config
    )
    model = construieste_model(model_name, DATASET_CLASSES[args.dataset])
    optimizer_config = config.get("optimizer", {})
    optimizer_name = optimizer_config.get("name", "sgd").lower()
    if optimizer_name != "sgd":
        raise ValueError(f"Optimizerul configurat nu este suportat: {optimizer_name}")
    optimizer = torch.optim.SGD(
        model.parameters(),
        lr=args.lr0,
        momentum=float(optimizer_config.get("momentum", 0.9)),
        weight_decay=float(optimizer_config.get("weight_decay", 5e-4)),
    )

    if args.method not in SCHEDULER_NAMES:
        raise ValueError(
            f"Scheduler necunoscut: {args.method}. Optiuni: {sorted(SCHEDULER_NAMES)}"
        )
    scheduler_params = get_scheduler_params(config, args.method, len(train_loader))
    if args.method in BASELINE_NAMES:
        scheduler_params.update(
            {
                "epochs": epochs,
                "total_steps": epochs * len(train_loader),
            }
        )
    scheduler = make_scheduler(args.method, optimizer, args.lr0, **scheduler_params)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(
        f"dataset={args.dataset} model={model_name} method={args.method} "
        f"seed={args.seed} lr0={args.lr0:g} epochs={epochs} batch={batch} device={device}"
    )

    rows = train_model(
        model,
        train_loader,
        val_loader,
        optimizer,
        scheduler,
        method=args.method,
        dataset=args.dataset,
        model_name=model_name,
        seed=args.seed,
        lr0=args.lr0,
        epochs=epochs,
        device=device,
    )
    output_path = args.out or default_output_path(
        args.dataset, args.method, args.lr0, args.seed
    )
    saved_path = save_csv(rows, output_path)
    print(f"CSV salvat: {saved_path}")
    return saved_path


def build_parser():
    parser = argparse.ArgumentParser(description="Antreneaza un model cu un scheduler.")
    parser.add_argument("--dataset", choices=sorted(DATASET_CLASSES), required=True)
    parser.add_argument("--model", choices=["smallcnn", "resnet18", "mlp"])
    parser.add_argument("--method", choices=sorted(SCHEDULER_NAMES), required=True)
    parser.add_argument("--lr0", type=float, required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--batch", type=int)
    parser.add_argument("--out", help="Calea CSV de iesire")
    parser.add_argument("--config", default="configs/grila_midterm.yaml")
    return parser


def main():
    args = build_parser().parse_args()
    run(args)


if __name__ == "__main__":
    main()
