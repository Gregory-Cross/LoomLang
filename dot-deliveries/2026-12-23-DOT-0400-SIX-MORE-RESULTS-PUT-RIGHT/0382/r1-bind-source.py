from pathlib import Path
import json,hashlib,subprocess
d=Path(__file__).resolve().parent;R=d.parents[2]
base_old='49c09ddd647938657351d35596f18ebc79bb8036'
base_new='dcb7e1195994d6e46c964d49a40f652890a6df68'
# Prior evaluator lock manifest is itself bound by the card's workshop packet.
f=next((d.parent.parent/'inputs/dot-deliveries').glob('*0302*/evaluator/DEPENDENCIES.json'))
items=json.load(open(f))['files']
rows=[]
repo=R/'public-queue-r4/repo.git'
for x in items:
 p=x['path']
 if not(p=='reference/ocaml/run.py' or p.startswith('reference/ocaml/src/')):continue
 def at(b):
  a=subprocess.check_output(['git','--git-dir='+str(repo),'show',b+':'+p])
  return dict(bytes=len(a),sha256=hashlib.sha256(a).hexdigest())
 old=at(base_old);new=at(base_new)
 assert old['sha256']==x['sha256'] and old['bytes']==x['bytes'],p
 rows.append(dict(path=p,expected=x['sha256'],old=old,new=new,base_equal=old==new))
assert len(rows)==19
exe=R/'workshop-base356/build/evaluator';h=hashlib.sha256(exe.read_bytes()).hexdigest()
assert h=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
print(json.dumps(dict(old=base_old,current=base_new,source_locks=rows,binary_sha256=h,base_equal=sum(r['base_equal'] for r in rows)),indent=2))
