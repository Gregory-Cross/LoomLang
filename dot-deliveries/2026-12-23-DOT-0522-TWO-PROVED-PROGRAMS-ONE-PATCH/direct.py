from pathlib import Path
import os,sys,re,subprocess,time,resource
root=Path.cwd(); q=root/'q0522'; src=Path(sys.argv[1]).resolve(); out=q/'work'/'olean'
tool=root/'q0327/toolchain/lean-4.34.0-linux/bin'
env={**os.environ,'LEAN_PATH':str(out),'PATH':str(tool)+':'+os.environ['PATH'],'LEAN_NUM_THREADS':'1'}
done=set(); began=time.monotonic()
def run(args):
 t=time.monotonic();p=subprocess.run(['flock',str(root/'loom-workshop-r5/build.lock'),'bash','-c','ulimit -v 8388608; exec timeout 120 "$@"','--',str(tool/'lean'),'-j1','-s131072',*map(str,args)],cwd=src,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 print('EXIT',p.returncode,round(time.monotonic()-t,2),'s',p.stdout[:3000],flush=True)
 if p.returncode or 'warning:' in p.stdout:raise SystemExit(1)
def build(m):
 if m in done or not (m.startswith('LoomE3') or m=='Main'):return
 p=src/Path(m.replace('.','/')+'.lean');deps=re.findall(r'^import ([\w.]+)',p.read_text(),re.M)
 for d in deps:build(d)
 target=out/p.relative_to(src).with_suffix('.olean');target.parent.mkdir(parents=True,exist_ok=True)
 if target.exists() and target.stat().st_mtime_ns>=max([p.stat().st_mtime_ns,*[(out/Path(d.replace('.','/')+'.olean')).stat().st_mtime_ns for d in deps if (out/Path(d.replace('.','/')+'.olean')).exists()]]):done.add(m);return
 print('BUILD',m,flush=True);run(['-o',target,p.relative_to(src)]);done.add(m)
build('LoomE3');build('Main')
print('DONE',len(done),'module closure',round(time.monotonic()-began,2),'s, child max RSS KiB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
run(['checks/Audit.lean'])
