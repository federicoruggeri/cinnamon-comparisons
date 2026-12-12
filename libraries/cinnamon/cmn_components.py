"""cinnamon hands a component its dependencies as keys; this subclass builds them."""

from cinnamon.registry import RegistrationKey, Registry

from common.components import Task


class KeyedTask(Task):
    def __init__(self, loader: RegistrationKey, model: RegistrationKey, epochs: int):
        super().__init__(Registry.from_key(loader), Registry.from_key(model), epochs)
