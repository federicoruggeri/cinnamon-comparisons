from pathlib import Path

from cinnamon.registry import Registry

from common.events import mark

valid_keys, invalid_keys = Registry.build(directory=Path("."))
for key in invalid_keys:
    if key.name == "task":
        mark("rejected", key=str(key), reason=(key.metadata or "").split("Message:")[-1].strip())
mark("loaded")

for key in sorted((k for k in valid_keys if k.name == "task"), key=str):
    task = Registry.from_key(key)
    mark("built", key=str(key))
    task.run()
    mark("ran", key=str(key), epochs=task.epochs)
