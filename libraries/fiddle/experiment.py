import fiddle as fdl

from common.components import DataLoader, Model, Task


def task_config() -> fdl.Config:
    loader = fdl.Config(DataLoader, folder="data/", batch_size=16)
    model = fdl.Config(Model, hidden_size=64, num_heads=8, dropout=0.1)
    return fdl.Config(Task, loader=loader, model=model, epochs=2)


def study_config() -> fdl.Config:
    config = task_config()
    config.epochs = 5
    return config
