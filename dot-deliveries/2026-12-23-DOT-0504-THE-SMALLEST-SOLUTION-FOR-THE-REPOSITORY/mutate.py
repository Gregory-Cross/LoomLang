"""Three source faults on scratch only. Run one at a time and restore exact bytes."""
import pathlib,subprocess,os,sys,hashlib
root=pathlib.Path('q0504/scratch/reference/lean/E3').resolve()
p=root/'LoomE3/Programs/Pell.lean'; original=p.read_text()
out=root/'.lake/build/lib/lean'
lean=pathlib.Path('q0327/toolchain/lean-4.34.0-linux/bin/lean').resolve()
env={**os.environ,'LEAN_PATH':str(out),'PATH':str(lean.parent)+':'+os.environ['PATH'],'LEAN_NUM_THREADS':'1'}
def run(cmd):
 r=subprocess.run(cmd,cwd=root,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=120)
 print(r.stdout,flush=True);print(f'EXIT={r.returncode}',flush=True)
 return r
def compile_module(rel):
 source=pathlib.Path(rel)
 return run([str(lean),'-j1','-s131072','-o',str(out/source.with_suffix('.olean')),str(source)])
try:
 # 1: replace tiny private lemma's proof with a hole.
 marker='  grind\nprivate theorem floorNext'
 assert original.count(marker)==1
 p.write_text(original.replace(marker,'  sorry\nprivate theorem floorNext'))
 print('FAULT 1 missing proof',flush=True)
 r=run([sys.executable,'-B','checks/build.py'])
 assert r.returncode==1 and 'the text has the word sorry' in r.stdout
 # 2: add fresh axiom, not just a new theorem.
 p.write_text(original.replace('namespace LoomE3.Pell','namespace LoomE3.Pell\naxiom fakeUnit : False'))
 print('FAULT 2 added axiom',flush=True)
 r=run([sys.executable,'-B','checks/build.py'])
 assert r.returncode==1 and 'the text has the word axiom' in r.stdout
 # 3: rename the required theorem; proof still checks, audit must detect missing name.
 assert original.count('theorem firstHit_minimal ')==1
 p.write_text(original.replace('theorem firstHit_minimal ','theorem firstHit_misnamed '))
 print('FAULT 3 audit missing theorem',flush=True)
 assert compile_module('LoomE3/Programs/Pell.lean').returncode==0
 assert compile_module('LoomE3.lean').returncode==0
 r=run([str(lean),'-j1','-s131072','checks/Audit.lean'])
 assert r.returncode!=0 and 'no theorem LoomE3.Pell.firstHit_minimal' in r.stdout
 print('3/3 noticed for targeted reason before missing-input blocker')
finally:
 p.write_text(original)
 assert p.read_text()==original
 print('restored source SHA256',hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
 assert compile_module('LoomE3/Programs/Pell.lean').returncode==0
 assert compile_module('LoomE3.lean').returncode==0
