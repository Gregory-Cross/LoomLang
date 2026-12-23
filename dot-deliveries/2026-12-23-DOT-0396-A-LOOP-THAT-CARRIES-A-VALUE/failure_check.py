from loops import *
from programs import *
from pathlib import Path
import json
P=Path(__file__).parent
f={'params':['v'],'rules':[{'patterns':[['con','option',1,[['var','x']]]],'body':V('x')}]}
cases=[
 ('count-fail',['for','i','s',V('n'),L(7),C('f',V('s'))],1,[7,1],'failure'),
 ('while-fail',['while','s',L(7),K(2),'order',2,C('f',V('s'))],0,[6,0],'failure'),
 ('self-fail',Q(K(2),'order',2,C('main',C('f',V('n'))),V('n')),7,[4,0],'failure'),
 ('while-wrong',['while','s',L(7),L(7),'order',2,V('s')],0,[3,0],'return')]
with open(P/'FAILURE-RESULTS.jsonl','w') as o:
 for k,b,n,p,kind in cases:
  m=LoopMeter({'main':F('n',b),'f':f},trace=True);r=m.run(n)
  ok=r['kind']==kind and m.paid==p and (r.get('definition')=='f' and r.get('args')==['tuple',7] if kind=='failure' else r.get('result')==serial(NONE))
  if kind=='failure':ok=ok and not any(x.get('kind') in ('carry-update','activation-replaced-model') for x in m.trace)
  print(json.dumps({'key':k,'result':r,'paid':m.paid,'expected':p,'exact':ok,'trace':m.trace},separators=(',',':')),file=o)
  print(k,ok,m.paid)
