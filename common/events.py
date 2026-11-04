"""Stage markers written by each framework's child process."""

import json
import os


def mark(event: str, **fields) -> None:
    with open(os.environ["EVENTS"], "a") as stream:
        stream.write(json.dumps({"event": event, **fields}) + "\n")
