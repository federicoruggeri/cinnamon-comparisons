from typing import Literal, Annotated
import annotated_types
import catalogue
from pydantic import BaseModel, model_validator
from confection import registry, Config
registry.loaders = catalogue.create("demo", "loaders", entry_points=False)
class Loader:
    def __init__(self, batch_size, mode): print("Loader.__init__ ran"); self.batch_size = batch_size
@registry.loaders("loader.v1")
def make_loader(batch_size: Annotated[int, annotated_types.Ge(1)] = 32, mode: Literal['train', 'eval'] = 'train'):
    return Loader(batch_size, mode)
TPL = """
[loader]
@loaders = "loader.v1"
batch_size = {bs}
mode = {mode}
"""
for bs, mode in [('"abc"', '"train"'), ("0", '"train"'), ("8", '"test"'), ("8", '"train"')]:
    cfg = Config().from_str(TPL.format(bs=bs, mode=mode))
    try:
        registry.fill(cfg); print(bs, mode, "fill OK (no function called)")
        print("  resolve ->", registry.resolve(cfg)["loader"].batch_size)
    except Exception as e: print(bs, mode, "->", type(e).__name__, " ".join(str(e).split())[:200])
class Schema(BaseModel):
    lo: int; hi: int
    @model_validator(mode='after')
    def order(self):
        if self.lo >= self.hi: raise ValueError('lo<hi')
        return self
try: Config({"lo": 5, "hi": 2}).validate(Schema); print("cross-field schema: accepted")
except Exception as e: print("cross-field schema ->", type(e).__name__, " ".join(str(e).split())[:200])
cfg = Config().from_str(TPL.format(bs="8", mode='"train"'), overrides={"loader.batch_size": 16})
print("overrides:", cfg["loader"]["batch_size"])
