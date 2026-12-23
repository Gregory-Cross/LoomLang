from loops import *
from programs import *
from pathlib import Path
import json
P=Path(__file__).parent
class ScanMeter(LoopMeter):
 def ev(self,e,env):
  if e[0]!='scan':return super().ev(e,env)
  _,idx,nexp,seed,update,emit=e;n=self.ev(nexp,env)
  v=self.ev(seed,env) if seed is not None else None
  if type(n)!=int:self.pay('for.wrong',h(n)+1,0);return NONE
  row=[];b=None
  if emit is not None:
   b=self.builder_count+1;self.pay('table.reserve',n+1,n+1,{'builder':b,'n':n});self.builder_count=b
   if n>self.maxrow:raise Limit('row model ceiling')
  for i in range(n):
   self.pay('table.index' if emit is not None else 'for.turn',1+bits(i),bits(i),{'index':i})
   local=dict(env,**{idx:i});old=v
   if seed is not None:local['s']=v
   try:
    vv=self.ev(update,local) if update is not None else None
    if emit is not None:
     local['next']=vv;z=self.ev(emit,local);self.pay('table.fill',h(z),0);row.append(z)
    if seed is not None:v=vv
    self.note({'kind':'scan-update','old':serial(old),'new':serial(v),'index':i})
   except (Cut,Failure,Limit):
    self.note({'kind':'scan-abandon','old':serial(old),'filled':len(row),'index':i});raise
  if emit is None:return v
  result=tuple(row);self.note({'kind':'scan-finalize','row':serial(result)})
  if seed is None:return result
  self.pay('tuple',h(v)+h(result)+3,3);return (v,result)
def d(e):return {'main':F('n',e)}
def ledger(m):return [(x['event'],x['request'],x['debit'],x['after']) for x in m.trace if x.get('kind')=='event']
with open(P/'UNIFY-RESULTS.jsonl','w') as f:
 for tag,base,scan,n,grant,expected in [
 ('table',['table','i',V('n'),V('i')],['scan','i',V('n'),None,None,V('i')],2,(13,5),[13,5]),
 ('carry',['for','i','s',V('n'),L(7),A(V('s'),L(1))],['scan','i',V('n'),L(7),A(V('s'),L(1)),None],1,(39,5),[39,5])]:
  a=LoopMeter(d(base),grant,trace=True);x=a.run(n);b=ScanMeter(d(scan),grant,trace=True);y=b.run(n)
  print(json.dumps({'key':tag,'expected_paid':expected,'paid':b.paid,'r':y,'exact':x==y and ledger(a)==ledger(b) and b.paid==expected,'original':a.trace,'scan':b.trace},separators=(',',':')),file=f)
 e=['scan','i',V('n'),L(0),A(V('s'),V('i')),V('next')]
 for tag,g,p,k in [('full',(109,15),[109,15],'return'),('last-W',(108,15),[103,12],'stop'),('last-C',(109,14),[103,12],'stop'),('fill-cut',(66,15),[66,8],'stop')]:
  m=ScanMeter(d(e),g,trace=True);r=m.run(3)
  ok=m.paid==p and r['kind']==k and (r.get('result')==['tuple',3,['tuple',0,1,3]] if k=='return' else r['event']['event']==('table.fill' if tag=='fill-cut' else 'tuple'))
  if tag=='fill-cut':ok=ok and m.trace[-1]=={'kind':'scan-abandon','old':0,'filled':1,'index':1}
  print(json.dumps({'key':tag,'grant':g,'expected_paid':p,'paid':m.paid,'r':r,'exact':ok,'scan':m.trace},separators=(',',':')),file=f)
