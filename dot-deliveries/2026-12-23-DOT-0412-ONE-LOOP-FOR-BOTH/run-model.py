from unified import *
from tasks import ROWS
from pathlib import Path
import json
P=Path(__file__).parent
def un(v):
 return v if type(v)==int else tuple(un(x) for x in v[1:]) if v[0]=='tuple' else v
def chain(v):
 a=[]
 while v:a.append(v[0]);v=v[1]
 return tuple(a)
pr={(r['task'],r['mode']):r for r in map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines())}
for p in sorted((P/'programs').glob('*.json')):
 d=json.loads(p.read_text());m=Unified(d['definitions'],trace=True);r=m.run(pack(d['input']));k=(d['task'],d['mode']);q=pr[k];v=un(r['result']);v=chain(v) if k[1]=='E3' and k[0] in ROWS else v
 assert v==pack(q['result']) and m.paid==[q['W'],q['C']] and m.events==q['E'],(p,q,r,m.paid,m.events)
 print(json.dumps(dict(task=k[0],mode=k[1],result=v,W=m.paid[0],C=m.paid[1],E=m.events,match=True)))
