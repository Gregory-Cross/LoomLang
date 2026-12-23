from pathlib import Path
import hashlib,json,subprocess
P=Path(__file__).parent;Q=P.parent;D=next((Q/'inputs/dot-deliveries').glob('*0302*'));repo=Q.parent/'public-queue-r4/repo.git';base='49c09ddd647938657351d35596f18ebc79bb8036'
def sha(b):return hashlib.sha256(b).hexdigest()
for x in json.loads((D/'evaluator/DEPENDENCIES.json').read_bytes())['files']:
 p=x['path']
 if not(p=='reference/ocaml/run.py' or p.startswith('reference/ocaml/src/')):continue
 b=subprocess.check_output(['git','--git-dir='+str(repo),'show',base+':'+p]);assert len(b)==x['bytes'] and sha(b)==x['sha256'];print(p,sha(b),len(b))
 if p=='reference/ocaml/run.py':
  q=Q/'helper-source';q.mkdir(exist_ok=True);(q/'run.py').write_bytes(b)
image=Q.parent/'workshop-base356/build/evaluator';b=image.read_bytes();assert sha(b)=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad';print('image',sha(b),len(b))
