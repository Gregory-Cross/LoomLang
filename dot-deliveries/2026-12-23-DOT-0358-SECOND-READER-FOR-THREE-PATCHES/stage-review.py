import pathlib,hashlib,importlib.util,json
root=pathlib.Path(__file__).resolve().parent.parent
run_path=root/'original/reference/ocaml/run.py'
sp=importlib.util.spec_from_file_location('peer_runner',run_path); m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
assert hashlib.sha256(run_path.read_bytes()).hexdigest()=='2f5bac6b76690f051e26b5ed55419595f4da1498cff0c13653c87568930a6a10'
locks=m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS['regular'],18)
for name, lock in locks.items():
 path='probe_switch_regular.ml' if name.name=='probe_switch.ml' else name.as_posix()
 b=(run_path.parent/'src'/path).read_bytes()
 assert (len(b),hashlib.sha256(b).hexdigest())==(lock['bytes'],lock['sha256']),name
names=m.stage_sources(root/'original/staged',False,locks)
for name in names:
 b=(root/'original/staged'/name).read_bytes()
 expected=m.REGULAR_SOURCES.get(name)
 if expected is None:
  e=locks[pathlib.Path(name)];expected=e['bytes'],e['sha256']
 assert (len(b),hashlib.sha256(b).hexdigest())==expected,name
 print('STAGED',name,len(b),hashlib.sha256(b).hexdigest())
