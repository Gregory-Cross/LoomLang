import json,copy,sys
from pathlib import Path
from start import P
from measure import run
def prims(p,f,op):return [r for r in p['program']['definitions'][f]['sites'].values() if r[:2]==['prim',op]]
def mutate(f):
 p=copy.deepcopy(P);sites=p['program']['definitions'][f]['sites']
 if f=='step':
  a,=prims(p,f,'and');b,=prims(p,f,'or');a[1],b[1]='or','and'
 if f=='bad':
  r,=prims(p,f,'or');r[1]='and'
 if f=='find':
  r,=[r for r in sites.values() if r==['local','find.lo']][:1];r[:]=['literal','zero']
 if f=='valid':
  r=next(r for r in sites.values() if r[:2]==['call','lt']);r[1]='eq'
 return p
if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve()
 for f,v in [('step',[2,[[0,1]]]),('bad',[2,[]]),('find',[2,[]]),('valid',[2,[[0,1]]])]:
  for variant,p in [('healthy',P),('mutant',mutate(f))]:
   try:r=run(v,f+'-'+variant,None,ev,lock,program=p)
   except TimeoutError:r=dict(id=f+'-'+variant,reason='lock timeout no child')
   print(json.dumps(r),flush=True)
 for i,v in enumerate([[4,[[0,0]]],[4,[[0,4]]],[4,[[2,1]]],[4,[[0]]]]):
  try:r=run(v,'malformed-'+str(i),None,ev,lock)
  except TimeoutError:r=dict(id='malformed-'+str(i),reason='lock timeout no child')
  print(json.dumps(r),flush=True)
