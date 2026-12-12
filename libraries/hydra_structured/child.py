import sys

import hydra
from hydra.utils import instantiate
from omegaconf import OmegaConf

from common.events import mark
from schema import store

store()


@hydra.main(version_base=None, config_path="conf", config_name="study")
def main(cfg) -> None:
    # Runs the __post_init__ checks of the schemas before any component is constructed.
    OmegaConf.to_object(cfg)
    mark("loaded")
    task = instantiate(cfg.task)
    mark("built")
    task.run()
    mark("ran", epochs=task.epochs)


if __name__ == "__main__":
    # Always multirun: without sweep parameters it launches exactly one job.
    sys.argv.append("--multirun")
    main()
