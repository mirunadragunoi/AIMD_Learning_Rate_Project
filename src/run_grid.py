import argparse
import csv
import math
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Union

from src.train import CSV_COLUMNS, PROJECT_ROOT, load_config


def generate_runs(config: Dict) -> List[Dict]:
    datasets = config.get("datasets")
    methods = config.get("methods")
    seeds = config.get("seeds")
    lr0_values = config.get("lr0_values")
    if not isinstance(datasets, dict) or not datasets:
        raise ValueError("Configuratia trebuie sa defineasca cel putin un dataset")
    if not methods or not seeds or not lr0_values:
        raise ValueError("methods, seeds si lr0_values trebuie sa fie liste ne-goale")

    default_epochs = int(config.get("defaults", {}).get("epochs", 5))
    runs = []
    for dataset, dataset_config in datasets.items():
        models = dataset_config.get("models", [])
        if not models:
            raise ValueError(f"Dataset-ul {dataset} nu are modele configurate")
        epochs = int(dataset_config.get("epochs", default_epochs))
        batch = int(dataset_config.get("batch", 64))
        if epochs <= 0 or batch <= 0:
            raise ValueError(f"epochs si batch trebuie sa fie pozitive pentru {dataset}")
        for model in models:
            for method in methods:
                for seed in seeds:
                    for lr0 in lr0_values:
                        lr0 = float(lr0)
                        if not math.isfinite(lr0) or lr0 <= 0:
                            raise ValueError(f"lr0 trebuie sa fie pozitiv si finit: {lr0}")
                        runs.append(
                            {
                                "dataset": dataset,
                                "model": model,
                                "method": method,
                                "seed": int(seed),
                                "lr0": lr0,
                                "epochs": epochs,
                                "batch": batch,
                            }
                        )
    return runs


def output_path_for(run: Dict, output_dir: Union[str, Path]) -> Path:
    output_dir = Path(output_dir)
    if not output_dir.is_absolute():
        output_dir = PROJECT_ROOT / output_dir
    filename = f"{run['method']}_lr{run['lr0']:g}_s{run['seed']}.csv"
    return output_dir / run["dataset"] / filename


def csv_is_complete(path: Union[str, Path], run: Dict) -> bool:
    path = Path(path)
    if not path.is_file():
        return False

    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != CSV_COLUMNS:
            return False
        rows = list(reader)

    if not rows:
        return False
    try:
        if any(
            row["dataset"] != run["dataset"]
            or row["model"] != run["model"]
            or row["method"] != run["method"]
            or int(row["seed"]) != run["seed"]
            or not math.isclose(float(row["lr0"]), run["lr0"], rel_tol=1e-9)
            for row in rows
        ):
            return False

        epochs = [int(row["epoch"]) for row in rows]
        steps = [int(row["step"]) for row in rows]
    except (KeyError, TypeError, ValueError):
        return False

    if steps != list(range(len(rows))):
        return False
    if set(epochs) != set(range(run["epochs"])):
        return False

    last_rows = {}
    for row in rows:
        last_rows[int(row["epoch"])] = row
    if len(last_rows) != run["epochs"]:
        return False

    for row in rows:
        is_last_row = row is last_rows[int(row["epoch"])]
        has_validation = bool(row["val_loss"] and row["val_acc"])
        if is_last_row != has_validation:
            return False
    return int(rows[-1]["epoch"]) == run["epochs"] - 1


def run_one(run: Dict, config_path: Path, output_path: Path) -> None:
    command = [
        sys.executable,
        "-m",
        "src.train",
        "--dataset",
        run["dataset"],
        "--model",
        run["model"],
        "--method",
        run["method"],
        "--lr0",
        f"{run['lr0']:g}",
        "--seed",
        str(run["seed"]),
        "--epochs",
        str(run["epochs"]),
        "--batch",
        str(run["batch"]),
        "--out",
        str(output_path),
        "--config",
        str(config_path),
    ]
    subprocess.run(command, cwd=PROJECT_ROOT, check=True)


def build_parser():
    parser = argparse.ArgumentParser(description="Ruleaza o grila de experimente.")
    parser.add_argument("--config", default="configs/grila_midterm.yaml")
    parser.add_argument("--shard", type=int, default=0)
    parser.add_argument("--num-shards", type=int, default=1)
    parser.add_argument("--out-dir", default="rezultate")
    return parser


def main():
    args = build_parser().parse_args()
    if args.num_shards <= 0:
        raise ValueError("--num-shards trebuie sa fie pozitiv")
    if not 0 <= args.shard < args.num_shards:
        raise ValueError("--shard trebuie sa fie in intervalul [0, num-shards)")

    config_path = Path(args.config)
    if not config_path.is_absolute():
        config_path = PROJECT_ROOT / config_path
    config = load_config(config_path)
    runs = generate_runs(config)
    shard_runs = [
        (index, run)
        for index, run in enumerate(runs)
        if index % args.num_shards == args.shard
    ]
    print(
        f"Total: {len(runs)} rulari | shard {args.shard}/{args.num_shards}: "
        f"{len(shard_runs)} rulari"
    )

    for index, run in shard_runs:
        output_path = output_path_for(run, args.out_dir)
        if csv_is_complete(output_path, run):
            print(f"[{index}] SKIP complet: {output_path}")
            continue
        print(f"[{index}] RUN: {run}")
        run_one(run, config_path, output_path)


if __name__ == "__main__":
    main()
