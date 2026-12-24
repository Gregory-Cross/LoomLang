"""Replay the exact 12-start finite minimum cover, no output of individual event data."""
import os,sys,time,json,subprocess
from pathlib import Path
lean,e4,olean,kept=map(str,sys.argv[1:5]);t=time.monotonic()
def run(f):
 p=subprocess.run([lean,'-j1','-s65536','--run',f,kept],cwd=e4,env={**os.environ,'LEAN_PATH':olean},capture_output=True,check=True,timeout=50)
 a=list(map(json.loads,p.stdout.splitlines()));assert len(a)==12;return a
a=run('Compact598.lean');b=run('Fault598.lean')
killed=0
for x,ys in zip(a,b):
 assert ys[0]==x and len(ys)==13
 for i,y in enumerate(ys[1:]):
  assert all(y[o]['end'][0]!='fuel-cap' for o in ('ordinary','linked-exact'))
  if x!=y:killed|=1<<i
assert killed==4095
print('PASS 12/12 healthy copies, 12/12 isolated price faults; wall seconds',round(time.monotonic()-t,3))
