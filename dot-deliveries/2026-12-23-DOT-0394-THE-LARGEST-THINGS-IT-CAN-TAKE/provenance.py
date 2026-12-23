import json,pathlib,hashlib
p=next(pathlib.Path('../inputs/dot-deliveries').glob('*0302*/evaluator/DEPENDENCIES.json'));a=json.load(open(p));rows=[]
for r in a['files']:
 if '/src/' not in r['path'] and r['path']!='reference/ocaml/run.py':continue
 q=pathlib.Path('../inputs')/r['path'];b=q.read_bytes();assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'];rows.append(r)
exe=pathlib.Path('../../workshop-base356/build/evaluator');assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
print(json.dumps({'same_source_dependencies':rows,'binary_sha256':hashlib.sha256(exe.read_bytes()).hexdigest()},indent=2))
