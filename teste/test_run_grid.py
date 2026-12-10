import csv

from src.run_grid import csv_is_complete, generate_runs, output_path_for
from src.train import CSV_COLUMNS


def test_generate_runs_expands_configured_dimensions():
    config = {
        "defaults": {"epochs": 3},
        "datasets": {"cifar10": {"models": ["smallcnn"], "batch": 16}},
        "methods": ["constant", "aimd"],
        "seeds": [0, 1],
        "lr0_values": [0.01],
    }

    runs = generate_runs(config)

    assert len(runs) == 4
    assert runs[0] == {
        "dataset": "cifar10",
        "model": "smallcnn",
        "method": "constant",
        "seed": 0,
        "lr0": 0.01,
        "epochs": 3,
        "batch": 16,
    }


def test_csv_is_complete_requires_last_validation_row_for_each_epoch(tmp_path):
    run = {
        "dataset": "cifar10",
        "model": "smallcnn",
        "method": "constant",
        "seed": 0,
        "lr0": 0.01,
        "epochs": 2,
        "batch": 2,
    }
    output = output_path_for(run, tmp_path)
    output.parent.mkdir(parents=True)
    rows = [
        ["constant", "cifar10", "smallcnn", 0, 0.01, 0, 0, 0.01, 1.0, "", "", 0],
        ["constant", "cifar10", "smallcnn", 0, 0.01, 1, 0, 0.01, 0.8, 0.9, 0.7, 0],
        ["constant", "cifar10", "smallcnn", 0, 0.01, 2, 1, 0.01, 0.7, "", "", 0],
        ["constant", "cifar10", "smallcnn", 0, 0.01, 3, 1, 0.01, 0.6, 0.8, 0.8, 0],
    ]
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_COLUMNS)
        writer.writerows(rows)

    assert csv_is_complete(output, run)
    rows[-1][10] = ""
    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(CSV_COLUMNS)
        writer.writerows(rows)
    assert not csv_is_complete(output, run)
