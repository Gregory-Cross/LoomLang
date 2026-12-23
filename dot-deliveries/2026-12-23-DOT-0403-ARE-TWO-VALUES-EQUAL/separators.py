from model import *
from pathlib import Path
import json
P=Path(__file__).parent
with open(P/'SEPARATORS.jsonl','w') as f:
 for k,b,w in [('early',[3,2],20),('late',[2,3],33)]:
  for mode in ('bool','evidence'):
   g=Graph({'key':2});a=g.build([2,2]);z=g.build(b);m=Meter(g,mode=mode,trace=True);v=m.compare(a,z)
   expected=[w+(3 if mode=='bool' else 8),2 if mode=='bool' else 5];ok=m.paid==expected and m.cmp[0]['path']==[0 if k=='early' else 1]
   print(json.dumps(dict(key=k,mode=mode,paid=m.paid,expected=expected,exact=ok,a=metric(a),b=metric(z),comparison=m.cmp[0]),separators=(',',':')),file=f)
  g=Graph({'key':2});m=Meter(g,mode='bool',grant=(30,2));a=g.build([2,2]);z=g.build(b)
  try:v=m.compare(a,z);r={'kind':'return','out':serial(v)}
  except Cut as e:r={'kind':'stop','axis':e.args[0],'event':m.last}
  print(json.dumps(dict(key=k,mode='bool-cut',grant=[30,2],result=r,paid=m.paid,exact=r['kind']==('return' if k=='early' else 'stop')),separators=(',',':')),file=f)
