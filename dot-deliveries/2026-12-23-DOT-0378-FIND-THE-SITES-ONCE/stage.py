import hashlib,json,sys,pathlib,importlib.util
p=pathlib.Path(sys.argv[1]);s=p/'reference/ocaml'
spec=importlib.util.spec_from_file_location('bound_run',s/'run.py');run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)
locks={}
for path in (s/'src').iterdir():
 if path.suffix not in ('.ml','.mli'):continue
 b=path.read_bytes();locks[pathlib.Path(path.name)]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
names=run.stage_sources(p/'prepared/staged',False,locks)
print(json.dumps({'postimages':{str(k):v for k,v in locks.items()},'run.py':run.binding(s/'run.py','run.py'),'staged':[run.binding(p/'prepared/staged'/n,n) for n in names]},indent=2))
