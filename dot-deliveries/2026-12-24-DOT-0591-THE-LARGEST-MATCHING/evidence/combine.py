"""Source-matched diagnostic build: do not claim a fresh folder check."""
from pathlib import Path
import os,shutil,hashlib,re,subprocess,sys,time
q=Path('q0591').resolve();root=q.parent
new=q/'patch-test/reference/lean';old=root/'q0585/stage/reference/lean';cache=root/'q0585/fresh/olean'
dst=q/'combined-olean';dst.mkdir(exist_ok=True)
seen={};rows=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def go(n):
 if n in seen:return seen[n]
 rel=Path(*n.split('.')).with_suffix('.lean')
 d=next((x for x in ['E4-shelf','E4','E3-shelf','E3'] if (new/x/rel).exists()),None)
 if d is None:
  if n.split('.')[0] in ('Lean','Init','Std'):seen[n]=True;return True
  raise ValueError('missing '+n)
 p=new/d/rel;deps=re.findall(r'^import ([\w.]+)',p.read_text(),re.M)
 children=all([go(i) for i in deps])
 c=cache/rel.with_suffix('.olean');prior=old/d/rel
 same=prior.exists() and c.exists() and p.read_bytes()==prior.read_bytes()
 cnew=q/'olean'/rel.with_suffix('.olean')
 if n.startswith('Shelf4.Matching.') and cnew.exists():
  src=q/'work'/rel
  assert src.exists() and p.read_bytes()==src.read_bytes(),n
  c=cnew;same=True
 out=dst/rel.with_suffix('.olean');out.parent.mkdir(parents=True,exist_ok=True)
 if children and same:
  if not out.exists():os.link(c,out)
  rows.append((n,'cache',sha(p),sha(out)));seen[n]=True
  print(n,'exact cache',flush=True);return True
 if shutil.disk_usage(root).free<40*1024**2:raise RuntimeError('free disk <40MiB cap')
 lean=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean';env={**os.environ,'LEAN_PATH':str(dst)}
 t=time.monotonic();r=subprocess.run(['flock','-w180',str(root/'loom-workshop-r5/build.lock'),'bash','-c','ulimit -v 8388608; timeout 120s "$@"','_',str(lean),'-j1','-s65536','--root='+str(new/d),str(p),'-o',str(out)],cwd=new/d,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 print(n,'rebuilt',r.returncode,round(time.monotonic()-t,3),flush=True)
 if r.stdout:print(r.stdout[:5000],flush=True)
 if r.returncode or 'warning:' in r.stdout:raise RuntimeError('combined build failed')
 rows.append((n,'rebuilt',sha(p),sha(out)));seen[n]=False;return False
try:go('Shelf4')
finally:
 (q/'combined-bindings.tsv').write_text('module\tstatus\tsource_sha256\tobject_sha256\n'+'\n'.join('\t'.join(x) for x in rows)+'\n')
print('source-matched combined root succeeded',len(rows))
