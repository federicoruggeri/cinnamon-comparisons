"""Structured-config schemas that Hydra validates the YAML files against.

Follows the Hydra tutorial "Structured Config schema" pattern: each config file
lists its schema first in its defaults list.
"""

from dataclasses import dataclass

from hydra.core.config_store import ConfigStore


@dataclass
class LoaderSchema:
    _target_: str = "common.components.DataLoader"
    folder: str = "data/"
    batch_size: int = 16


@dataclass
class ModelSchema:
    _target_: str = "common.components.Model"
    hidden_size: int = 64
    num_heads: int = 8
    dropout: float = 0.1


def store() -> None:
    cs = ConfigStore.instance()
    cs.store(group="loader", name="loader_schema", node=LoaderSchema)
    cs.store(group="model", name="model_schema", node=ModelSchema)
