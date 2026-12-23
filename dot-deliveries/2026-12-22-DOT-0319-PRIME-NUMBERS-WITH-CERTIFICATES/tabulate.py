"""Tabulate frozen predictions and original/retry results; never substitute retries."""
import json,sys,pathlib,csv,collections
P=pathlib.Path;HERE=P(__file__).resolve().parent
pred=json.load((HERE/'PREDICTIONS.json').open())
exp={(x['id'],x['edition']):x for x in pred}
actual=[json.loads(l) for p in sorted(HERE.glob('E*-RESULTS-*.jsonl')) for l in p.open()]
retry=[json.loads(l) for p in sorted(HERE.glob('E*-RETRY-*.jsonl')) for l in p.open()]
lookup={(x['id'],x['edition'],x['observer']):x for x in actual}
assert len(actual)==len(lookup)
with (HERE/'PRICE-TABLE.tsv').open('w',newline='') as f:
 w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['id','n','group','edition','observer','oracle','model_status','model_W','model_C','model_events','attempt','run_status','W','C','events','matches','reason','bytes','stdout_sha256'])
 for p in pred:
  for observer in ['ordinary']+(['linked-exact'] if p['id'] in ('p7','composite15','unknown17') else []):
   r=lookup.get((p['id'],p['edition'],observer),{})
   w.writerow([p['id'],p['n'],p['group'],p['edition'],observer,p['oracle'],p['status'],*p['paid'],p['events'],'initial',r.get('status','NOT RUN'),*(r.get('paid') or [None,None]),r.get('events'),r.get('matches'),r.get('incomplete'),r.get('stdout_bytes'),r.get('stdout_sha256')])
 for r in retry:
  p=exp[r['id'],r['edition']]
  w.writerow([p['id'],p['n'],p['group'],p['edition'],r['observer'],p['oracle'],p['status'],*p['paid'],p['events'],'separate retry',r['status'],*(r.get('paid') or [None,None]),r.get('events'),r['matches'],r.get('incomplete'),r.get('stdout_bytes'),r.get('stdout_sha256')])
for ed in (3,4):
 a=[x for x in actual if x['edition']==ed];r=[x for x in retry if x['edition']==ed]
 print('E',ed, 'initial', len(a),collections.Counter((x['observer'],x['group'],x['matches']) for x in a),'retry',[(x['id'],x['status'],x.get('incomplete'),x['matches']) for x in r]);print('incomplete',[(x['id'],x['observer'],x.get('incomplete'),x.get('stdout_bytes')) for x in a if not x['matches']]);print('largest matching n',max((x['n'] for x in a if x['matches'] and x['status']=='prime'),default=None));print('selected',[(x['id'],x['observer'],x.get('paid'),x.get('events'),x['matches']) for x in a if x['id'] in ('p7','composite15','unknown17')])
