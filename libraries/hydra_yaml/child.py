import sys

import hydra
from hydra.utils import instantiate

from common.events import mark


@hydra.main(version_base=None, config_path="conf", config_name="study")
def main(cfg) -> None:
    mark("loaded")
    task = instantiate(cfg.task)
    mark("built")
    task.run()
    mark("ran", epochs=task.epochs)


if __name__ == "__main__":
    # Always multirun: without sweep parameters it launches exactly one job.
    sys.argv.append("--multirun")
    main()
