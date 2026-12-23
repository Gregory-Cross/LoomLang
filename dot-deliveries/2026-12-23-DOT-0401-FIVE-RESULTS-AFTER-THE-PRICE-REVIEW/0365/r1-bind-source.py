from pathlib import Path
import json,hashlib,subprocess
d=Path(__file__).resolve().parent;R=d.parents[2]
old='3208040f034c5e68302cc7f29de4a9c4fd25dd5a';new='dcb7e1195994d6e46c964d49a40f652890a6df68'
p=next((d.parent.parent/'inputs/dot-deliveries').glob('*0302*/evaluator/DEPENDENCIES.json'))
rows=[]
for x in json.load(open(p))['files']:
 f=x['path']
 if not (f=='reference/ocaml/run.py' or f.startswith('reference/ocaml/src/')):continue
 def get(rev):
  b=subprocess.check_output(['git','--git-dir='+str(R/'public-queue-r4/repo.git'),'show',rev+':'+f]);return [hashlib.sha256(b).hexdigest(),len(b)]
 a,b=get(old),get(new);rows.append(dict(path=f,bound=[x['sha256'],x['bytes']],old=a,current=b,old_match=a==[x['sha256'],x['bytes']],current_equal=a==b))
assert len(rows)==19
exe=R/'workshop-base356/build/evaluator';h=hashlib.sha256(exe.read_bytes()).hexdigest()
print(json.dumps(dict(old=old,current=new,rows=rows,old_matches=sum(x['old_match']for x in rows),current_equal=sum(x['current_equal']for x in rows),binary_sha256=h,native_permitted=all(x['old_match']for x in rows)and h=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'),indent=2))
