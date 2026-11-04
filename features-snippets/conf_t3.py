import catalogue
from typing import Annotated
import annotated_types
from pydantic import PositiveInt, Field
from confection import registry, Config
registry.l3 = catalogue.create("demo", "l3", entry_points=False)
@registry.l3("a.v1")
def a(batch_size: PositiveInt = 32): print("  a() ran with", batch_size); return batch_size
@registry.l3("b.v1")
def b(batch_size: Annotated[int, Field(ge=1)] = 32): print("  b() ran with", batch_size); return batch_size
for f in ["a.v1", "b.v1"]:
    cfg = Config().from_str(f'[x]\n@l3 = "{f}"\nbatch_size = 0\n')
    try: registry.resolve(cfg); print(f, "resolve accepted 0")
    except Exception as e: print(f, "->", type(e).__name__, " ".join(str(e).split())[:160])
