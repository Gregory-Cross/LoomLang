from pathlib import Path
import hashlib,difflib,json,importlib.util,shutil
p=Path(__file__).resolve().parent
nat=(p/'horner.ml').read_bytes(); old=(p/'reference/ocaml/src/nat.ml').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
old_pin=f'{sha(old)} {len(old)} nat.ml'; new_pin=f'{sha(nat)} {len(nat)} nat.ml'
base_run=(p/'reference/ocaml/run.py').read_text()
assert base_run.count(old_pin)==1
post_run=base_run.replace(old_pin,new_pin)
patch=(p/'../delivery/horner.candidate.patch').read_text()+''.join(difflib.unified_diff(base_run.splitlines(True),post_run.splitlines(True),'a/reference/ocaml/run.py','b/reference/ocaml/run.py',n=1))
(p/'../delivery/decimal-horner.patch').write_text(patch)
results=[]
for mode in ['base','patch1']:
 root=(p if mode=='base' else p/'base-patch1')/'reference/ocaml'
 dst=p/f'{mode}-applied';dst.mkdir();shutil.copytree(root,dst/'reference/ocaml')
 import subprocess
 r=subprocess.run(['patch','--batch','--forward','-p1','-d',str(dst)],input=patch.encode(),capture_output=True,check=True)
 root=dst/'reference/ocaml'
 out_run=(root/'run.py').read_text();assert new_pin in out_run and old_pin not in out_run
 assert (root/'src/nat.ml').read_bytes()==nat
 spec=importlib.util.spec_from_file_location('run',root/'run.py'); run=importlib.util.module_from_spec(spec);spec.loader.exec_module(run)
 for profile in ['regular','probe']:
  locks=run.lock_entries(run.SOURCE_LOCK+run.SWITCH_LOCKS[profile],18)
  for name,lock in locks.items():
   f=root/'src'/('probe_switch_'+profile+'.ml' if name.name=='probe_switch.ml' else name.name)
   b=f.read_bytes();assert (len(b),sha(b))==(lock['bytes'],lock['sha256'])
  stage=p/f'{mode}-{profile}-staged-postimage';stage.mkdir()
  names=run.stage_sources(stage,profile=='probe',locks)
  expect={n.as_posix():r for n,r in locks.items()}
  expect.update({n:dict(path=n,bytes=size,sha256=s) for n,(size,s) in (run.PROBE_SOURCES if profile=='probe' else run.REGULAR_SOURCES).items()})
  rows=[run.binding(stage/n,n) for n in names]
  assert all(x==expect[x['path']] for x in rows)
  for n in names:
   orig=(p/f'{mode}-{profile}-stage'/n).read_bytes(); current=(stage/n).read_bytes()
   assert (orig!=current)==(n=='nat.ml')
  results.append(dict(mode=mode,profile=profile,patch_stdout=r.stdout.decode(),runner_sha256=sha((root/'run.py').read_bytes()),staged=rows,matched=True))
(p/'../delivery/PATCH_STAGING.json').write_text(json.dumps(results,indent=2)+'\n')
print('patch source locks:',old_pin,'=>',new_pin, 'and 4x18 staged source validations OK')
