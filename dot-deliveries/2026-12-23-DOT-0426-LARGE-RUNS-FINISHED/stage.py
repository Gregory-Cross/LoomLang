import importlib.util,pathlib,json,hashlib,sys
P=pathlib.Path(sys.argv[1]);O=pathlib.Path(sys.argv[2]);O.mkdir()
S=importlib.util.spec_from_file_location('bound_run',P/'run.py');r=importlib.util.module_from_spec(S);S.loader.exec_module(r)
locks=r.lock_entries(r.SOURCE_LOCK+r.SWITCH_LOCKS['regular'],18)
expected=locks.copy()
for name,x in r.REGULAR_SOURCES.items():expected[pathlib.Path(name)]=r.expected_binding(name,x)
names=r.stage_sources(O,False,locks)
actual=[r.binding(O/name,name)for name in names]
assert actual==[expected[pathlib.Path(n)]for n in names]
print(json.dumps(actual,indent=2))
