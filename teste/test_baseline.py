import torch

from src.schedulers import make_scheduler


def optimizer(lr=0.1):
    parameter = torch.nn.Parameter(torch.zeros(1))
    return torch.optim.SGD([parameter], lr=lr)


def test_constant_preserves_learning_rate_and_has_no_congestion():
    opt = optimizer(0.03)
    scheduler = make_scheduler(
        "constant", opt, 0.03, epochs=4, total_steps=8, lr_min=1e-5
    )

    scheduler.on_batch_end(1.0)
    scheduler.on_epoch_end(1.0)

    assert scheduler.get_lr() == 0.03
    assert not scheduler.congestion_event()


def test_step_decay_reduces_at_half_and_three_quarters():
    opt = optimizer(0.1)
    scheduler = make_scheduler(
        "step", opt, 0.1, epochs=4, total_steps=8, lr_min=1e-5
    )

    for _ in range(2):
        opt.step()
        scheduler.on_epoch_end(1.0)
    assert abs(scheduler.get_lr() - 0.01) < 1e-12

    opt.step()
    scheduler.on_epoch_end(1.0)
    assert abs(scheduler.get_lr() - 0.001) < 1e-12


def test_cosine_reaches_zero_after_total_steps():
    opt = optimizer(0.1)
    scheduler = make_scheduler(
        "cosine", opt, 0.1, epochs=1, total_steps=5, lr_min=1e-5
    )

    for _ in range(5):
        opt.step()
        scheduler.on_batch_end(1.0)

    assert scheduler.get_lr() < 1e-12


def test_onecycle_starts_at_lr0_and_steps_per_batch():
    opt = optimizer(0.01)
    scheduler = make_scheduler(
        "onecycle",
        opt,
        0.01,
        epochs=1,
        total_steps=4,
        lr_min=1e-5,
        lr_max=0.1,
    )
    assert abs(scheduler.get_lr() - 0.01) < 1e-12

    for _ in range(4):
        opt.step()
        scheduler.on_batch_end(1.0)
    assert not scheduler.congestion_event()


def test_plateau_reduces_after_patience_bad_epochs():
    opt = optimizer(0.1)
    scheduler = make_scheduler(
        "plateau",
        opt,
        0.1,
        epochs=8,
        total_steps=8,
        lr_min=1e-5,
        factor=0.5,
        patience=2,
    )

    for val_loss in [1.0, 1.0, 1.0, 1.0]:
        opt.step()
        scheduler.on_epoch_end(val_loss)

    assert abs(scheduler.get_lr() - 0.05) < 1e-12
    assert not scheduler.congestion_event()
