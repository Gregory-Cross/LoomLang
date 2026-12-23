from evaluator import *
from pathlib import Path
import json
P=Path(__file__).parent
body=['add',['get',['var','A'],['var','i']],['get',['var','B'],['var','i']]]
def run(mode,grant):
 m=Meter({},grant,trace=True);r=[]
 try:
  if mode=='upfront':m.pay('reserve',3,3)
  for i in range(2):
   m.pay('index',2,1);v=m.ev(body,{'A':(1,2),'B':(3,4),'i':i})
   if mode=='upfront':m.pay('fill',h(v),0)
   elif mode=='builder':m.pay('append.slot',h(v)+1,1)
   r.append(v)
  if mode=='delayed':m.pay('tuple',sum(map(h,r))+len(r)+1,len(r)+1)
  if mode=='builder':m.pay('finish',1,1)
  ret={'kind':'return','result':serial(tuple(r))}
 except Cut as e:ret={'kind':'stop','axis':e.axis,'event':e.event}
 return ret,m
with open(P/'READER-COMPARISON.jsonl','w') as f:
 for mode in ('upfront','builder','delayed'):
  for grant in ((94,11),(100,9)):
   ret,m=run(mode,grant);expected=[94,11] if grant==(94,11) else {'upfront':[58,8],'builder':[89,9],'delayed':[85,8]}[mode]
   print(json.dumps({'mode':mode,'grant':grant,'result':ret,'paid':m.paid,'expected_paid':expected,'exact':m.paid==expected and ret['kind']==('return' if grant==(94,11) else 'stop'),'trace':m.trace},ensure_ascii=False),file=f)
