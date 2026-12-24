#!/usr/bin/env python3
"""Explicit narrow flow-only diagnostic; does not qualify older proof folder."""
import argparse,tempfile,shutil
from pathlib import Path
from check import Build,pins,HERE,digest,bad_proof
def main():
 a=argparse.ArgumentParser();a.add_argument('--lean',required=True);a.add_argument('--lock');args=a.parse_args()
 pins()
 for f in (HERE/'Shelf4/Flow').glob('*.lean'):
  if bad_proof(f.read_text()):raise ValueError('proof bypass '+f.name)
 w=Path(tempfile.mkdtemp(prefix='loom-flow-only-'))
 try:
  b=Build(args.lean,w,args.lock)
  _,v,_=b.run([b.lean,'--version'],label='Lean version')
  if 'version 4.34.0,' not in v:raise ValueError('wrong Lean version')
  b.visit('Shelf4.Flow')
  _,s,_=b.script(HERE/'checks/FlowAudit.lean',label='flow statement and all reachable axioms');print(s)
  x,y=b.dump('16'),b.expected('16')
  if x!=y:raise RuntimeError('flow graph mismatch')
  print('flow graph exact',len(x),digest(x))
  mods=[m for m in b.order if m=='Shelf4.Flow' or m.startswith('Shelf4.Flow.')]
  b.run([b.lean.with_name('leanchecker'),*mods],label='flow kernel reread')
  print('flow-only diagnostic',len(mods),'flow modules; no older qualification')
 finally:shutil.rmtree(w)
if __name__=='__main__':main()
