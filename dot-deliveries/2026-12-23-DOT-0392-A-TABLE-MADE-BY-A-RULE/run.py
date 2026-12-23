from evaluator import *
from programs import fixtures
from pathlib import Path
import json,time,hashlib
P=Path(__file__).parent
def chain(v):
 out=[]
 while v!=():
  assert type(v)==tuple and len(v)==2;out.append(v[0]);v=v[1]
 return tuple(out)
def unser(x):
 if type(x)==int:return x
 if x[0]=='tuple':return tuple(map(unser,x[1:]))
 if x[0]=='case':return Case(x[1],x[2],unser(x[3]))
 raise ValueError(x)
def normalize(task,mode,v):
 if mode=='chain':
  a=chain(v)
  return tuple(chain(x) for x in a) if task=='matrix' else a
 return v
if __name__=='__main__':
 pred={(x['task'],x['mode']):x['paid'] for x in map(json.loads,(P/'PRICE-PREDICTIONS.jsonl').read_text().splitlines())}
 (P/'traces').mkdir(exist_ok=True)
 with open(P/'RESULTS.jsonl','w') as f:
  for task,(arg,expected) in fixtures.items():
   for mode in ['chain','append','table']:
    path=P/'programs'/f'{task}-{mode}.json';b=path.read_bytes();d=json.loads(b)
    m=Meter(d['definitions'],trace=True);t=time.monotonic();r=m.run(pack(d['input']));sec=time.monotonic()-t
    got=normalize(task,mode,unser(r['result'])) if r['kind']=='return' else None
    # independent stable-sort evidence check (all indices cover input, values correspond, stable ties)
    evidence=True
    if task=='sort' and got is not None:
     evidence=sorted(i for _,i in got)==list(range(len(arg))) and all(arg[i]==v for v,i in got) and all(got[i]<got[i+1] for i in range(len(got)-1))
    row={'task':task,'mode':mode,'source_bytes':len(b),'source_sha256':hashlib.sha256(b).hexdigest(),'source_nodes':sum(1 for _ in str(d['definitions']).split('['))-1,'result':r,'normalized':serial(got) if got is not None else None,'expected':serial(pack(expected)),'value_match':got==pack(expected),'price_prediction':pred[(task,mode)],'price_match':pred[(task,mode)]==m.paid,'evidence_match':evidence,'seconds':round(sec,6),**m.report()}
    tr=P/'traces'/f'{task}-{mode}.jsonl';tr.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in m.trace))
    print(json.dumps(row,ensure_ascii=False,separators=(',',':')),file=f,flush=True)
    print(task,mode,m.paid,row['value_match'],row['price_match'],row['evidence_match'])
