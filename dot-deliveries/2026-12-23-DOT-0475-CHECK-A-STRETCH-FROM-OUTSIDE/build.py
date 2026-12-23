import pathlib,hashlib,subprocess,sys,os,importlib.util,shutil,fcntl,resource
D=pathlib.Path(__file__).resolve().parent;Q=D.parent;I=Q/'inputs';W=Q/'work/ref';W.mkdir(exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(32<<20,32<<20))
sha=lambda b:hashlib.sha256(b).hexdigest()
spec=importlib.util.spec_from_file_location('sealed_ref_build',I/'reference/ocaml/run.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
locks=r.lock_entries(r.SOURCE_LOCK+r.SWITCH_LOCKS['regular'],18)
for n,h in locks.items():
 f=I/'reference/ocaml/src'/('probe_switch_regular.ml' if n.name=='probe_switch.ml' else n.name);assert sha(f.read_bytes())==h['sha256']
names=r.stage_sources(W,False,locks);want=locks.copy()
for n,b in r.REGULAR_SOURCES.items():want[pathlib.Path(n)]=r.expected_binding(n,b)
assert all(r.binding(W/n,n)==want[pathlib.Path(n)] for n in names)
H=next((I/'dot-deliveries').glob('*0302*'));shutil.copyfile(H/'evaluator/compat.ml',W/'compat.ml')
mods='nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split();cmds=[['ocamlopt','-c','compat.ml']]
for n in mods:
 for ext in ('.mli','.ml'):
  if (W/(n+ext)).exists():cmds.append(['ocamlopt','-open','Compat','-c',n+ext])
cmds.append(['ocamlopt','-o','evaluator','compat.cmx']+[x+'.cmx' for x in mods])
env={'PATH':str(Q.parent/'loom-workshop-r5/prefix/bin')+':/usr/bin:/bin','LC_ALL':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1'}
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a+')
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 for cmd in cmds:
  p=subprocess.run(cmd,cwd=W,env=env,capture_output=True,timeout=45);print(cmd,p.returncode,sha(p.stdout),sha(p.stderr),flush=True);assert not p.returncode
finally:fcntl.flock(lock,fcntl.LOCK_UN)
print('regular pins',len(locks),'binary',sha((W/'evaluator').read_bytes()))
