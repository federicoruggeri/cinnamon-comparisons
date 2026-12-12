import gin

from common import components
from common.events import mark

# The shared components stay undecorated; gin registers them from outside.
gin.external_configurable(components.DataLoader)
gin.external_configurable(components.Model)
Task = gin.external_configurable(components.Task)

gin.parse_config_file("study.gin")
mark("loaded")
task = Task()
mark("built")
task.run()
mark("ran", epochs=task.epochs)
