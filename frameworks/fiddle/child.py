import fiddle as fdl

from common.events import mark
from experiment import task_config

config = task_config()
mark("loaded")
task = fdl.build(config)
mark("built")
task.run()
mark("ran")
