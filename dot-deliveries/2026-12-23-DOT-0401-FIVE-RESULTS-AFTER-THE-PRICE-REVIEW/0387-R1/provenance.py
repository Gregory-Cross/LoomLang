import pathlib,json,hashlib
root=pathlib.Path('../..');p=next(pathlib.Path('../inputs/dot-deliveries').glob('*0378*'));q=json.load(open('../public-inputs.json'));base={r['path']:r for r in q['files']}
def h(x):return hashlib.sha256(x.read_bytes()).hexdigest()
a=json.load(open(p/'index-combined5-bindings.json'));z=root/'q0378/index-combined5'
for n,r in a['postimages'].items():
 assert h(z/'reference/ocaml/src'/n)==r['sha256']
 if n!='program.ml':assert base['reference/ocaml/src/'+n]['sha256']==r['sha256']
for r in a['staged']:assert h(z/'prepared/staged'/r['path'])==r['sha256']
imgs=dict((b,a) for a,b in map(str.split,(p/'IMAGE-HASHES.txt').read_text().splitlines()))
names=['index-combined5/build/evaluator','timing-index-combined5/build/evaluator','timing-old/build/evaluator']
for n in names:assert h(root/'q0378'/n)==imgs[n]
old=root/'workshop-base356/build/evaluator';assert h(old)=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
oldbind=json.load(open(p/'old-bindings.json'))
for r in oldbind['staged']:assert h(root/'workshop-base356/prepared/staged'/r['path'])==r['sha256']
print(json.dumps({'base':q['pin'],'postimage':a,'old':oldbind,'image_sha256':{n:imgs[n] for n in names},'old_sha256':h(old)},indent=2))
