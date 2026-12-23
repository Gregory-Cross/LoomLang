import pathlib,hashlib,json,shutil,subprocess
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery';sha=lambda b:hashlib.sha256(b).hexdigest()
data=json.loads((q/'public-inputs.json').read_text())
for x in data['files']:
 b=(q/'inputs'/x['path']).read_bytes(); assert sha(b)==x['sha256'] and len(b)==x['bytes'],x['path']
print('verified',len(data['files']),flush=True)
dest=q/'source';dest.mkdir(exist_ok=True)
for x in data['files']:
 if x['commit']!=data['pin']:continue
 p=dest/x['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q/'inputs'/x['path'],p)
c=q/'inputs/cloud-deliveries/2026-12-23-seven-in-compiled-programs';r=q/'inputs/cloud-deliveries/2026-12-23-review-of-compiled-seven'
e=q/'inputs/cloud-deliveries/2026-12-23-seven-in-todays-evaluator';a=next((q/'inputs/dot-deliveries').glob('*0471*'));b=next((q/'inputs/dot-deliveries').glob('*0472*'))
for patch in [e/'patches'/n for n in ['1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch']]+[b/'combined-final.patch',r/'patches/1-bitwise.patch',c/'patches/2-mul-and-divmod.patch',c/'patches/3-development-tests.patch',a/'repair-a.patch',a/'repair-b.patch']:
 for flag in (['--check'],[]):subprocess.run(['git','apply',*flag,str(patch)],cwd=dest,check=True)
 print('applied',patch.name,sha(patch.read_bytes()))
post=[]
for f in sorted(dest.rglob('*')):
 if f.is_file():post.append(dict(path=f.relative_to(dest).as_posix(),bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
(d/'POSTIMAGE-BINDINGS.json').write_text(json.dumps(post,indent=2)+'\n')
