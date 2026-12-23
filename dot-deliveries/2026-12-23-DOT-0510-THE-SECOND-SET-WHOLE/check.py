import json,pathlib,sys,collections,gzip,hashlib,resource
from model import Eval,Unsupported,Stop
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
q=pathlib.Path(__file__).resolve().parent.parent;p=q/'delivery';s=p/'second-set';h=lambda b:hashlib.sha256(b).hexdigest()
def safe(d):
 if d.get('context',{}).get('descriptors',{}).get('profile') not in ('a3a-pair','a3b-pair'):return False
 if any('root' not in x or any(z[0] not in ('local','literal','let','get','length','tuple','case','call','prim') for z in x['sites'].values()) for x in d['program']['definitions'].values()):return False
 return True
def summary(r):
 return {k:v for k,v in r.items() if k!='events'}
def project(r,o):
 out={k:r[k] for k in ('result','stop') if k in r}
 if o=='linked-exact':out.update(selected_debit=r['selected_debit'],available=r['available'])
 return out
new=[];all_d=[]
for name,dig in json.loads((s/'selection.json').read_text()).items():
 raw=(s/'documents'/name).read_bytes();assert h(raw)==dig;d=json.loads(raw);r=Eval(d).run()
 assert safe(d);n=d['start'];reason=json.loads((s/'reasons.json').read_text())[n]
 ans={o:project(r,o) for o in ('ordinary','linked-exact')}
 new.append(dict(name=n,document_sha256=dig,reason=reason,answers=ans,total=r['total'],events=len(r['events']),formed=r['formed']))
 all_d.append((n,d,r))
(s/'expected.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in new))
# frozen subset: baseline comparison against sealed actual outputs, not reference implementation.
tests=q/'inputs/compiler/m2/editions/E3/tests';docs={};elig={};mismatch=[];skips=collections.Counter()
for l in gzip.open(tests/'records.jsonl.gz','rt'):
 name,o,raw=json.loads(l)
 if o not in ('ordinary','linked-exact'):continue
 if name not in docs:
  try:docs[name]=json.loads((tests/'documents'/f'{name}.json').read_text())
  except Exception:docs[name]=None
 d=docs[name]
 try:
  if d is None or not safe(d):skips['outside syntax subset']+=1;continue
  # model does not predict admission and host resource limits; pre-entry results have no projection.
  last=json.loads(raw.rstrip('\n').split('\n')[-1])
  if last.get('kind')!='public-projection' or 'failure' in last['projection']:skips['outside completed-result domain']+=1;continue
  r=Eval(d).run()
  got=project(r,o);expected={k:v for k,v in last['projection'].items() if k in ('result','stop','selected_debit','available')}
  if got!=expected:mismatch.append({'name':name,'observer':o,'reason':'model projection differs'});continue
  elig.setdefault(name,{'doc':d,'obs':[],'base':r})['obs'].append(o)
 except (KeyError,ValueError,TypeError,IndexError,Unsupported,Stop,RecursionError):skips['model unsupported']+=1
# count all frozen supported matches, mismatch disclosed separately; no full qualification.
(p/'MODEL-BASELINE.json').write_text(json.dumps({'matching_observations':sum(len(x['obs']) for x in elig.values()),'matching_docs':len(elig),'mismatch':mismatch,'skips':dict(skips)},indent=2)+'\n')
rows=[]
for f in range(1,13):
 fkill=[];skill=[];errors=0
 for n,i in elig.items():
  try:
   mut=Eval(i['doc'],f).run()
   # exact normalized event list only model-v-model, not full wire.
   if mut!=i['base']:fkill.append(n)
  except Exception:errors+=1;fkill.append(n)
 for n,d,r in all_d:
  try:
   if Eval(d,f).run()!=r:skill.append(n)
  except Exception:errors+=1;skill.append(n)
 rows.append({'fault':f,'frozen_model_matches_denominator':len(elig),'frozen_detected':fkill,'second_model_denominator':len(all_d),'second_detected':skill,'model_exceptions':errors})
(p/'MODEL-MUTANTS.json').write_text(json.dumps(rows,indent=2)+'\n');print(len(new),len(elig),len(mismatch),[(r['fault'],len(r['frozen_detected']),len(r['second_detected'])) for r in rows])
