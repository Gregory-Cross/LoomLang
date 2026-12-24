"""Reconstruct exact starts and their page classes, compare previous bound shelf ledger."""
import pathlib,sys,json,hashlib,importlib.util
from judge import judge
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
sp=importlib.util.spec_from_file_location('shelf_runner',T/'examples/run.py');sr=importlib.util.module_from_spec(sp);sp.loader.exec_module(sr)
prior={}
for p in q.glob('inputs/dot-deliveries/*0597*/logs/shelf-model.jsonl'):
 for r in map(json.loads,p.open()):
  if r['primary']:prior[r['start_sha']]=r
for r in json.loads((T/'examples/catalogue.json').read_text()):
 p=T/'examples'/r['name'];t,_=sr.read(p/'program.json',r['program_sha256']);ans,_=sr.read(p/'answers.json',r['answers_sha256'])
 for a in ans:
  x,_=sr.read(p/a['input'],a['sha256']);d,b,_=sr.make_start(t,r['kind'],x,r.get('profile','a3b-pair'));h=H(b);z=prior[h]
  print(json.dumps(dict(name=r['name'],input=a['input'],start_sha=h,ordinary=judge(b)['kind'],linked_exact=judge(b,'linked-exact')['kind'],prior_status=z['status'],prior_text_sha=z.get('text_sha'),prior_ending_match=z.get('ending_match'),prior_paid_match=z.get('paid_match'))),flush=True)
