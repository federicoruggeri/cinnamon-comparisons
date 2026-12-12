from jsonargparse import ArgumentParser

from common.components import Task
from common.events import mark

parser = ArgumentParser()
parser.add_class_arguments(Task, "task")
parser.add_argument("--config", action="config")
config = parser.parse_args(["--config", "config.yaml", "--config", "study.yaml"])
mark("loaded")
task = parser.instantiate(config).task
mark("built")
task.run()
mark("ran", epochs=task.epochs)
