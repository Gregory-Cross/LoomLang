import pathlib,sys,subprocess,json,hashlib,resource,fcntl,shutil
Q=pathlib.Path(__file__).resolve().parent.parent;D=Q/'delivery';I=Q/'inputs';W=Q/'work';R=W/'gate';R.mkdir(exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
sys.path.insert(0,str(I/'compiler/m2/machine'))
from a1_bundle import bundle
from a1_emit import written,emit
P=next((I/'dot-deliveries').glob('*0473*'));H=next((I/'dot-deliveries').glob('*0302*'))
def sha(b):return hashlib.sha256(b).hexdigest()
def run(argv,cwd):
 p=subprocess.run(argv,cwd=cwd,capture_output=True,timeout=20)
 return dict(exit=p.returncode,stdout_sha256=sha(p.stdout),stderr_sha256=sha(p.stderr),bytes=len(p.stdout))
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a+')
for n,stem in [('analysis-cell-zero','self'),('rule-cell-zero','rules')]:
 b=(W/(n+'.json')).read_bytes();units,_=bundle(b,'production',None,0)
 for name,data in units.items():
  if name!='program.c':(R/name).write_bytes(data)
 shim=R/'shim';shim.mkdir(exist_ok=True)
 for k in ('windows.h','io.h'):shutil.copyfile(H/'compiler'/k,shim/k)
 # Instrument only a new entry point: unchanged valid() source is invoked directly.
 # No execution of generated body or any malformed offer.
 rt=R/'m1_runtime.c';orig=rt.read_bytes();rt.write_bytes(orig+b'\nint main(void) { return valid(a1_image()) ? 0 : 2; }\n')
 flags=['gcc','-std=gnu11','-O1','-DA1_DEVELOPMENT=0','-DA1_FILL=0','-Ishim','-ffunction-sections','-fdata-sections']
 for variant,src in [('good',units['program.c']),('mutant',(W/(n+'.c')).read_bytes())]:
  # production bundle prepends flags/macros to program.c; preserve exactly prefix of raw emitter.
  raw=emit(b,'production')[0]
  if variant=='mutant':
   assert units['program.c'].endswith(raw)
   src=units['program.c'][:-len(raw)]+src
  (R/'program.c').write_bytes(src)
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:
   a=run(flags+['-c','m1_runtime.c','-o','rt.o'],R);c=run(flags+['-c','program.c','-o','pr.o'],R)
   l=run(['gcc','-Wl,--gc-sections','rt.o','pr.o','-o','gate'],R) if a['exit']==c['exit']==0 else {}
   z=run(['./gate'],R) if l.get('exit')==0 else {}
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  print(json.dumps(dict(case=n,variant=variant,runtime_source_sha256=sha(orig),program_sha256=sha(src),runtime_compile=a,program_compile=c,link=l,gate=z)),flush=True)
