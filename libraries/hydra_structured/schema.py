"""Structured-config schemas that Hydra validates the YAML files against.

Follows the Hydra tutorial "Structured Config schema": each config file lists its
schema first in its defaults list. OmegaConf checks names and types while
composing. Ranges and the condition are checked in `__post_init__`, which runs
when `OmegaConf.to_object` converts the composed config to dataclass objects.
"""

from dataclasses import dataclass
from typing import Any

from hydra.core.config_store import ConfigStore


@dataclass
class LoaderSchema:
    _target_: str = "common.components.DataLoader"
    folder: str = "data/"
    batch_size: int = 16

    def __post_init__(self) -> None:
        if self.batch_size < 1:
            raise ValueError("batch_size must be at least 1")


@dataclass
class ModelSchema:
    _target_: str = "common.components.Model"
    hidden_size: int = 64
    num_heads: int = 8
    dropout: float = 0.1

    def __post_init__(self) -> None:
        if self.hidden_size < 1 or self.num_heads < 1:
            raise ValueError("hidden_size and num_heads must be at least 1")
        if not 0 <= self.dropout < 1:
            raise ValueError("dropout must be in [0, 1)")
        if self.hidden_size % self.num_heads != 0:
            raise ValueError("The number of heads must divide the hidden size")


@dataclass
class TaskSchema:
    _target_: str = "common.components.Task"
    loader: Any = None
    model: Any = None
    epochs: int = 2

    def __post_init__(self) -> None:
        if self.epochs < 1:
            raise ValueError("epochs must be at least 1")


@dataclass
class ConfigSchema:
    loader: LoaderSchema
    model: ModelSchema
    task: TaskSchema


def store() -> None:
    cs = ConfigStore.instance()
    cs.store(name="config_schema", node=ConfigSchema)
    cs.store(group="loader", name="loader_schema", node=LoaderSchema)
    cs.store(group="model", name="model_schema", node=ModelSchema)
