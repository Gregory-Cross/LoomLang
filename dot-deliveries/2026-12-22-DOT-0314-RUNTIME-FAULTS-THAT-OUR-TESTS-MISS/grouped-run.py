"""Group a single build under the exact real shared lock; original comparison code unchanged."""
from contextlib import contextmanager
import time
import run as r
original=r.locked; held=None; build=r.Builder.build
@contextmanager
def locked(path):
 global held
 if held is not None:
  assert path.resolve()==held
  yield
 else:
  with original(path):
   held=path.resolve()
   try:yield
   finally:held=None

def group(self,bundle,variant):
 with locked(self.a.lock):
  started=time.monotonic();value=build(self,bundle,variant)
  elapsed=time.monotonic()-started
  if elapsed>5:print('bounded single build group exceeded nominal 5s:',round(elapsed,4),flush=True)
  return value
r.locked=locked;r.Builder.build=group;r.main()
