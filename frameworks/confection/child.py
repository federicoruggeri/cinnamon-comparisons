from confection import Config

from common.events import mark
from registered import registry

config = Config().from_disk("config.cfg")
# fill validates every section against the registered signatures without
# calling the functions; resolve then builds the objects.
registry.fill(config, validate=True)
mark("loaded")
task = registry.resolve(config)["task"]
mark("built")
task.run()
mark("ran")
