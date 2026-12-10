import csv
from argparse import Namespace

import torch
from torch.utils.data import DataLoader, TensorDataset

import src.train as train_module
from src.schedulers import make_scheduler
from src.train import CSV_COLUMNS, save_csv, train_model


def test_training_loop_logs_validation_once_per_epoch(tmp_path):
    inputs = torch.tensor(
        [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [-1.0, 0.0]],
        dtype=torch.float32,
    )
    targets = torch.tensor([0, 1, 0, 1], dtype=torch.long)
    loader = DataLoader(TensorDataset(inputs, targets), batch_size=2, shuffle=False)
    model = torch.nn.Linear(2, 2)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.1)
    scheduler = make_scheduler(
        "constant", optimizer, 0.1, epochs=2, total_steps=4, lr_min=1e-5
    )

    rows = train_model(
        model,
        loader,
        loader,
        optimizer,
        scheduler,
        method="constant",
        dataset="toy",
        model_name="mlp",
        seed=0,
        lr0=0.1,
        epochs=2,
        device=torch.device("cpu"),
    )
    output = save_csv(rows, tmp_path / "run.csv")

    with output.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        saved_rows = list(reader)

    assert reader.fieldnames == CSV_COLUMNS
    assert len(saved_rows) == 4
    assert [row["epoch"] for row in saved_rows if row["val_acc"]] == ["0", "1"]
    assert all(row["val_loss"] == "" for row in saved_rows if not row["val_acc"])


def test_run_wires_config_model_scheduler_and_csv(tmp_path, monkeypatch):
    inputs = torch.randn(4, 384)
    targets = torch.tensor([0, 1, 2, 0], dtype=torch.long)
    loader = DataLoader(TensorDataset(inputs, targets), batch_size=2, shuffle=False)
    monkeypatch.setattr(
        train_module,
        "get_data_loaders",
        lambda dataset, batch, seed, config: (loader, loader, loader),
    )
    args = Namespace(
        config="configs/grila_midterm.yaml",
        dataset="tweet",
        model="mlp",
        method="aimd",
        lr0=0.01,
        seed=0,
        epochs=1,
        batch=2,
        out=tmp_path / "aimd.csv",
    )

    output = train_module.run(args)

    assert output.is_file()
    with output.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        rows = list(reader)
    assert reader.fieldnames == CSV_COLUMNS
    assert len(rows) == 2
    assert rows[-1]["val_acc"] != ""
