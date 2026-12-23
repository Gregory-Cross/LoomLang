"""Page-derived literal binding-prefix and bare-none origin checks on immutable raw captures."""
from pathlib import Path
import hashlib,json,sys
Q=Path(sys.argv[1]);W=Q/'work';SHA=lambda b:hashlib.sha256(b).hexdigest();expected={x['id']:x['expected'] for x in map(json.loads,(W/'panel/EXPECTED.jsonl').open())};rows=[]
for i in map(json.loads,(W/'raw-index.jsonl').open()):
 id=i['id'];o=i['observer'];raw=(W/'raw'/(id+'-'+o+'.jsonl')).read_bytes();assert SHA(raw)==i['stdout_sha'];rr=[json.loads(x) for x in raw.split(b'\n') if x];bymap={}
 for h in expected[id].get('rules',[]):
  if h['selection']=='matched':
   for b in h['selected']['substitution']:bymap[h['callee_activation'],b[0]]=(h['prefix'],b[1])
 for r in rr:
  if r.get('kind')=='private-event' and r.get('event')=='local':
   s=r['source'];key=(r['activation'],s['binder'])
   if key in bymap:
    p,v=bymap[key];want={'bound_at_prefix':p,'reference':v};got={k:s.get(k) for k in want};rows.append({'id':id,'observer':o,'site':r['site'],'activation':r['activation'],'binder':s['binder'],'kind':'local-rule-binding','expected':want,'actual':got,'match':want==got})
  if id.startswith('R23') and r.get('transition')=='rule-selection':
   origin={'activation':1,'definition':'main','occurrence':'x1','origin':'Q-CaseNone','site':'main.x1','visit':1};paid={'activation':1,'commit_ordinal':2,'definition':'main','occurrence':'subj','site':'main.subj','visit':1}
   want={'origin':origin,'paid_event':paid};got={k:r['ready_arguments'][0].get(k) for k in want};rows.append({'id':id,'observer':o,'site':r['site'],'kind':'bare-none-ready','expected':want,'actual':got,'match':want==got})
   if r['selection']=='matched':
    want={'argument_origin':origin,'argument_paid_event':paid};got={k:r['selected']['substitution'][0].get(k) for k in want};rows.append({'id':id,'observer':o,'site':r['site'],'kind':'bare-none-substitution','expected':want,'actual':got,'match':want==got})
print(json.dumps(rows,ensure_ascii=False,indent=2));assert all(r['match'] for r in rows)
