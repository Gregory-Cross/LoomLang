import pathlib,hashlib,json,sys
root=pathlib.Path(sys.argv[1]); build=pathlib.Path(sys.argv[2]); prev=root/'inputs/dot-deliveries/2026-12-23-DOT-0544-A-THIRD-PROVED-PROGRAM'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
x=json.load(open(prev/'OUTPUT_BINDINGS.json'));bind={p['path']:p for p in x['files']}
for name in ('NATIVE-SOURCES.sha256','NATIVE-EXECUTABLE.sha256','INPUT_BINDINGS-1.json','INPUT_BINDINGS-2.json','INPUT_BINDINGS-3.json'):
 assert sha(prev/name)==bind[name]['sha256']
new={f['path']:f for f in json.load(open(root/'public-inputs.json'))['files']}
ct=0
for p in sorted(prev.glob('INPUT_BINDINGS-*.json')):
 for f in json.load(open(p))['files']:
  path=f['path']
  if path.startswith('reference/ocaml/'):
   assert new[path]['sha256']==f['sha256']==sha(root/'inputs'/path)
   ct+=1
for name in ('NATIVE-SOURCES.sha256','NATIVE-EXECUTABLE.sha256'):
 for row in (prev/name).read_text().splitlines():
  want,p=row.split()
  assert sha(build/p)==want
  print(want,p)
print('raw bound files matching prior build source:',ct)
