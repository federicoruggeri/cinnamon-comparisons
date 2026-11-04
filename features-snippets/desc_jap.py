from jsonargparse import ArgumentParser
from jsonargparse.typing import PositiveInt
class Loader:
    def __init__(self, batch_size: PositiveInt = 32):
        """
        Args:
            batch_size: Samples per batch
        """
p = ArgumentParser(); p.add_class_arguments(Loader, 'loader'); p.print_help()
