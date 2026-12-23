import importlib.util, pathlib, json, hashlib,sys
q=pathlib.Path(sys.argv[1]).resolve(); src=q/'inputs/reference/ocaml'; staged=q/'prepared/staged'
s=importlib.util.spec_from_file_location('bound',src/'run.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
p=json.loads((q/'public-inputs.json').read_text())
for x in p['files']:
 b=(q/'inputs'/x['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==x['sha256'] and len(b)==x['bytes'],x['path']
locks=m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS['regular'],18)
staged.mkdir(parents=True,exist_ok=True)
names=m.stage_sources(staged,False,locks)
expected={name.as_posix():row for name,row in locks.items()}
for name,(size,sha) in m.REGULAR_SOURCES.items():expected[name]=dict(path=name,bytes=size,sha256=sha)
actual=[m.binding(staged/name,name) for name in names];assert all(expected[x['path']]==x for x in actual)
print(len(p['files']),'input hashes; staged',len(actual),'verified')
(q/'delivery/STAGED.json').write_text(json.dumps(actual,indent=2)+'\n')
