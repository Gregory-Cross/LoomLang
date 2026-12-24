"""Check named public preimages before staging. No discovery outside that list."""
import pathlib,hashlib,json,sys
inputs,delivery=map(pathlib.Path,sys.argv[1:])
manifest=json.loads((delivery/'INPUT_BINDINGS.json').read_text());count=0
for name in manifest['parts']:
 for r in json.loads((delivery/name).read_text())['files']:
  p=inputs/r['path'];b=p.read_bytes()
  if len(b)!=r['bytes'] or hashlib.sha256(b).hexdigest()!=r['sha256']:
   raise ValueError('input mismatch: '+r['path'])
  count+=1
assert count==manifest['verified']
print('verified',count)
