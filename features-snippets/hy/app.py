from dataclasses import dataclass, field
from enum import Enum
import hydra
from hydra.core.config_store import ConfigStore
from hydra.utils import instantiate
class Mode(Enum):
    train = 1
    eval = 2
class Loader:  # plain class, no hydra import needed
    def __init__(self, batch_size): self.batch_size = batch_size
@dataclass
class LoaderCfg:
    _target_: str = "__main__.Loader"
    batch_size: int = field(default=32, metadata={"help": "Samples per batch"})
@dataclass
class Cfg:
    loader: LoaderCfg = field(default_factory=LoaderCfg)
    mode: Mode = Mode.train
ConfigStore.instance().store(name="config", node=Cfg)
@hydra.main(version_base=None, config_name="config")
def main(cfg):
    print("built:", instantiate(cfg.loader).batch_size, cfg.mode)
if __name__ == "__main__": main()
