import importlib.util,pathlib,json,hashlib,sys
q=pathlib.Path(sys.argv[1]).resolve();src=q/'inputs/reference/ocaml'; staged=q/'prepared/staged'
s=importlib.util.spec_from_file_location('bound',src/'run.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
for x in json.loads((q/'public-inputs.json').read_text())['files']:
 b=(q/'inputs'/x['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==x['sha256']
locks=m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS['regular'],18)
staged.mkdir(parents=True,exist_ok=True)
names=m.stage_sources(staged,False,locks)
print(len(names),'staged')
