import pathlib,subprocess,shutil,hashlib,json,importlib.util
q=pathlib.Path(__file__).resolve().parents[1];inp=q/'inputs';out=q/'ref-only'
H=lambda b:hashlib.sha256(b).hexdigest()
for x in json.loads((q/'public-inputs.json').read_text())['files']:
 b=(inp/x['path']).read_bytes();assert len(b)==x['bytes'] and H(b)==x['sha256']
out.mkdir();shutil.copytree(inp/'reference',out/'reference')
for p in ['1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch']:
 f=next(inp.glob('cloud-deliveries/*seven-in-todays*/patches/'+p));s=f.read_text();import re
 parts=re.split(r'(?=^--- a/)',s,flags=re.M)
 for t in parts:
  if t.startswith('--- a/reference/'):
   proc=subprocess.run(['patch','-p1','--fuzz=0','--batch'],cwd=out,input=t,text=True,capture_output=True);print(p,proc.stdout.strip());assert proc.returncode==0 and 'offset' not in proc.stdout
  elif t.startswith('--- a/'):print('OMITTED non-reference hunk:',t.splitlines()[0])
rpath=out/'reference/ocaml/run.py';sp=importlib.util.spec_from_file_location('stager',rpath);r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
locks=r.lock_entries(r.SOURCE_LOCK+r.SWITCH_LOCKS['regular'],18);staged=q/'prepared/staged';staged.mkdir(parents=True);names=r.stage_sources(staged,False,locks)
exp={name.as_posix():row for name,row in locks.items()};exp.update({name:dict(path=name,bytes=size,sha256=sha) for name,(size,sha) in r.REGULAR_SOURCES.items()})
for p in names:assert r.binding(staged/p,p)==exp[p],p
print('18/18 stage exact')
# The candidate width+remainder patch is for source, not locked workshop image; use regular staged patch by rebuilding from corrected source with updated hashes, if exact.
