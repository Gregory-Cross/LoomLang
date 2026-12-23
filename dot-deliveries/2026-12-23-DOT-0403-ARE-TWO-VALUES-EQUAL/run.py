from model import *
from programs import inp,expected
from pathlib import Path
import json,time,hashlib
P=Path(__file__).parent;pred={(x['task'],x['mode']):x for x in map(json.loads,(P/'PRICE-PREDICTIONS.jsonl').read_text().splitlines())}
(P/'traces').mkdir(exist_ok=True)
with open(P/'RESULTS.jsonl','w') as f:
 for t in expected:
  for m in ('bool','evidence'):
   b=(P/'programs'/f'{t}-{m}.json').read_bytes();d=json.loads(b);g=Graph(d['declarations']);a=inp(g,t);meter=Meter(g,d['definitions'],m,trace=True);start=time.monotonic();r=meter.run(a);sec=time.monotonic()-start;p=pred[t,m]
   s=dict(task=t,mode=m,source_bytes=len(b),source_sha256=hashlib.sha256(b).hexdigest(),result=r,expected=expected[t],value_match=r.get('value')==p['value']==expected[t],price_prediction=p['paid'],price_match=meter.paid==p['paid'],events_prediction=p['events'],events_match=meter.e==p['events'],comparison_match=p['comparisons']==meter.cmp,seconds=round(sec,6),**meter.stats())
   (P/'traces'/f'{t}-{m}.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in meter.trace))
   print(json.dumps(s,separators=(',',':')),file=f,flush=True);print(t,m,meter.paid,s['value_match'],s['price_match'],s['events_match'],s['comparison_match'])
