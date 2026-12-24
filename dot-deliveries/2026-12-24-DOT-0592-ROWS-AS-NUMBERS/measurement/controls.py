"""Frozen finite malformed, wrong-certificate and empty-dimension controls."""
from grid import matrices,ARMS,input_for,doc,enc
from measure import run
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parent
def cases():
 sat,unsat=[z for z in matrices() if z[0]==4]
 n,m,_,R,x=sat
 bit=next(i for i in range(n) if any((r>>i)&1 for r in R))
 for arm in ARMS:
  def make(k,source,inp,expect):
   n,m,mode,rows,w=source
   return k,arm,doc(arm,n,m,mode,rows,w,name=f'ctrl-{k}-{arm}',inp=inp),expect
  yield make('bad-SAT',sat,input_for(arm,n,m,'SAT',R,x^(1<<bit)),False)
  n,m,mode,U,y=unsat
  yield make('bad-UNSAT',unsat,input_for(arm,n,m,'UNSAT',U,0),False)
  n,m,_,R,x=sat;v=list(input_for(arm,n,m,'SAT',R,x))
  if arm=='packed-e4':v[1]=(R[0]|(1<<(n+1)),*R[1:])
  else:v[1]=(v[1][0]+(1,),*v[1][1:])
  yield make('wide-row',sat,tuple(v),False)
  v=list(input_for(arm,n,m,'SAT',R,x))
  v[3]=x|(1<<n) if arm=='packed-e4' else v[3]+(1,)
  yield make('wide-witness',sat,tuple(v),False)
  v=list(input_for(arm,n,m,'SAT',R,x));v[0]=()
  yield make('wrong-kind-n',sat,tuple(v),False)
  v=list(input_for(arm,n,m,'SAT',R,x));v[1]=2
  yield make('wrong-kind-graph',sat,tuple(v),False)
  v=list(input_for(arm,n,m,'SAT',R,x));v[2]=2
  yield make('bad-mode',sat,tuple(v),False)
  v=list(input_for(arm,n,m,'SAT',R,x));v[1]=((),*v[1][1:]) if arm=='packed-e4' else (0,*v[1][1:])
  yield make('wrong-kind-row',sat,tuple(v),False)
  for n,m,mode,R,x,expect,k in [(0,0,'SAT',[],0,True,'empty-SAT'),(0,0,'UNSAT',[],0,False,'empty-UNSAT'),(0,1,'UNSAT',[1],1,True,'zero-vars-inconsistent')]:
   yield make(k,(n,m,mode,R,x),input_for(arm,n,m,mode,R,x),expect)
if __name__=='__main__':
 import sys
 if sys.argv[1]=='freeze':
  h=hashlib.sha256();n=0
  for k,arm,d,expect in cases():h.update(enc(d)+b'\n');n+=1
  print(n,h.hexdigest());sys.exit()
 with (ROOT/'CONTROLS.jsonl').open('w') as f:
  for k,arm,d,expect in cases():
   mode=d['start']
   expected='linear.1(⟨⟩)' if k=='zero-vars-inconsistent' else 'linear.0(⟨⟩)' if expect else 'truth.0(⟨⟩)'
   z=run(arm,d,expected)
   z['control']=k;z['expect_accept']=expect
   z['accept']=z['complete'] and z['result'] in ('linear.0(⟨⟩)','linear.1(⟨⟩)')
   z['control_pass']=z['complete'] and (z['matches_expected'] if expect else not z['accept'])
   f.write(json.dumps(z,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
   print(k,arm,z['control_pass'],z['result'],z['reason'],flush=True)
