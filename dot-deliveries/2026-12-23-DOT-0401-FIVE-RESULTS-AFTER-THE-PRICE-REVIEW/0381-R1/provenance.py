import json,hashlib,pathlib
p=next(pathlib.Path('../inputs/dot-deliveries').glob('*0373*'));q=json.load(open('../public-inputs.json'))
a={x['path']:x for f in p.glob('INPUT-BINDINGS-*.json') for x in json.load(open(f))}
matching=[]
for r in q['files']:
 if r['path'].startswith('reference/ocaml/') or '/patches/' in r['path'] or '/corrections/' in r['path'] or '/compare/names-stand-in' in r['path']:
  assert r['path'] in a and r['sha256']==a[r['path']]['sha256'],r
  matching.append(r)
z=pathlib.Path('../../q0373/build-draft');b=json.load(open(p/'STAGE-BINDINGS.json'))
def h(x):return hashlib.sha256(x.read_bytes()).hexdigest()
for n,r in b['postimages'].items():assert h(z/'reference/ocaml/src'/n)==r['sha256']
for r in b['staged']:assert h(z/'prepared/staged'/r['path'])==r['sha256']
assert h(z/'build2/evaluator')=='8c273672173e14c2f5b393a74d2acec6d8576d7261010aee520a9848a8b201a7'
print(json.dumps({'matches':matching,'staged':b,'binary_sha256':h(z/'build2/evaluator')},indent=2))
