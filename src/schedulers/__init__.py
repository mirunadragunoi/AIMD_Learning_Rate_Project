from src.schedulers.baseline import BASELINE_NAMES, make_baseline_scheduler
from src.schedulers.congestion import SCHEDULERE, make_scheduler as make_congestion_scheduler


SCHEDULER_NAMES = BASELINE_NAMES | set(SCHEDULERE)


def make_scheduler(name, optimizer, lr0, **params):
    if name in BASELINE_NAMES:
        return make_baseline_scheduler(name, optimizer, lr0, **params)
    if name in SCHEDULERE:
        return make_congestion_scheduler(name, optimizer, lr0, **params)
    raise ValueError(
        f"Scheduler necunoscut: {name}. Optiuni valide: {sorted(SCHEDULER_NAMES)}"
    )