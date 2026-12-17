"""Confirm correct historical replay and no substitution across modes."""
from pathlib import Path
import argparse,hashlib,json,resource,subprocess,sys,tempfile
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('r2_tools',type=Path);p.add_argument('r1_fresh',type=Path)
p.add_argument('r2_fresh',type=Path);a=p.parse_args()
r1=a.r1_fresh.resolve(); gate=a.r2_tools.resolve()
resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(mode,inp,target=None):
 cmd=[sys.executable,'-B',str(gate/'stage5.py'),mode,*[str(inp/x) for x in ('root','typed','scans')]]
 if target:cmd.append(str(target))
 p=subprocess.run(cmd,capture_output=True,timeout=90)
 return {'exit':p.returncode,'stdout':p.stdout.decode(),'stderr':json.loads(p.stderr) if p.stderr else None}
with tempfile.TemporaryDirectory(prefix='r2-modes-') as t:
 d=Path(t)
 replay=invoke('rewrite',r1/'rewrite',d/'outputs')
 assert replay=={'exit':0,'stdout':'','stderr':None}
 evidence={}
 for f in ['run.py','src/program.ml','src/program-sites.json','src/guard-sites.json','offsets.json']:
  v=d/'outputs'/f
  assert v.read_bytes()==(r1/'replay'/f).read_bytes()
  evidence[f]=sha(v)
 historical=invoke('check',r1/'check')
 assert historical['exit']==1 and historical['stdout']=='' and (historical['stderr']['file'],historical['stderr']['reason'])==('run.py','unreviewed source')
 wrong=invoke('rewrite',a.r2_fresh.resolve()/'check',d/'wrong'); assert wrong['exit']==1 and not wrong['stdout'] and wrong['stderr']['file']=='run.py' and not (d/'wrong').exists()
 print(json.dumps({'historical_rewrite':replay,'identical_files':evidence,'historical_inputs_in_current_check':historical,'current_inputs_in_historical_rewrite':wrong},indent=2))
