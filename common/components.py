"""The pipeline that every implementation configures.

Every implementation uses these classes unchanged, and they import no
configuration library. They validate nothing, since the benchmark measures what
the configuration layer catches, and a check here would hide that behaviour.
"""

import random


class DataLoader:
    def __init__(self, folder: str, batch_size: int):
        self.folder = folder
        self.batch_size = batch_size

    def batches(self, n: int = 64) -> list[list[int]]:
        return [
            list(range(i, min(i + self.batch_size, n)))
            for i in range(0, n, self.batch_size)
        ]


class Model:
    def __init__(self, hidden_size: int, num_heads: int, dropout: float):
        self.hidden_size = hidden_size
        self.num_heads = num_heads
        self.dropout = dropout

    def forward(self, batch: list[int]) -> int:
        # Integer division: a hidden size that the heads do not divide runs
        # silently with a truncated head dimension, as in many real models.
        head_dim = self.hidden_size // self.num_heads
        kept = [x for x in batch if random.random() >= self.dropout]
        return head_dim * len(kept)


class Task:
    def __init__(self, loader: DataLoader, model: Model, epochs: int):
        self.loader = loader
        self.model = model
        self.epochs = epochs

    def run(self) -> int:
        random.seed(0)
        return sum(
            self.model.forward(batch)
            for _ in range(self.epochs)
            for batch in self.loader.batches()
        )
