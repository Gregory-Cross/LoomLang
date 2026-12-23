from loops import *
from programs import *
import json
P=Path(__file__).parent
def reader(mode):
 x=V('p');r={'rem':rem()}
 if mode=='self':
  r['g']=F('u v',Q(CMP(V('v'),L(0)),'order',2,C('g',V('v'),C('rem',V('u'),V('v'))),V('u')))
  r['main']=F('p',B('x',G(x,0),B('y',G(x,1),C('g',V('x'),V('y')))))
 else:
  s=V('s');step=B('u',G(s,0),B('v',G(s,1),T(V('v'),C('rem',V('u'),V('v')))))
  if mode=='count':
   body=B('u',G(s,0),B('v',G(s,1),Q(CMP(V('v'),L(0)),'order',2,T(V('v'),C('rem',V('u'),V('v'))),s)))
   loop=['for','i','s',G(x,1),x,body]
  else:loop=['while','s',x,CMP(G(s,1),L(0)),'order',2,step]
  r['main']=F('p',B('state',loop,G(V('state'),0)))
 return r
bounds={'self':[2277,138],'count':[2324,160],'while':[2365,150]}
with open(P/'READER-COMPARISON.jsonl','w') as f:
 for m in ('self','count','while'):
  d=reader(m);model=LoopMeter(d,tuple(bounds[m]),trace=True);r=model.run((6,4))
  exact=r['kind']=='return' and r['result']==2 and all(x<=y for x,y in zip(model.paid,bounds[m]))
  print(json.dumps({'mode':m,'program':d,'result':r,'paid':model.paid,'events':model.events,'bound':bounds[m],'within_bound':exact,'hand_exact_A':model.paid==[360,21] and model.events==62 if m=='self' else None,'turns':model.turns,'trace':model.trace},separators=(',',':')),file=f)
  print(m,model.paid,model.events,exact)
# Repeat only explicit incomplete cap control, no higher cap.
from controls import direct
k,d,a,g,kind,paid,e=direct()[-1];m=LoopMeter(d,g,cap=5,trace=True);r=m.run(a)
(P/'CAP-RECHECK.json').write_text(json.dumps({'key':k,'result':r,'paid':m.paid,'expected':[6,1],'actual_match':r['kind']=='incomplete' and m.paid==[6,1],'semantic_pass':False,'trace':m.trace},separators=(',',':'))+'\n')
