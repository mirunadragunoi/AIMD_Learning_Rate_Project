import math
from typing import Optional

import torch


BASELINE_NAMES = {"constant", "step", "cosine", "onecycle", "plateau"}


class SchedulerBaseline:
    def __init__(self, optimizer, scheduler=None, step_pe_batch: bool = False):
        self.optimizer = optimizer
        self.scheduler = scheduler
        self.step_pe_batch = step_pe_batch

    def on_batch_end(self, loss: float) -> None:
        if self.step_pe_batch:
            self.scheduler.step()

    def on_epoch_end(self, val_loss: float) -> None:
        if self.scheduler is None or self.step_pe_batch:
            return
        if isinstance(self.scheduler, torch.optim.lr_scheduler.ReduceLROnPlateau):
            self.scheduler.step(val_loss)
        else:
            self.scheduler.step()

    def get_lr(self) -> float:
        return float(self.optimizer.param_groups[0]["lr"])

    def congestion_event(self) -> bool:
        return False


def make_baseline_scheduler(
    name: str,
    optimizer,
    lr0: float,
    *,
    epochs: int,
    total_steps: int,
    lr_min: float = 0.0,
    lr_max: Optional[float] = None,
    factor: float = 0.5,
    patience: int = 2,
):
    if lr0 <= 0:
        raise ValueError(f"lr0 trebuie sa fie pozitiv, nu {lr0}")
    if epochs <= 0:
        raise ValueError(f"epochs trebuie sa fie pozitiv, nu {epochs}")
    if total_steps <= 0:
        raise ValueError(f"total_steps trebuie sa fie pozitiv, nu {total_steps}")

    if name == "constant":
        return SchedulerBaseline(optimizer)
    if name == "step":
        milestones = sorted(
            {
                max(1, math.ceil(epochs * 0.5)),
                max(1, math.ceil(epochs * 0.75)),
            }
        )
        scheduler = torch.optim.lr_scheduler.MultiStepLR(
            optimizer,
            milestones=milestones,
            gamma=0.1,
        )
        return SchedulerBaseline(optimizer, scheduler)
    if name == "cosine":
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
            optimizer,
            T_max=total_steps,
            eta_min=0.0,
        )
        return SchedulerBaseline(optimizer, scheduler, step_pe_batch=True)
    if name == "onecycle":
        if lr_max is None or lr_max <= 0:
            raise ValueError("onecycle necesita un lr_max pozitiv in configuratie")
        if lr0 > lr_max:
            raise ValueError(
                f"OneCycle necesita lr0 <= lr_max, dar a primit {lr0} > {lr_max}"
            )
        scheduler = torch.optim.lr_scheduler.OneCycleLR(
            optimizer,
            max_lr=lr_max,
            total_steps=total_steps,
            div_factor=lr_max / lr0,
        )
        return SchedulerBaseline(optimizer, scheduler, step_pe_batch=True)
    if name == "plateau":
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            optimizer,
            mode="min",
            factor=factor,
            patience=patience,
            min_lr=lr_min,
        )
        return SchedulerBaseline(optimizer, scheduler)

    raise ValueError(
        f"Baseline necunoscut: {name}. Optiuni valide: {sorted(BASELINE_NAMES)}"
    )
