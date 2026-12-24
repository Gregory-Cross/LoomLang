import json,sys,copy
from pathlib import Path
from start import P
from measure import run
FAULTS=[('width','s30',1,'and',[1,4,[17],[0],1,0]),('membership','s61',1,'loop.s10',[1,2,[1],[1],1,0]),('unique','s68',1,'loop.A',[2,1,[1,1],[0,0],0,1]),('unmatched','s103',1,'n1',[1,0,[0],[0],1,0])]
if __name__=='__main__':
 ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve()
 for name,site,pos,new,x in FAULTS:
  m=copy.deepcopy(P['packed']);m['program']['definitions']['loop']['sites'][site][pos]=new
  for label,d,e in [('healthy',P['packed'],0),('mutant',m,1)]:
   try:r=run('packed',{},name+'-'+label,e,ev,lock,override=x,program=d)
   except TimeoutError:r=dict(id=name+'-'+label,reason='lock timeout no child')
   print(json.dumps(r),flush=True)
 for k,x in enumerate([[1,4,[17],[0],1,0],[1,4,[1],[5],1,0],[1,4,[1],[0],3,0],[1,4,[1],[0],1,16]]):
  try:r=run('packed',{},'malformed-'+str(k),0,ev,lock,override=x)
  except TimeoutError:r=dict(id='malformed-'+str(k),reason='lock timeout no child')
  print(json.dumps(r),flush=True)
