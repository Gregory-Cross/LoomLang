import hashlib,json,pathlib
p=pathlib.Path('q0328')
rows=json.loads((p/'public-inputs.json').read_bytes())
for r in rows['files']:
 f=p/'inputs'/r['path']
 assert len(f.read_bytes())==r['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==r['sha256'],r
pin=rows['pin']; extra=[]
for f in sorted((p/'work/reference/ocaml').rglob('*')):
 if f.is_file():
  b=f.read_bytes(); extra.append(dict(path=f.relative_to(p/'work').as_posix(),commit=pin,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),authority='card: all reference/ocaml at base'))
assert next(r for r in extra if r['path']=='reference/ocaml/README.md')['sha256']=='628d2e37af6b13911c7bce1abf7887e6c05702fcf55c709c63d50da14db54764'
(p/'delivery/PUBLIC_SOURCE_BINDINGS.json').write_text(json.dumps(extra,indent=2)+'\n')
print(len(rows['files']),len(extra))
