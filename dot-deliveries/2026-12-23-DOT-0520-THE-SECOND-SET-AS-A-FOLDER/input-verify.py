import pathlib,json,hashlib
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';a=json.loads((q/'public-inputs.json').read_text())
for x in a['files']:
 p=q/'inputs'/x['path'];b=p.read_bytes()
 assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],x['path']
print('verified',len(a['files']),'bound inputs')
for x in json.loads((d/'STAGED.json').read_text()):
 for sub in ('prepared/staged','build-clean','build-f6'):
  p=q/sub/x['path'];b=p.read_bytes()
  if sub=='build-f6' and x['path']=='program.ml':continue
  assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],p
print('all 18 clean and 17 fault build source bytes verified')
f=json.loads((d/'F6-PLANT.json').read_text())
assert hashlib.sha256((q/'build-f6/program.ml').read_bytes()).hexdigest()==f['after']
assert (q/'build-clean/program.ml').read_text().replace(f['anchor'],f['replacement'],1)==(q/'build-f6/program.ml').read_text()
print('fault exact replacement verified')
parts=[]
for i in range(0,len(a['files']),180):
 p=d/f'INPUT_BINDINGS-{i//180:02}.json';p.write_text(json.dumps(a['files'][i:i+180],indent=2)+'\n')
 parts.append(dict(path=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(d/'INPUT_BINDINGS.json').write_text(json.dumps(dict(number=a['number'],pin=a['pin'],count=len(a['files']),parts=parts,card_sha256=hashlib.sha256((q/'card.md').read_bytes()).hexdigest(),pointer_sha256=hashlib.sha256((q/'pointer.json').read_bytes()).hexdigest()),indent=2)+'\n')
