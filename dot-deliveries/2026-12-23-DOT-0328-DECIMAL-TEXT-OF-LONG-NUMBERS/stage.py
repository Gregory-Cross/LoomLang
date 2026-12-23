"""Stage exact regular and probe sources using public run.py, no modifications to stage locks."""
from pathlib import Path
import importlib.util,hashlib,json,sys
p=Path(__file__).resolve().parent
mode=sys.argv[1]
root=(p if mode=='base' else p/'base-patch1')/'reference/ocaml'
spec=importlib.util.spec_from_file_location('run',root/'run.py'); run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)
for profile in ('regular','probe'):
 probe=profile=='probe'
 locks=run.lock_entries(run.SOURCE_LOCK+run.SWITCH_LOCKS[profile],18)
 for name,lock in locks.items():
  src=root/'src'/('probe_switch_'+profile+'.ml' if name.name=='probe_switch.ml' else name.name)
  b=src.read_bytes(); assert (len(b),hashlib.sha256(b).hexdigest())==(lock['bytes'],lock['sha256']), (mode,profile,src.name)
 stage=p/f'{mode}-{profile}-stage'
 stage.mkdir()
 names=run.stage_sources(stage,probe,locks)
 expected={name.as_posix():row for name,row in locks.items()}
 expected.update({name:dict(path=name,bytes=size,sha256=sha) for name,(size,sha) in (run.PROBE_SOURCES if probe else run.REGULAR_SOURCES).items()})
 actual=[run.binding(stage/name,name) for name in names]
 assert all(row==expected[row['path']] for row in actual),(mode,profile,[(r,expected[r['path']]) for r in actual if r!=expected[r['path']]])
 (stage/'STAGED.json').write_text(json.dumps(dict(mode=mode,profile=profile,sources=actual),indent=2)+'\n')
 print(mode,profile,'all',len(actual),'staged locks match')
