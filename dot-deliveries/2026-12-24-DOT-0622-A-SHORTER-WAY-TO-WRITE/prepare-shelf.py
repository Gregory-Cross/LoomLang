from pathlib import Path
import sys,json,hashlib,runpy
q=Path(sys.argv[1]).resolve();w=Path(sys.argv[2]).resolve()
r=runpy.run_path(str(q/'inputs/examples/run.py'));base=q/'inputs/examples'
def H(b):return hashlib.sha256(b).hexdigest()
plans=[];out=w/'starts';out.mkdir()
for row in json.loads((base/'catalogue.json').read_text())[:10]:
 n=row['name'];p=base/n;old=(p/'program.json').read_bytes();assert H(old)==row['program_sha256']
 t=json.loads(old);x=json.loads((w/(n+'.template.json')).read_bytes());assert r['raw'](t)==r['raw'](x)
 ansb=(p/'answers.json').read_bytes();assert H(ansb)==row['answers_sha256']
 for a in json.loads(ansb):
  ib=(p/a['input']).read_bytes();assert H(ib)==a['sha256'];inp=json.loads(ib)
  d,b,claim=r['make_start'](t,row['kind'],inp);d2,b2,c2=r['make_start'](x,row['kind'],inp)
  assert b==b2 and claim==c2
  name=n+'-'+Path(a['input']).stem
  (out/(name+'-old.json')).write_bytes(b);(out/(name+'-short.json')).write_bytes(b2)
  plans.append({'name':name,'start_sha':H(b),'bytes':len(b),'old':name+'-old.json','short':name+'-short.json','expected_ending_sha':H(r['raw'](a['ending'])),'expected_paid':a['paid']})
(w/'shelf-plan.json').write_text(json.dumps(plans,indent=2)+'\n');print('byte-identical starts',len(plans))
