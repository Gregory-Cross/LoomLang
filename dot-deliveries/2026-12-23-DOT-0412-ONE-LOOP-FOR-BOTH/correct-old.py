"""Recheck 0392 count invoice and 0396 wrong-kind/unused parameter corrections on exact old AST."""
from pathlib import Path
from loops import *
import json,copy
P=Path(__file__).parent
class FixedTable(Meter):
 def ev(self,e,env):
  if e[0]!='table':return super().ev(e,env)
  n=self.ev(e[2],env);self.pay('table.count',h(n)+1,0)
  if type(n)!=int:return NONE
  # Use inherited implementation on a synthetic already-obtained count reference; intercepted special expression costs zero.
  return super().ev(['table',e[1],['obtained',n],e[3]],env)
class RepairedTable(FixedTable):
 def ev(self,e,env):
  if e[0]=='obtained':return e[1]
  return super().ev(e,env)
class FixedLoop(LoopMeter):
 def ev(self,e,env):
  if e[0]=='for':
   _,i,s,ne,seed,body=e
   n=self.ev(ne,env);v=self.ev(seed,env)
   if type(n)!=int:return NONE
   # handle paid turns without repeating already-obtained operands.
   self.loopid+=1;lid=self.loopid;self.turns[lid]=0
   for j in range(n):
    self.pay('for.turn',1+bits(j),bits(j),{'loop':lid,'index':j});self.turns[lid]+=1
    v=self.ev(body,dict(env,**{i:j,s:v}))
   return v
  return super().ev(e,env)
def drop(d):
 d=copy.deepcopy(d)
 targets={k for k in ('drive','inner') if k in d}
 for k in targets:assert d[k]['params'][-1]=='limit';d[k]['params'].pop()
 def walk(x):
  if type(x)==list:
   if x and x[0]=='call' and x[1] in targets:return [x[0],x[1],*[walk(a) for a in x[2:-1]]]
   return [walk(a) for a in x]
  if type(x)==dict:return {k:walk(v) for k,v in x.items()}
  return x
 return walk(d)
for n in ('0392','0396'):
 src=next((P.parent/'inputs'/'dot-deliveries').glob('*-'+n+'-*'))
 pred={(r['task'],r['mode']):r for r in map(json.loads,(src/'PRICE-PREDICTIONS.jsonl').read_text().splitlines())}
 for f in sorted((src/'programs').glob('*.json')):
  d=json.loads(f.read_text());k=d['task'],d['mode'];old=Meter(d['definitions'],trace=True) if n=='0392' else LoopMeter(d['definitions'],trace=True);v=old.run(pack(d['input']))
  assert old.paid==pred[k]['paid'],(n,k,old.paid,pred[k])
  if n=='0392':
   extra=sum(bits(r['meta']['n'])+1 for r in old.trace if r.get('event')=='table.reserve')
   m=RepairedTable(d['definitions']);z=m.run(pack(d['input']));assert v==z and m.paid==[old.paid[0]+extra,old.paid[1]]
   print(json.dumps(dict(study=n,task=k[0],mode=k[1],old=old.paid,new=m.paid,extra=extra,match=True)))
  else:
   m=FixedLoop(d['definitions']);z=m.run(pack(d['input']));assert v==z and old.paid==m.paid
   if k[1] in ('self','while'):
    b=LoopMeter(drop(d['definitions']));u=b.run(pack(d['input']));assert u==z
    print(json.dumps(dict(study=n,task=k[0],mode=k[1],old=old.paid,new=b.paid,match=True)))
   else:print(json.dumps(dict(study=n,task=k[0],mode=k[1],old=old.paid,new=m.paid,match=True)))
# Wrong-kind and grant controls (two operands and one entry paid).
d={'main':{'params':['x'],'body':['for','i','s',['var','x'],['lit',7],['var','s']]}}
for W in (3,4,5):
 old=LoopMeter(d,grant=(W,0));a=old.run(());m=FixedLoop(d,grant=(W,0));v=m.run(());assert v['kind']=='return' and m.paid==[3,0]
 print(json.dumps(dict(study='0396-wrong',grant=[W,0],old=a['kind'],old_paid=old.paid,new=v['kind'],new_paid=m.paid,match=True)))
