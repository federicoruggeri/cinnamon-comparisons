from typing import Literal
from pydantic import model_validator
from cinnamon.configuration import Configuration, Param
class C(Configuration):
    batch_size: int = Param(32, ge=1, variants=[16, 64])
    mode: Literal['train', 'eval'] = Param('train', variants=['eval'])
    lo: int = Param(1); hi: int = Param(2)
    @model_validator(mode='after')
    def order(self):
        if self.lo >= self.hi: raise ValueError('lo<hi')
        return self
for kw in [dict(batch_size='abc'), dict(batch_size=0), dict(mode='x'), dict(lo=3, hi=2)]:
    try: C(**kw); print(kw, 'accepted')
    except Exception as e: print(kw, '->', type(e).__name__, str(e).splitlines()[1:3])
print('variants:', len(C().variants))
