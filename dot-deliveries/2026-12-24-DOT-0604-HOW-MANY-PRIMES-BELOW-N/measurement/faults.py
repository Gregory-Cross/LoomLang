import json,sys,copy
from pathlib import Path
from start import P
from measure import run
faults=[('strike','s6',1,'sub',5,2,1),('sieve','s2',1,'eq',5,2,3),('fold','s18',1,'or',4,2,1),('pack','s20',1,'two',2,0,1)]
if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve()
 for f,site,pos,new,n,good,bad in faults:
  m=copy.deepcopy(P);m['program']['definitions'][f]['sites'][site][pos]=new
  for label,d,expect in [('healthy',P,good),('mutant',m,bad)]:
   try:r=run(n,f+'-'+label,expect,ev,lock,program=d)
   except TimeoutError:r=dict(id=f+'-'+label,reason='lock timeout no child')
   print(json.dumps(r),flush=True)
 try:r=run([],'malformed-tuple','truth.0(⟨⟩)',ev,lock)
 except TimeoutError:r=dict(id='malformed-tuple',reason='lock timeout no child')
 print(json.dumps(r),flush=True)
