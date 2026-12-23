"""Copy exact base reference and compiler inputs, apply only bound reference patches."""
import pathlib,hashlib,json,shutil,subprocess
q=pathlib.Path(__file__).resolve().parent.parent
m=json.loads((q/'public-inputs.json').read_text())
dest=q/'source'
dest.mkdir(exist_ok=True)
for x in m['files']:
    b=(q/'inputs'/x['path']).read_bytes()
    assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'],x['path']
    if x['commit']==m['pin']:
        p=dest/x['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
print('exact inputs verified',len(m['files']),flush=True)
p=q/'inputs/cloud-deliveries/2026-12-23-seven-in-todays-evaluator/patches'
for name in ('1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch'):
    raw=p/name
    for flag in (['--check'],[]):
        # Both patch and preimages are explicitly bound. No fuzzy application.
        subprocess.run(['git','apply',*flag,str(raw)],cwd=dest,check=True)
    print('applied',name,hashlib.sha256(raw.read_bytes()).hexdigest(),flush=True)
files=[]
for f in sorted(dest.rglob('*')):
    if f.is_file():
        b=f.read_bytes();files.append(dict(path=f.relative_to(dest).as_posix(),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
(q/'delivery/POSTIMAGE-BINDINGS.json').write_text(json.dumps(files,indent=2)+'\n')
