"""Sequential clean-source Lean build; no native executable or Lake claimed."""
import os,re,pathlib,subprocess,sys,time,resource
from pathlib import Path
root=Path(__file__).resolve().parents[2]
work=Path(__file__).resolve().parent
src=work/'repo/reference/lean/E3'
out=work/'olean'
lean=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean'
env={**os.environ,'LEAN_PATH':str(out),'LEAN_NUM_THREADS':'1'}
done=set()
def run(args):
 before=time.monotonic()
 p=subprocess.run(['flock',str(root/'loom-workshop-r5/build.lock'),'timeout','120s',str(lean),'-j1','-s131072',*map(str,args)],cwd=src,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 output=p.stdout
 print('EXIT',p.returncode,round(time.monotonic()-before,2),'s;',output[:5000],flush=True)
 if p.returncode or 'warning:' in output: raise SystemExit(p.returncode or 1)
def build(m):
 if m in done or not (m.startswith('LoomE3') or m=='Main'):return
 p=src/Path(m.replace('.','/')+'.lean')
 deps=re.findall(r'^import ([\w.]+)',p.read_text(),re.M)
 for d in deps:build(d)
 dep_times=[(out/Path(d.replace('.','/')+'.olean')).stat().st_mtime_ns for d in deps if (out/Path(d.replace('.','/')+'.olean')).exists()]
 target=out/p.relative_to(src).with_suffix('.olean')
 target.parent.mkdir(parents=True,exist_ok=True)
 # existing only if from current build, verified by this invocation or from maintained explicit baseline same source.
 if target.exists() and sys.argv[1]=='add' and target.stat().st_mtime_ns>=max([p.stat().st_mtime_ns,*dep_times]): done.add(m);return
 print('BUILD',m,flush=True);run(['-o',target,p.relative_to(src)]);done.add(m)
if sys.argv[1]=='base':
 assert not out.exists()
 build('LoomE3');build('Main')
elif sys.argv[1]=='add':
 for p in sorted((src/'LoomE3/Programs/Pell10').glob('*.lean')):
  build('LoomE3.Programs.Pell10.'+p.stem)
 build('LoomE3.Programs.Inverse')
 build('LoomE3.Programs.LocalEval')
 build('LoomE3.Programs.Pell')
 build('LoomE3.Programs.InverseExample')
 build('LoomE3')
else:raise ValueError(sys.argv)
print('DONE',len(done),'source modules; peak cumulative child RSS (KiB)',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
