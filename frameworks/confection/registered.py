"""spaCy-style registered functions: the configuration layer around the components.

Constraints use Pydantic types in the signatures, as spaCy does. confection
1.3.4 checks the base type only: its typechecker unwraps Annotated[T, ...] to T
and keeps only a Strict() marker (confection/typechecker.py, lines 216-220), so
the ranges below are declared but not enforced. The components stay unchanged.
"""

import catalogue
import confection
from typing import Annotated

from pydantic import Field, PositiveInt

from common.components import DataLoader, Model, Task


class registry(confection.registry):
    tasks = catalogue.create("cmp", "tasks", entry_points=False)
    loaders = catalogue.create("cmp", "loaders", entry_points=False)
    models = catalogue.create("cmp", "models", entry_points=False)


@registry.loaders("loader.v1")
def make_loader(folder: str, batch_size: PositiveInt) -> DataLoader:
    return DataLoader(folder, batch_size)


@registry.models("transformer.v1")
def make_model(hidden_size: PositiveInt, num_heads: PositiveInt, dropout: Annotated[float, Field(ge=0, lt=1)]) -> Model:
    return Model(hidden_size, num_heads, dropout)


@registry.tasks("task.v1")
def make_task(loader: DataLoader, model: Model, epochs: PositiveInt) -> Task:
    return Task(loader, model, epochs)
