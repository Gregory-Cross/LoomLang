"""Verify reuse without reading unbound source content for analysis."""
import hashlib,json,pathlib,subprocess
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
root=pathlib.Path('../..');work=pathlib.Path('../inputs/dot-deliveries')
a=json.load(open(next(work.glob('*0302*/evaluator/DEPENDENCIES.json'))));b=json.load(open(root/'q0378/public-inputs.json'));q=json.load(open('../public-inputs.json'));by={x['path']:x for x in b['files']};out={'base':b['pin'],'matches':[],'patches':[],'arms':{}}
for r in a['files']:
 p=r['path']
 if '/src/' not in p and p!='reference/ocaml/run.py':continue
 y=by[p];assert y['sha256']==r['sha256'] and y['bytes']==r['bytes'];out['matches'].append(y)
assert len(out['matches'])==19
for x in q['files']:
 if '/patches/' in x['path'] and x['path'].split('/')[-1][0] in '1234':
  assert by[x['path']]['sha256']==x['sha256'];out['patches'].append(x)
assert len(out['patches'])==4
for arm,expected,blob in [('scope','b93955bfd66d41213fc58de1297a654a3cf7a539df7c52a504367fa6d10223a1','2522852'),('last','bec1a889ce33d5c31c277f859099708d44f716bdbbcbce2cfd3189ad43cf530c','3a9a99e')]:
 p=root/'q0378'/arm;bind=json.load(open(root/'q0378'/f'{arm}-bindings.json'))
 assert h(p/'build/evaluator')==expected
 for r in bind['staged']:
  x=p/'prepared/staged'/r['path'];assert h(x)==r['sha256'] and x.stat().st_size==r['bytes']
 for name,r in bind['postimages'].items():
  x=p/'reference/ocaml/src'/name;assert h(x)==r['sha256'] and x.stat().st_size==r['bytes']
  if name in {r['path'].rsplit('/',1)[-1] for r in out['matches']} and name!='program.ml':assert by['reference/ocaml/src/'+name]['sha256']==r['sha256']
 obj=subprocess.check_output(['git','hash-object',str(p/'reference/ocaml/src/program.ml')],text=True).strip();assert obj.startswith(blob)
 out['arms'][arm]={'native_sha256':expected,'program_blob':obj,'bindings':bind}
print(json.dumps(out,indent=2))
