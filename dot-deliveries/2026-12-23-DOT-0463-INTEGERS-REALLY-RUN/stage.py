import pathlib,hashlib,json,shutil,subprocess
q=pathlib.Path(__file__).resolve().parent.parent
d=q/'delivery'
def sha(b):return hashlib.sha256(b).hexdigest()
data=json.loads((q/'public-inputs.json').read_text())
for x in data['files']:
 b=(q/'inputs'/x['path']).read_bytes()
 assert sha(b)==x['sha256'] and len(b)==x['bytes'],x['path']
print('verified',len(data['files']),flush=True)
dest=q/'source';dest.mkdir()
for x in data['files']:
 if x['commit']!=data['pin']:continue
 p=dest/x['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q/'inputs'/x['path'],p)
p=q/'inputs/cloud-deliveries/2026-12-23-seven-in-todays-evaluator'
c=q/'inputs/cloud-deliveries/2026-12-23-seven-in-compiled-programs'
r=q/'inputs/cloud-deliveries/2026-12-23-review-of-compiled-seven'
patches=[p/'patches'/n for n in ('1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch')]+[r/'patches/1-bitwise.patch',c/'patches/2-mul-and-divmod.patch',c/'patches/3-development-tests.patch',r/'patches/4-kept-test.patch']
for patch in patches:
 for flag in (['--check'],[]):
  subprocess.run(['git','apply',*flag,str(patch)],cwd=dest,check=True)
 print('applied',patch.parent.parent.name+'/'+patch.name,sha(patch.read_bytes()),flush=True)
post=[]
for f in sorted(dest.rglob('*')):
 if f.is_file():
  post.append(dict(path=f.relative_to(dest).as_posix(),bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
(d/'POSTIMAGE-BINDINGS.json').write_text(json.dumps(post,indent=2)+'\n')
tools=q/'tools';tools.mkdir();(tools/'shim').mkdir()
for name in ['both.py','on_linux.py']:
 shutil.copyfile(r/'checks'/name,tools/name)
for name in ['windows.h','io.h','shim.c']:
 shutil.copyfile(c/'checks/shim'/name,tools/'shim'/name)
