import pathlib,sys,os,subprocess,re,time
root=pathlib.Path.cwd();src=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);log=pathlib.Path(sys.argv[3])
env={**os.environ,'LEAN_PATH':str(out.resolve()),'LEAN_NUM_THREADS':'1'}
tool=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean';built=set();started=time.monotonic();total=0
s=log.read_text()
for block in re.split(r'^BUILD ',s,flags=re.M)[1:]:
 m=block.splitlines()[0];o=out.joinpath(*m.split('.')).with_suffix('.olean')
 mm=re.search(r'elapsed ([\d.]+) peak-child-KiB \d+ exit 0',block)
 if mm and o.exists() and 'warning:' not in block:built.add(m);total+=float(mm[1])
print('RESUME VERIFIED COMPLETED MODULES',len(built),flush=True)
def rec(m):
 global total
 if m in built:return
 p=src.joinpath(*m.split('.')).with_suffix('.lean')
 for x in re.findall(r'^import (LoomE3\S*)',p.read_text(),re.M):rec(x)
 o=out.joinpath(*m.split('.')).with_suffix('.olean');o.parent.mkdir(parents=True,exist_ok=True)
 if o.exists():o.unlink()
 print('BUILD',m,flush=True)
 rr=subprocess.run(['flock',str(root/'loom-workshop-r5/build.lock'),'python','-B',str(root/'q0528/work/timed.py'),str(tool),'-j1','-s131072','-o',str(o.resolve()),str(p.resolve())],env=env,capture_output=True,text=True)
 print(rr.stdout,rr.stderr,flush=True)
 if rr.returncode or 'warning:' in rr.stdout+rr.stderr:raise SystemExit(1)
 mm=re.search(r'elapsed ([\d.]+)',rr.stdout)
 if mm:total+=float(mm[1])
 built.add(m)
rec('LoomE3');rec('Main')
print('MODULES',len(built),'compute elapsed-sum',total,'wall resume',time.monotonic()-started,flush=True)
