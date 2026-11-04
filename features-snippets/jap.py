from typing import Literal
from pydantic import BaseModel, model_validator
from jsonargparse import ArgumentParser
from jsonargparse.typing import PositiveInt
class Range(BaseModel):
    lo: int = 1
    hi: int = 2
    @model_validator(mode='after')
    def order(self):
        if self.lo >= self.hi: raise ValueError('lo must be < hi')
        return self
class Loader:  # plain class
    def __init__(self, batch_size: PositiveInt = 32, mode: Literal['train', 'eval'] = 'train'):
        print("Loader.__init__ ran"); self.batch_size = batch_size
class Pipe:
    def __init__(self, loader: Loader, rng: Range = Range()): self.loader = loader
p = ArgumentParser(exit_on_error=False)
p.add_class_arguments(Pipe, 'pipe')
import sys
for argv in [["--pipe.loader.batch_size=abc"], ["--pipe.loader.batch_size=0"], ["--pipe.loader.mode=test"], ["--pipe.loader.batch_size=8", "--pipe.rng.lo=5", "--pipe.rng.hi=2"], ["--pipe.loader.batch_size=64"]]:
    try:
        cfg = p.parse_args(argv); print(argv, "-> parsed OK (no __init__ called yet):", cfg.pipe.loader.init_args.batch_size)
    except Exception as e: print(argv, "->", type(e).__name__, " | ".join(l.strip() for l in str(e).splitlines()[:4])[:300])
print("instantiate:", p.instantiate(cfg).pipe.loader.batch_size)
cfg = p.parse_args(["--pipe.loader.batch_size=8", "--pipe.rng.lo=5", "--pipe.rng.hi=2"])
print("rng parsed as:", cfg.pipe.rng)
try: p.instantiate(cfg)
except Exception as e: print("instantiate cross-field ->", type(e).__name__, str(e).splitlines()[:3])
