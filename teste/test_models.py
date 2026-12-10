import torch

from src.models import construieste_model


def test_cifar_models_return_logits_for_32_by_32_images():
    batch = torch.randn(2, 3, 32, 32)
    for name in ("smallcnn", "resnet18"):
        logits = construieste_model(name, 10)(batch)
        assert logits.shape == (2, 10)


def test_mlp_returns_logits_for_minilm_embeddings():
    batch = torch.randn(2, 384)
    logits = construieste_model("mlp", 3)(batch)
    assert logits.shape == (2, 3)


def test_unknown_model_is_rejected():
    try:
        construieste_model("unknown", 2)
    except ValueError as error:
        assert "Model necunoscut" in str(error)
    else:
        raise AssertionError("A fost acceptat un model necunoscut")
