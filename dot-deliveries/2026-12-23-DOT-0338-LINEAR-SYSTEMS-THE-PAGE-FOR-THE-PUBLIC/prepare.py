import hashlib,json,shutil,pathlib
q=pathlib.Path('q0338');d=q/'delivery'
i=json.loads((q/'public-inputs.json').read_text())
for x in i['files']:
 b=(q/'inputs'/x['path']).read_bytes()
 assert hashlib.sha256(b).hexdigest()==x['sha256'] and len(b)==x['bytes']
print(len(i['files']),'input descriptors verified')
old=next((q/'inputs/dot-deliveries').glob('*0317*'))
for f in ('PROGRAM-FULL.json','PROGRAM.md','PROOF.md'):
 shutil.copy(old/f,d/f)
