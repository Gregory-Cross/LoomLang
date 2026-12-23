import pathlib,json,hashlib,shutil,subprocess,importlib.util
q=pathlib.Path(__file__).resolve().parents[1];inp=q/'inputs';out=q/'peer2';H=lambda b:hashlib.sha256(b).hexdigest()
d=json.loads((q/'public-inputs.json').read_text())
for x in d['files']:
 b=(inp/x['path']).read_bytes();assert len(b)==x['bytes'] and H(b)==x['sha256'],x
if not out.exists():
 out.mkdir()
 for p in ('reference/ocaml/src','reference/ocaml/PROGRAM-INPUT.md','reference/ocaml/run.py'):
  f=inp/p;t=out/p;t.parent.mkdir(parents=True,exist_ok=True)
  if f.is_dir():shutil.copytree(f,t)
  else:shutil.copyfile(f,t)
 for p in ['1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch']:
  f=next(inp.glob('cloud-deliveries/*seven*/patches/'+p))
  parts=f.read_text().split('diff --git '); body=''.join('diff --git '+x for x in parts[1:] if not x.startswith('a/compiler/m2/development/stream_reference.py ')); r=subprocess.run(['patch','-p1','--batch','--fuzz=0'],cwd=out,input=body,check=True,capture_output=True,text=True);print(p,r.stdout);assert not any(z in r.stdout.lower() for z in ('fuzz','offset'))
else: print('Using already frozen exact peer patch application')
rpath=out/'reference/ocaml/run.py';sp=importlib.util.spec_from_file_location('stager',rpath);r=importlib.util.module_from_spec(sp);sp.loader.exec_module(r)
locks=r.lock_entries(r.SOURCE_LOCK+r.SWITCH_LOCKS['regular'],18)
for p,v in locks.items():
 f=rpath.parent/'src'/('probe_switch_regular.ml' if p.name=='probe_switch.ml' else p.as_posix());b=f.read_bytes();assert len(b)==v['bytes'] and H(b)==v['sha256'],p
staged=q/'old-prepared/staged';staged.mkdir(parents=True,exist_ok=True);names=r.stage_sources(staged,False,locks)
expected={name.as_posix():row for name,row in locks.items()};expected.update({name:dict(path=name,bytes=size,sha256=sha) for name,(size,sha) in r.REGULAR_SOURCES.items()})
for p in names: assert r.binding(staged/p,p)==expected[p],p
print('18/18 pinned original source and regular stage locks matched')
