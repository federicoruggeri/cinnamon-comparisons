import fiddle as fdl
from fiddle._src.validation import check_types
class Loader:  # plain class
    def __init__(self, batch_size: int = 32): self.batch_size = batch_size
class Pipe:
    def __init__(self, loader: Loader): self.loader = loader
cfg = fdl.Config(Pipe, loader=fdl.Config(Loader, batch_size="abc"))
print("built nested, batch_size =", repr(fdl.build(cfg).loader.batch_size))
print("opt-in private check_types:", check_types.get_type_errors(cfg))
try: fdl.Config(Loader, batch_sz=3)
except Exception as e: print("unknown arg at config time:", type(e).__name__, str(e).splitlines()[0])
print("public fiddle.validation:", [n for n in dir(__import__('fiddle.validation').validation) if not n.startswith('_')])
