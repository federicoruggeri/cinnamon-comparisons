import catalogue
from pydantic import BaseModel, model_validator, conint, PositiveInt
from confection import registry, Config
registry.loaders = catalogue.create("demo", "loaders2", entry_points=False)
class Loader:
    def __init__(self, bs): print("  Loader.__init__ ran"); self.bs = bs
@registry.loaders("loader.v1")
def make_loader(batch_size: PositiveInt = 32):
    return Loader(batch_size)
cfg = Config().from_str('[loader]\n@loaders = "loader.v1"\nbatch_size = 0\n')
try: registry.fill(cfg); print("PositiveInt: fill accepted 0")
except Exception as e: print("PositiveInt ->", type(e).__name__, " ".join(str(e).split())[:160])
class Schema(BaseModel):
    model_config = {"arbitrary_types_allowed": True, "extra": "allow"}
    lo: int; hi: int; loader: object
    @model_validator(mode='after')
    def order(self):
        if self.lo >= self.hi: raise ValueError('lo<hi')
        return self
cfg = Config().from_str('[loader]\n@loaders = "loader.v1"\nbatch_size = 4\n', overrides={})
cfg["lo"] = 5; cfg["hi"] = 2
print("resolve with schema:")
try: registry.resolve(cfg, schema=Schema)
except Exception as e: print("  ->", type(e).__name__, " ".join(str(e).split())[:160])
