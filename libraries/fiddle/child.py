import fiddle as fdl

from common.events import mark
from experiment import study_config

config = study_config()
mark("loaded")
task = fdl.build(config)
mark("built")
task.run()
mark("ran", epochs=task.epochs)
