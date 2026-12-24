import pathlib,sys,os,subprocess,re,time
root=pathlib.Path.cwd();src=pathlib.Path('q0528/work/stage/reference/lean/E3');prior=pathlib.Path('q0528/work/stage3-walk');out=pathlib.Path('q0528/work/fresh-after');log=pathlib.Path('q0528/delivery/FRESH-AFTER-WALK.log')
env={**os.environ,'LEAN_PATH':str(out.resolve()),'LEAN_NUM_THREADS':'1'}
tool=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean';built={};started=time.monotonic();total=0
s=log.read_text();verified={}
for block in re.split(r'^BUILD ',s,flags=re.M)[1:]:
 m=block.splitlines()[0];o=out.joinpath(*m.split('.')).with_suffix('.olean');mm=re.search(r'elapsed ([\d.]+) peak-child-KiB \d+ exit 0',block)
 if mm and o.exists() and 'warning:' not in block:verified[m]=float(mm[1])
assert 'MODULES' in s and verified.get('LoomE3') is not None and verified.get('Main') is not None
print('SAME-CARD FRESH WALK MODULES',len(verified),flush=True)
def rec(m):
 global total
 if m in built:return built[m]
 p=src.joinpath(*m.split('.')).with_suffix('.lean');old=prior/p.relative_to(src)
 deps=[rec(x) for x in re.findall(r'^import (LoomE3\S*)',p.read_text(),re.M)]
 o=out.joinpath(*m.split('.')).with_suffix('.olean');o.parent.mkdir(parents=True,exist_ok=True)
 diff=(m not in verified) or not old.exists() or old.read_bytes()!=p.read_bytes() or any(deps)
 if diff or not o.exists():
  if o.exists():o.unlink()
  print('BUILD',m,flush=True)
  rr=subprocess.run(['flock',str(root/'loom-workshop-r5/build.lock'),'python','-B',str(root/'q0528/work/timed.py'),str(tool),'-j1','-s131072','-o',str(o.resolve()),str(p.resolve())],env=env,capture_output=True,text=True)
  print(rr.stdout,rr.stderr,flush=True)
  if rr.returncode or 'warning:' in rr.stdout+rr.stderr:raise SystemExit(1)
  mm=re.search(r'elapsed ([\d.]+)',rr.stdout)
  if mm:total+=float(mm[1])
  built[m]=True
 else:built[m]=False
 return built[m]
rec('LoomE3');rec('Main')
print('MODULES',len(built),'extensions',sum(built.values()),'compute elapsed-sum extension',total,'wall extension',time.monotonic()-started,flush=True)
