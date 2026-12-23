import pathlib,json,hashlib,resource,subprocess,sys,time,os,fcntl,importlib.util,shutil
D=pathlib.Path(__file__).resolve().parent; Q=D.parent; I=Q/'inputs'; W=Q/'work'; W.mkdir(exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16<<20,16<<20))
sha=lambda b:hashlib.sha256(b).hexdigest()
for f in json.loads((Q/'public-inputs.json').read_text())['files']:
 b=(I/f['path']).read_bytes();assert len(b)==f['bytes'] and sha(b)==f['sha256']
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def prior(n):return next((I/'dot-deliveries').glob('*'+n+'-*'))
H=prior('0302')
env={'PATH':str(Q.parent/'loom-workshop-r5/prefix/bin')+':/usr/bin:/bin','LC_ALL':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1'}
sys.path.insert(0,str(I/'compiler/m2/machine'))
from a1_bundle import bundle
from a1_emit import emit,prepare
refmod=load('ref469',I/'reference/ocaml/run.py')
def command(args,cwd,timeout=15,inp=None,ready=False):
 t=time.monotonic();rf=wf=None;e=env.copy()
 if ready:
  rf,wf=os.pipe();os.set_blocking(rf,False);e['LOOM_M1_READY']=str(wf)
 try:
  p=subprocess.Popen(args,cwd=cwd,env=e,stdin=subprocess.PIPE if inp is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(wf,) if ready else ())
  if ready:os.close(wf);wf=None
  try: out,err=p.communicate(inp,timeout=timeout);status='EXIT'
  except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();status='TIMEOUT'
  marker=os.read(rf,2) if ready else None
  desc={'status':status,'exit':p.returncode,'seconds':round(time.monotonic()-t,6),'bytes':len(out),'sha256':sha(out),'lines':out.count(b'\n'),'stderr_head':err[:240].decode('utf8','replace').replace(str(Q),'q0469'),'ready':(marker==b'R') if ready else None}
  return desc,out
 finally:
  if wf is not None:os.close(wf)
  if rf is not None:os.close(rf)
def build():
 p=W/'ref';p.mkdir(exist_ok=True)
 locks=refmod.lock_entries(refmod.SOURCE_LOCK+refmod.SWITCH_LOCKS['regular'],18)
 for n,h in locks.items():
  f=I/'reference/ocaml/src'/('probe_switch_regular.ml' if n.name=='probe_switch.ml' else n.name);assert sha(f.read_bytes())==h['sha256']
 names=refmod.stage_sources(p,False,locks);expect=locks.copy()
 for n,bb in refmod.REGULAR_SOURCES.items():expect[pathlib.Path(n)]=refmod.expected_binding(n,bb)
 assert all(refmod.binding(p/n,n)==expect[pathlib.Path(n)] for n in names)
 shutil.copyfile(H/'evaluator/compat.ml',p/'compat.ml')
 mods='nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split();cmds=[['ocamlopt','-c','compat.ml']]
 for n in mods:
  for ext in ('.mli','.ml'):
   if (p/(n+ext)).exists():cmds.append(['ocamlopt','-open','Compat','-c',n+ext])
 cmds.append(['ocamlopt','-o','evaluator','compat.cmx']+[x+'.cmx' for x in mods])
 for cmd in cmds:
  a,b=command(cmd,p,45);log('BUILD',{'cmd':cmd,**a});assert a['exit']==0
 shim=W/'shim';shim.mkdir(exist_ok=True)
 for n in ('windows.h','io.h'):shutil.copyfile(H/'compiler'/n,shim/n)
def log(n,row):
 with (D/(n+'.jsonl')).open('a') as f:f.write(json.dumps(row)+'\n')
def complete(a,out):
 if a['status']!='EXIT' or a['exit']!=0 or a['ready'] is False:return False
 try:return json.loads(out.splitlines()[-1]).get('kind') in ('public-projection','pre-entry')
 except:return False
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a+')
def locked(fn,*args):
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:return fn(*args)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
gcc=['gcc','-std=gnu11','-O1','-DA1_DEVELOPMENT=0','-I../shim']
def cc(p,n,output):
 a,_=command(gcc+['-c',n,'-o',output],p,45);return a
def link(p,obj,img,mut='m1_records.o'):
 a,_=command(['gcc',obj,'m1_nat.o','m1_admission.o','m1_runtime.o',mut,'child.o','live.o','-o',img],p,8);return a
locked(build)
p=W/'runtime';p.mkdir(exist_ok=True);panel=[];basekey=None
for k,src in enumerate(json.loads((D/'STORED.json').read_text())['frozen_panel']+[x['path'] for x in json.loads((D/'NEW.json').read_text())]):
 b=((D if src.startswith('new/') else I)/src).read_bytes();d=json.loads(b); ident=f'S{k:02}';key=d['batch']+'/'+d['start']
 try:
  units,meta=bundle(b,'production',None,0)
  h=sha(b''.join(x.encode()+b'\0'+y for x,y in sorted(units.items()) if x!='program.c'))
  if basekey is None:
   basekey=h
   for n,v in units.items():
    if n!='program.c':(p/n).write_bytes(v)
   for f in p.glob('*.c'):
    a=locked(cc,p,f.name,f.stem+'.o');log('BUILD',{'unit':f.name,**a});assert a['exit']==0
  assert h==basekey,'bundle differs'
  (p/'program.c').write_bytes(units['program.c']);a=locked(cc,p,'program.c',ident+'.o')
  if a['exit']!=0:raise ValueError(a)
  a=locked(link,p,ident+'.o','image')
  if a['exit']!=0:raise ValueError(a)
  for o in ('ordinary','linked-exact'):
   _,offer,_=prepare(b,o)
   ra,rr=command([str(W/'ref/evaluator'),key,o,'program-stdin',str(len(b))],W,8,b)
   ga,gr=command([str(p/'image')],p,8,offer,True)
   good=complete(ra,rr) and complete(ga,gr) and rr==gr
   log('BASELINE',dict(id=ident,source=src,observer=o,ref=ra,good=ga,eligible=good))
   if good:panel.append((ident,o,offer,rr))
 except Exception as e:log('BASELINE',dict(id=ident,source=src,error=str(e).replace(str(Q),'q0469'),eligible=False))
 print(ident,src,len(panel),flush=True)
s=(I/'compiler/m2/runtime/a1_records.c').read_text();original=(p/'m1_records.c').read_bytes();assert original.endswith(s.encode());prefix=original[:-len(s.encode())]
def mutant(f):
 lines=s.splitlines(True);i=f['line']-1;l=lines[i];a,b=f['start'],f['end'];assert l[a:b]==f['old'];lines[i]=l[:a]+f['new']+l[b:]
 (p/'mut.c').write_bytes(prefix+''.join(lines).encode());a=cc(p,'mut.c','mut.o');log('MUT-COMPILE',dict(id=f['id'],**a))
 if a['exit']!=0:return
 for ident in dict.fromkeys(x[0] for x in panel):
  a=link(p,ident+'.o','mutimage','mut.o')
  if a['exit']!=0:log('MATRIX',dict(fault=f['id'],start=ident,status='LINK_FAIL'));continue
  for st,o,offer,rr in panel:
   if st!=ident:continue
   a,raw=command([str(p/'mutimage')],p,8,offer,True)
   st='DIFFERENT' if complete(a,raw) and raw!=rr else 'EQUAL' if complete(a,raw) else 'INCOMPLETE'
   diff=next((i for i,(x,y) in enumerate(zip(raw.splitlines(),rr.splitlines()),1) if x!=y),None)
   log('MATRIX',dict(fault=f['id'],start=ident,observer=o,test_result=st,first_diff=diff,**a))
t=time.monotonic()
for f in json.loads((D/'FAULTS.json').read_text()):
 if time.monotonic()-t>220:break
 locked(mutant,f);print(f['id'],flush=True);time.sleep(.01)
