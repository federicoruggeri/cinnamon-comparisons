import gin
@gin.configurable
class Loader:
    def __init__(self, batch_size: int = 32): self.batch_size = batch_size
gin.parse_config("Loader.batch_size = 'abc'")
print("parsed; built batch_size =", repr(Loader().batch_size))
gin.clear_config()
try: gin.parse_config("Loader.batch_sz = 3")
except Exception as e: print("unknown param at parse:", type(e).__name__, str(e).splitlines()[0])
try: gin.parse_config("Missing.x = 3")
except Exception as e: print("unknown configurable at parse:", type(e).__name__, str(e).splitlines()[0])
