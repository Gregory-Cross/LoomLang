"""Syntax-only partial exact runtime bundle. No generation, linking, executing."""
from pathlib import Path
import sys,json,hashlib,subprocess,resource,fcntl,signal,time,re
w=Path(sys.argv[1]);q=Path(sys.argv[2]);lock=Path(sys.argv[3]);out=Path(sys.argv[4]);src=w/'tree/compiler/m2/runtime';d=w/'syntax';d.mkdir()
shim=q/'inputs/dot-deliveries/2026-12-24-DOT-0611-COMPILE-ON-LINUX-WITH-ONE-COMMAND/linux-shim'
H=lambda b:hashlib.sha256(b).hexdigest()
hdrs=['a1.h','a1_nat.h','a1_case.h','a1_analysis.h','a1_rules.h','a1_order.h','a4_nat.h','a4_event.h','m1_internal.h','m1_nat.h','m1_runtime.h','live.h']
prefix=b'#define LOOM_A1 1\n#define LOOM_A2 1\n#define LOOM_A3 1\n#define LOOM_A4 1\n#define A1_FILL 0\n#define A1_DEPTH 64\n'
for name in hdrs:
 b=(src/name).read_bytes()
 if name=='a1.h':
  guard=b'#if A1_DEVELOPMENT';assert b.count(guard)==1;b=b.replace(guard,b'#if 0')
 (d/name).write_bytes(b)
units={'m1_nat.c':['m1_nat.c'],'m1_admission.c':['a1_nat.c','a4_nat.c'],'m1_runtime.c':['a1_runtime.c'],'m1_records.c':['a1_records.c'],'live.c':['live.c']}
for name,paths in units.items():(d/name).write_bytes(prefix+b''.join((src/p).read_bytes() for p in paths))
def lim():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def expire(*_):raise TimeoutError
signal.signal(signal.SIGALRM,expire)
with out.open('w') as f:
 for o in [0,1,2]:
  for unit in units:
   with lock.open('rb') as l:
    try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
    except TimeoutError:print('deferred',o,unit);continue
    finally:signal.alarm(0)
    t=time.monotonic()
    try:
     cmd=['gcc','-std=c11','-O'+str(o),'-fno-inline','-fno-lto','-D_POSIX_C_SOURCE=200809L','-Wall','-Wextra','-Wpedantic','-I',str(shim),'-I',str(d),'-fsyntax-only',unit]
     p=subprocess.run(cmd,cwd=d,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=lim,timeout=30)
     err=p.stderr.decode(errors='replace');cats=[]
     for line in err.splitlines():
      # Only ordinary warning/error category and location; detailed lines kept private.
      if 'warning:' in line or 'error:' in line:
       cat=re.search(r'\[(-W[^\]]+)\]',line);loc=re.search(r'([A-Za-z0-9_.-]+\.[ch]):(\d+):',line)
       cats.append(dict(kind='warning' if 'warning:' in line else 'error',category=cat[1] if cat else 'uncategorized',file=loc[1] if loc else None,line=int(loc[2]) if loc else None))
     r=dict(arm='GCC14-O'+str(o),unit=unit,source_sha=H((d/unit).read_bytes()),exit=p.returncode,stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr),stderr_sha=H(p.stderr),categories=cats,seconds=round(time.monotonic()-t,6),scope='syntax-only')
     (d/('O'+str(o)+'-'+unit+'.stderr')).write_bytes(p.stderr)
    except subprocess.TimeoutExpired:r=dict(arm='GCC14-O'+str(o),unit=unit,exit=None,scope='syntax-only',reason='timeout')
    finally:fcntl.flock(l,fcntl.LOCK_UN)
   f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush();print(r['arm'],unit,r['exit'],len(r.get('categories',[])),flush=True)
