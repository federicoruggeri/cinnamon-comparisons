"""The shared components with the declarations of the cinnamon configurations.

The declared setup configures these subclasses instead of `common.components`.
Their signatures annotate the ranges with Pydantic types, so libraries that read
constraints from signatures can see them, and their constructors validate the
ranges and the `heads_divide_hidden` condition through a Pydantic model, so every
library receives the same declarations as the cinnamon configurations.
"""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

from common import components

PositiveInt = Annotated[int, Field(ge=1)]
Dropout = Annotated[float, Field(ge=0, lt=1)]


class _Spec(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LoaderSpec(_Spec):
    folder: str
    batch_size: PositiveInt


class ModelSpec(_Spec):
    hidden_size: PositiveInt
    num_heads: PositiveInt
    dropout: Dropout

    @model_validator(mode="after")
    def heads_divide_hidden(self) -> "ModelSpec":
        if self.hidden_size % self.num_heads != 0:
            raise ValueError("The number of heads must divide the hidden size")
        return self


class TaskSpec(_Spec):
    epochs: PositiveInt


class DataLoader(components.DataLoader):
    def __init__(self, folder: str, batch_size: PositiveInt):
        spec = LoaderSpec(folder=folder, batch_size=batch_size)
        super().__init__(spec.folder, spec.batch_size)


class Model(components.Model):
    def __init__(self, hidden_size: PositiveInt, num_heads: PositiveInt, dropout: Dropout):
        spec = ModelSpec(hidden_size=hidden_size, num_heads=num_heads, dropout=dropout)
        super().__init__(spec.hidden_size, spec.num_heads, spec.dropout)


class Task(components.Task):
    def __init__(self, loader: DataLoader, model: Model, epochs: PositiveInt):
        spec = TaskSpec(epochs=epochs)
        super().__init__(loader, model, spec.epochs)
