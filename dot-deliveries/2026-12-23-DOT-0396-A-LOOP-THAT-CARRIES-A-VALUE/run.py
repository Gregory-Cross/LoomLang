from loops import *
from pathlib import Path
from programs import fixtures
import json,time,hashlib
P=Path(__file__).parent
pred={(x['task'],x['mode']):x for x in map(json.loads,(P/'PRICE-PREDICTIONS.jsonl').read_text().splitlines())}
def unpack(v):
 if type(v)==int:return v
 if v[0]=='tuple':return [unpack(x) for x in v[1:]]
 if v[0]=='case':return [v[1],v[2],unpack(v[3])]
 raise ValueError(v)
(P/'traces').mkdir(exist_ok=True)
with open(P/'RESULTS.jsonl','w') as f:
 for t,(arg,expected) in fixtures.items():
  for mode in ('self','count','while'):
   p=P/'programs'/f'{t}-{mode}.json';b=p.read_bytes();d=json.loads(b);m=LoopMeter(d['definitions'],trace=True);t0=time.monotonic();r=m.run(pack(d['input']));sec=time.monotonic()-t0
   e=pred[(t,mode)];got=unpack(r['result']) if r['kind']=='return' else None
   a={'task':t,'mode':mode,'source_sha256':hashlib.sha256(b).hexdigest(),'source_bytes':len(b),'result':r,'expected':expected,'value_match':got==expected==e['value'],'price_prediction':e['paid'],'price_match':e['paid']==m.paid,'events_prediction':e['events'],'events_match':m.events==e['events'],'peak_logical_call_depth':m.peak,'turns':dict(m.turns),'seconds':round(sec,6),**m.report()}
   tr=P/'traces'/f'{t}-{mode}.jsonl';tr.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in m.trace))
   print(json.dumps(a,separators=(',',':')),file=f,flush=True)
   print(t,mode,m.paid,a['value_match'],a['price_match'],a['events_match'])
