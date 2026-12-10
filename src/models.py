import torch.nn as nn
from torchvision import models


class SmallCNN(nn.Module):
    def __init__(self, nr_clase: int):
        super().__init__()

        def bloc(intrare: int, iesire: int) -> nn.Sequential:
            return nn.Sequential(
                nn.Conv2d(intrare, iesire, kernel_size=3, padding=1),
                nn.ReLU(),
                nn.MaxPool2d(kernel_size=2),
            )

        self.trasaturi = nn.Sequential(
            bloc(3, 32),
            bloc(32, 64),
            bloc(64, 128),
        )
        self.clasificator = nn.Linear(128 * 4 * 4, nr_clase)

    def forward(self, x):
        return self.clasificator(self.trasaturi(x).flatten(1))


class MLP(nn.Module):
    def __init__(self, nr_clase: int, intrare: int = 384, ascuns: int = 256):
        super().__init__()
        self.retea = nn.Sequential(
            nn.Linear(intrare, ascuns),
            nn.ReLU(),
            nn.Linear(ascuns, nr_clase),
        )

    def forward(self, x):
        return self.retea(x)


def construieste_model(nume: str, nr_clase: int) -> nn.Module:
    if nr_clase <= 0:
        raise ValueError(f"nr_clase trebuie sa fie pozitiv, nu {nr_clase}")

    nume = nume.lower()
    if nume == "smallcnn":
        return SmallCNN(nr_clase)
    if nume == "resnet18":
        model = models.resnet18(weights=None, num_classes=nr_clase)
        model.conv1 = nn.Conv2d(
            3,
            64,
            kernel_size=3,
            stride=1,
            padding=1,
            bias=False,
        )
        model.maxpool = nn.Identity()
        return model
    if nume == "mlp":
        return MLP(nr_clase)

    raise ValueError(
        f"Model necunoscut: {nume}. Optiuni valide: smallcnn, resnet18, mlp"
    )
