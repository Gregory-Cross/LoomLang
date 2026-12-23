# Share capture/limit transport only; no prior run invoked.
from pathlib import Path
exec(Path(__file__).with_name('retest.py').read_text().split("with open(P/'RETEST.jsonl'")[0])
with open(P/'EXTRA-MUTANTS.jsonl','w') as log:
 for n,want in [('e04-0',0),('e04-1',9),('e04-2',1),('e04-5',1),('e06-0',7),('e06-1',0),('e06-2',0),('e06-5',7)]:
  d=json.loads((P/'starts'/f'{n}.json').read_bytes())
  defs=d['program']['definitions']
  if n.startswith('e04'):
   defs.clear();defs['main']={'parameters':['p'],'root':'square','sites':{'square':['prim','mul',['a','b']],'a':['length','p1'],'b':['length','p2'],'p1':['local','main.p'],'p2':['local','main.p']}}
  else:defs['pick']['sites']['found']=['literal','seven']
  name='wrong-'+n;b=json.dumps(d,ensure_ascii=False).encode();(out/(name+'.json')).write_bytes(b);r=run(name,b)
  r['match']=r['exit']==0 and r['projection'] is not None and r['projection'].get('result')==want
  print(json.dumps(r,ensure_ascii=False),file=log,flush=True)
