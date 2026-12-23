"""Derive known-pair Quote, check and deficit fields from frozen requests and pre-balances."""
from pathlib import Path
import json,hashlib,sys,collections
Q=Path(sys.argv[1]);W=Q/'work';e={a['id']:a['expected'] for a in map(json.loads,(W/'panel/EXPECTED.jsonl').open())};counts=collections.Counter();results=[]
for i in map(json.loads,(W/'raw-index.jsonl').open()):
 raw=(W/'raw'/(i['id']+'-'+i['observer']+'.jsonl')).read_bytes();assert hashlib.sha256(raw).hexdigest()==i['stdout_sha'];ev=[x for x in map(json.loads,raw.splitlines()) if x['kind']=='private-event'];assert len(ev)==len(e[i['id']]['events'])
 for a,p in zip(ev,e[i['id']]['events']):
  if p['request'] is None:continue
  req=p['request'];bal=p['before'];d=[max(0,x-y) for x,y in zip(req,bal)];check=[x for x in a['fragments'] if x['phase'] in ('WorkCheck','PairCheck')];quote=[x for x in a['fragments'] if x['phase']=='Quote'];assert len(quote)==len(check)==1
  want={'requested':req,'deficits':d};actual={'requested':quote[0]['requested'],'deficits':a['deficits']}
  if req[1]==0:want['WorkCheck']=[req[0]<=bal[0]];actual[check[0]['phase']]=[check[0].get('affordable')];counts['WorkCheck']+=1
  else:want['PairCheck']=[req[0]<=bal[0],req[1]<=bal[1]];actual[check[0]['phase']]=[check[0].get('work_affordable'),check[0].get('construction_affordable')];counts['PairCheck']+=1
  results.append({'id':i['id'],'observer':i['observer'],'site':p['site'],'visit':p['visit'],'match':want==actual})
print(json.dumps({'counts':dict(counts),'checked':len(results),'matches':sum(x['match'] for x in results),'failures':[x for x in results if not x['match']]},indent=2));assert all(x['match'] for x in results)
