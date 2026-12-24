import pathlib,sys,os,subprocess,re,time
# root source tree exactly checked first; output exclusively in separate new directory.
root=pathlib.Path.cwd()
src=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
assert not list(out.rglob('*.olean'))
env={**os.environ,'LEAN_PATH':str(out.resolve()),'LEAN_NUM_THREADS':'1'}
tool=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean'
built=set();started=time.monotonic();total=0
def rec(m):
 global total
 if m in built:return
 p=src.joinpath(*m.split('.')).with_suffix('.lean')
 if not p.exists():raise Exception(m)
 for x in re.findall(r'^import (LoomE3\S*)',p.read_text(),re.M):rec(x)
 o=out.joinpath(*m.split('.')).with_suffix('.olean');o.parent.mkdir(parents=True,exist_ok=True)
 print('BUILD',m,flush=True)
 cmd=['flock',str(root/'loom-workshop-r5/build.lock'),'python','-B',str(root/'q0528/work/timed.py'),str(tool),'-j1','-s131072','-o',str(o.resolve()),str(p.resolve())]
 rr=subprocess.run(cmd,env=env,capture_output=True,text=True)
 print(rr.stdout,rr.stderr,flush=True)
 if rr.returncode or 'warning:' in rr.stdout+rr.stderr:raise SystemExit(1)
 match=re.search(r'elapsed ([\d.]+)',rr.stdout)
 if match:total+=float(match[1])
 built.add(m)
rec('LoomE3');rec('Main')
print('MODULES',len(built),'compute elapsed-sum',total,'wall',time.monotonic()-started,flush=True)
