import sys

import hydra
from hydra.utils import instantiate

from common.events import mark
from schema import store

store()


@hydra.main(version_base=None, config_path="conf", config_name="config")
def main(cfg) -> None:
    mark("loaded")
    task = instantiate(cfg.task)
    mark("built")
    task.run()
    mark("ran")


if __name__ == "__main__":
    # Always multirun: without sweep parameters it launches exactly one job.
    sys.argv.append("--multirun")
    main()
