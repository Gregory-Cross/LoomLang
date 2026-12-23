import pathlib,os,sys,resource,subprocess,time,json,hashlib,fcntl,shutil,importlib.util
Q=pathlib.Path(__file__).resolve().parent.parent;D=Q/'delivery';S=Q/'source';W=Q/'work';W.mkdir(exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16<<20,16<<20))
sys.path.insert(0,str(S/'compiler/m2/machine'))
from a1_emit import emit,written,prepare
from a1_bundle import bundle
sha=lambda b:hashlib.sha256(b).hexdigest()
H=next((Q/'inputs/dot-deliveries').glob('*0302*'))
def load(name,p):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
refmod=load('ref',S/'reference/ocaml/run.py')
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a+')
env={'PATH':str(Q.parent/'loom-workshop-r5/prefix/bin')+':/usr/bin:/bin','LC_ALL':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1'}
def command(args,cwd,inp=None,cap=30,ready=False):
 e=env.copy();rf=wf=None;start=time.monotonic()
 if ready:rf,wf=os.pipe();os.set_blocking(rf,False);e['LOOM_M1_READY']=str(wf)
 try:
  p=subprocess.Popen(args,cwd=cwd,env=e,stdin=subprocess.PIPE if inp is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(wf,) if ready else ())
  if wf is not None:os.close(wf);wf=None
  timed=False
  try:out,err=p.communicate(inp,timeout=cap)
  except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();timed=True
  # private raw records never delivered; only digests/statistics. Stderr only public diagnostic categories.
  diag=err.decode('utf8','replace')
  diagnostic=[l for l in diag.splitlines() if l.startswith(('m1 child: ','loom limit: '))]
  diagnostic=[l[:240] for l in diagnostic]
  return dict(exit=p.returncode,timeout=timed,seconds=round(time.monotonic()-start,6),bytes=len(out),lines=out.count(b'\n'),sha256=sha(out),stderr_sha256=sha(err),stderr_bytes=len(err),diagnostic=diagnostic,ready=os.read(rf,2)==b'R' if ready else None),out
 finally:
  if wf is not None:os.close(wf)
  if rf is not None:os.close(rf)
def build_ref():
 p=W/'ref';p.mkdir(exist_ok=True)
 if (p/'evaluator').exists():return
 locks=refmod.lock_entries(refmod.SOURCE_LOCK+refmod.SWITCH_LOCKS['regular'],18)
 # Combined-final patch deliberately changes program.ml; all other source locks still checked.
 for n,lockrow in locks.items():
  src=S/'reference/ocaml/src'/('probe_switch_regular.ml' if n.name=='probe_switch.ml' else n.as_posix())
  actual=refmod.binding(src,n.as_posix())
  if n.name=='program.ml':
   print('candidate lock',json.dumps({'old':lockrow,'candidate':actual}),file=sys.stderr)
   locks[n]=actual
  else:assert actual==lockrow,(n,actual,lockrow)
 names=refmod.stage_sources(p,False,locks);expect=locks.copy()
 for n,b in refmod.REGULAR_SOURCES.items():expect[pathlib.Path(n)]=refmod.expected_binding(n,b)
 for n in names:
  actual=refmod.binding(p/n,n)
  if n=='program.ml':print('candidate staged program',json.dumps(actual),file=sys.stderr)
  else:assert actual==expect[pathlib.Path(n)],n
 shutil.copyfile(H/'evaluator/compat.ml',p/'compat.ml')
 mods='nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split()
 cmds=[['ocamlopt','-c','compat.ml']]
 for n in mods:
  for x in ('.mli','.ml'):
   if (p/(n+x)).exists():cmds.append(['ocamlopt','-open','Compat','-c',n+x])
 cmds.append(['ocamlopt','-o','evaluator','compat.cmx']+[x+'.cmx' for x in mods])
 for cmd in cmds:
  a,_=command(cmd,p,cap=60);print(json.dumps(dict(build=cmd,**a)),file=sys.stderr,flush=True);assert a['exit']==0
 print('ref image',sha((p/'evaluator').read_bytes()),file=sys.stderr)
def comp(b,observer):
 units,meta=bundle(b,'production',None,0)
 # runtime key excludes program.c but binds every remaining unit.
 k=sha(b''.join(x.encode()+b'\0'+y for x,y in sorted(units.items()) if x!='program.c'));p=W/('runtime-'+k[:12]);p.mkdir(exist_ok=True)
 shim=W/'shim';shim.mkdir(exist_ok=True)
 for n in ('windows.h','io.h'):shutil.copyfile(H/'compiler'/n,shim/n)
 if not (p/'key').exists():
  for n,v in units.items():
   if n!='program.c':(p/n).write_bytes(v)
  for f in sorted(p.glob('*.c')):
   if f.name=='program.c':continue
   a,_=command(['gcc','-std=gnu11','-O2','-Wall','-Wextra','-DA1_DEVELOPMENT=0','-I../shim','-c',f.name,'-o',f.stem+'.o'],p,cap=45)
   print(json.dumps(dict(unit=f.name,**a)),file=sys.stderr,flush=True);assert a['exit']==0
  (p/'key').write_text(k)
 (p/'program.c').write_bytes(units['program.c'])
 a,_=command(['gcc','-std=gnu11','-O2','-Wall','-Wextra','-DA1_DEVELOPMENT=0','-I../shim','program.c',*[x.name for x in sorted(p.glob('*.o'))],'-o','image'],p,cap=15)
 if a['exit']!=0:return a,None,None,sha(units['program.c'])
 _,offer,_=prepare(b,observer);return a,p/'image',offer,sha(units['program.c'])
def result(raw):
 try:x=json.loads(raw.splitlines()[-1]);return x.get('kind'),x.get('projection',{}).get('result') if isinstance(x.get('projection'),dict) else None
 except:return None,None
def trial(d,o,ref=True):
 b=written(d);out=dict(name=d['start'],profile=d['context']['descriptors']['profile'],observer=o,input_sha256=sha(b))
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  if ref:
   a,rr=command([str(W/'ref/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],W,b,cap=30);out['ref']=a;out['ref_terminal_kind']=result(rr)[0];out['ref_result']=result(rr)[1]
  c,img,offer,h=comp(b,o);out.update(build=c,text_sha256=h)
  if img:
   a,mr=command([str(img)],img.parent,offer,cap=60,ready=True);out.update(native=a,native_terminal_kind=result(mr)[0],native_result=result(mr)[1]);out['equal']=bool(ref and rr==mr and a['exit']==out['ref']['exit'] and not a['timeout'] and not out['ref']['timeout']);out['prefix_lines']=sum(1 for _ in __import__('itertools').takewhile(lambda pair:pair[0]==pair[1],zip(rr.splitlines(),mr.splitlines()))) if ref else None
 except Exception as ex:out['blocked_category']=type(ex).__name__;out['blocked_reason']=str(ex).replace(str(Q),'<scratch>')[:180]
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 return out
