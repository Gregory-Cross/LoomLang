import pathlib,hashlib,json,shutil,subprocess
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery';sha=lambda b:hashlib.sha256(b).hexdigest()
data=json.loads((q/'public-inputs.json').read_text())
for x in data['files']:
 b=(q/'inputs'/x['path']).read_bytes();assert sha(b)==x['sha256'] and len(b)==x['bytes'],x['path']
print('verified',len(data['files']),flush=True)
dest=q/'source';dest.mkdir(exist_ok=True)
for x in data['files']:
 if x['commit']!=data['pin']:continue
 p=dest/x['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q/'inputs'/x['path'],p)
base={p.relative_to(dest).as_posix():sha(p.read_bytes()) for p in dest.rglob('*') if p.is_file()}
c=q/'inputs/cloud-deliveries';e=c/'2026-12-23-seven-in-todays-evaluator';m=c/'2026-12-23-seven-in-compiled-programs';r=c/'2026-12-23-review-of-compiled-seven';a=next((q/'inputs/dot-deliveries').glob('*0471*'));b=next((q/'inputs/dot-deliveries').glob('*0472*'))
ps=[e/'patches'/n for n in ['1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch']]+[b/'combined-final.patch',r/'patches/1-bitwise.patch',m/'patches/2-mul-and-divmod.patch',m/'patches/3-development-tests.patch',a/'repair-a.patch',a/'repair-b.patch']
for p in ps:
 print('check',p.parent.name,p.name,sha(p.read_bytes()),flush=True)
 z=subprocess.run(['git','apply','--check',str(p)],cwd=dest,capture_output=True,text=True)
 print('check exit',z.returncode,z.stderr,flush=True)
 if z.returncode:continue
 subprocess.run(['git','apply',str(p)],cwd=dest,check=True)
 print('applied',p.name,flush=True)
new={p.relative_to(dest).as_posix():sha(p.read_bytes()) for p in dest.rglob('*') if p.is_file()}
(d/'PATCH-BINDINGS.json').write_text(json.dumps([dict(path=k,before=base.get(k),after=new.get(k)) for k in sorted(base.keys()|new.keys()) if base.get(k)!=new.get(k)],indent=2)+'\n')
