import pathlib,shutil,subprocess,resource,fcntl,os,hashlib
Q=pathlib.Path(__file__).resolve().parent.parent
W=Q/'build'; W.mkdir(exist_ok=True)
S=Q/'tree/reference/ocaml/src'
H=next((Q/'inputs/dot-deliveries').glob('*0302*'))
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
env={'PATH':str(Q.parent/'loom-workshop-r5/prefix/bin')+':/usr/bin:/bin','LC_ALL':'C.UTF-8'}
with open(Q.parent/'loom-workshop-r5/build.lock','a+') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 import importlib.util
 spec=importlib.util.spec_from_file_location('ref',Q/'tree/reference/ocaml/run.py')
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 locks=mod.lock_entries(mod.SOURCE_LOCK+mod.SWITCH_LOCKS['regular'],18)
 n=pathlib.Path('program.ml');locks[n]=mod.binding(S/n,n.as_posix())
 names=mod.stage_sources(W,False,locks)
 expect=locks.copy()
 for n,b in mod.REGULAR_SOURCES.items():expect[pathlib.Path(n)]=mod.expected_binding(n,b)
 assert all(mod.binding(W/n,n)==expect[pathlib.Path(n)] for n in names if n!='program.ml')
 print('staged source locks matched except repaired program.ml',flush=True)
 shutil.copyfile(H/'evaluator/compat.ml',W/'compat.ml')
 def run(*args):print('COMMAND',*args,flush=True);subprocess.run(args,cwd=W,env=env,check=True,timeout=90)
 run('ocamlopt','-version');run('ocamlopt','-c','compat.ml')
 mods='nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split()
 for m in mods:
  for ext in ['.mli','.ml']:
   if (W/(m+ext)).exists():run('ocamlopt','-open','Compat','-c',m+ext)
 run('ocamlopt','-o','evaluator','compat.cmx',*[m+'.cmx' for m in mods])
 print('image SHA256',hashlib.sha256((W/'evaluator').read_bytes()).hexdigest())
