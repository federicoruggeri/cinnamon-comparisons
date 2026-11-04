from dataclasses import dataclass
from omegaconf import OmegaConf
@dataclass
class R:
    lo: int = 1
    hi: int = 2
    def __post_init__(self):
        if self.lo >= self.hi: raise ValueError("lo<hi")
cfg = OmegaConf.merge(OmegaConf.structured(R), OmegaConf.from_dotlist(["lo=5", "hi=2"]))
print("merged DictConfig accepted:", dict(cfg))
try: OmegaConf.to_object(cfg)
except Exception as e: print("to_object ->", type(e).__name__, str(e).splitlines()[0])
