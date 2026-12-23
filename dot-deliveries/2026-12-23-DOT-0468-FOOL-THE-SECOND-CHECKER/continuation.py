import pathlib,json,hashlib,base64,gzip,resource,subprocess,sys,time,os,fcntl,importlib.util,collections,shutil,re
Q=pathlib.Path(__file__).resolve().parent.parent; I=Q/'inputs';D=Q/'delivery';W=Q/'work';W.mkdir(exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
resource.setrlimit(resource.RLIMIT_FSIZE,(16<<20,16<<20))
sha=lambda x:hashlib.sha256(x).hexdigest()
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def prior(n):return next((I/'dot-deliveries').glob('*'+n+'-*'))
for f in json.loads((Q/'public-inputs.json').read_text())['files']:
 b=(I/f['path']).read_bytes();assert len(b)==f['bytes'] and sha(b)==f['sha256'],f['path']
sys.path.insert(0,str(I/'compiler/m2/machine'))
from a1_emit import emit,written,prepare
from a1_bundle import bundle
refmod=load('ref468',I/'reference/ocaml/run.py')
H=prior('0302')
peer=next((I/'cloud-deliveries').glob('*compiled-certificate'))/'certify/certify.py'
def gen():
 R=prior('0449');m=json.loads((R/'BLIND-ARCHIVE.json').read_text());z=base64.b64decode(b''.join((R/a['path']).read_bytes() for a in m['parts']));assert sha(z)==m['gzip_sha256'];raw=gzip.decompress(z);assert sha(raw)==m['raw_sha256'];B={}
 for a,x in zip(json.loads(raw),m['files']):
  b=base64.b64decode(a['data']);assert sha(b)==x['sha256'];B[x['path']]=b
 out=[]
 for a in json.loads((R/'BLIND-RULES.json').read_text()):
  b=B[a['start']];c=B[a['mutant']];assert sha(b)==a['start_sha256'] and sha(c)==a['mutant_sha256'];g,_=emit(b,'production');assert sha(g)==a['good_c_sha256'];out.append(('prior',a['id'],b,c,g,a['observer'],a['rule']))
 # New source panel uses real stored starts; harmless syntax changes and bounded logical field mutations only.
 seen=set();i=0
 for p in sorted((I/'reference/ocaml').glob('*program-starts.json')):
  for d in json.loads(p.read_bytes()):
   if not isinstance(d,dict):continue
   try:
    b=written(d);g,_=emit(b,'production')
   except Exception:continue
   if sha(g) in seen:continue
   seen.add(sha(g)); i+=1
   for k,c in enumerate([g.replace(b'#include "a1.h"\n',b'#include "a1.h"\n/* harmless comment */\n',1),g.replace(b'goto stop;',b'goto stop; ',1),g.replace(b'if(!a1_step',b'if( !a1_step',1),g+b'\n',g.replace(b'empty read source',b'vacant read source',1)]):
    if c!=g:out.append(('benign',f'new-{i}-{k}',b,c,g,'linked-exact',f'benign-{k}'))
   # Swap two operands in pass array, swap two valid sibling step calls, reverse add/sub.
   for k,pat in enumerate([rb'frame\[(\d+)\],frame\[(\d+)\]',rb'(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)(if\(!a1_step\(r,&f,\d+\)\) goto stop;\n)']):
    m=re.search(pat,g)
    if m:
     s=(b'frame['+m[2]+b'],frame['+m[1]+b']') if k==0 else m[2]+m[1]
     c=g[:m.start()]+s+g[m.end():]
     if c!=g:out.append(('fresh',f'fresh-{i}-{k}',b,c,g,'linked-exact',f'swap-{k}'))
 return out
panel=gen()
(D/'PANEL.json').write_text(json.dumps([dict(cohort=t,id=n,doc=sha(b),text=sha(c),good=sha(g),observer=o,rule=r) for t,n,b,c,g,o,r in panel],indent=2)+'\n')
(D/'PANEL.sha256').write_text(sha((D/'PANEL.json').read_bytes())+'  PANEL.json\n')
print('panel',collections.Counter(t for t,*_ in panel),flush=True)
env={'PATH':str(Q.parent/'loom-workshop-r5/prefix/bin')+':/usr/bin:/bin','LC_ALL':'C.UTF-8','PYTHONDONTWRITEBYTECODE':'1'}
sys.path.insert(0,str(I/'compiler/m2/machine'))
from a1_bundle import bundle
from a1_emit import emit,prepare
refmod=load('ref455',I/'reference/ocaml/run.py')
def command(args, cwd,timeout=15,inp=None,ready=False):
 t=time.monotonic();rf=wf=None;e=env.copy()
 if ready:
  rf,wf=os.pipe();os.set_blocking(rf,False);e['LOOM_M1_READY']=str(wf)
 try:
  p=subprocess.Popen(args,cwd=cwd,env=e,stdin=subprocess.PIPE if inp is not None else subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(wf,) if ready else ())
  if ready:os.close(wf);wf=None
  try: out,err=p.communicate(inp,timeout=timeout);status='EXIT'
  except subprocess.TimeoutExpired:p.kill();out,err=p.communicate();status='TIMEOUT'
  marker=os.read(rf,2) if ready else None
  desc={'status':status,'exit':p.returncode,'seconds':round(time.monotonic()-t,6),'bytes':len(out),'sha256':sha(out),'lines':out.count(b'\n'),'stderr_head':err[:600].decode('utf8','replace').replace(str(Q),'q0468'),'ready':(marker==b'R') if ready else None}
  return desc,out
 finally:
  if wf is not None:os.close(wf)
  if rf is not None:os.close(rf)
def build():
 p=W/'ref';p.mkdir(exist_ok=True)
 locks=refmod.lock_entries(refmod.SOURCE_LOCK+refmod.SWITCH_LOCKS['regular'],18)
 for n,h in locks.items():
  f=I/'reference/ocaml/src'/('probe_switch_regular.ml' if n.name=='probe_switch.ml' else n.name)
  assert sha(f.read_bytes())==h['sha256']
 names=refmod.stage_sources(p,False,locks)
 expect=locks.copy()
 for n,bb in refmod.REGULAR_SOURCES.items():expect[pathlib.Path(n)]=refmod.expected_binding(n,bb)
 assert all(refmod.binding(p/n,n)==expect[pathlib.Path(n)] for n in names)
 shutil.copyfile(H/'evaluator/compat.ml',p/'compat.ml')
 mods='nat json json_in probe_switch core resolved_graph arithmetic program admission driver'.split()
 cmds=[['ocamlopt','-c','compat.ml']]
 for n in mods:
  for ext in ('.mli','.ml'):
   if (p/(n+ext)).exists():cmds.append(['ocamlopt','-open','Compat','-c',n+ext])
 cmds.append(['ocamlopt','-o','evaluator','compat.cmx']+[x+'.cmx' for x in mods])
 with (D/'BUILD.log').open('w') as log:
  for cmd in cmds:
   a,b=command(cmd,p,60);log.write(json.dumps({'cmd':cmd,**a})+'\n');log.flush();assert a['exit']==0 and a['status']=='EXIT'
  log.write('evaluator SHA256 '+sha((p/'evaluator').read_bytes())+'\n')
  log.write('staged source digests '+json.dumps({n:sha((p/n).read_bytes()) for n in names})+'\n')
 shim=W/'shim';shim.mkdir(exist_ok=True)
 for n in ('windows.h','io.h'):shutil.copyfile(H/'compiler'/n,shim/n)
def comp(src,units):
 prefix=units['program.c'][:units['program.c'].index(b'#include "a1.h"')]
 assert units['program.c']==prefix+basegood
 k=sha(b''.join(x.encode()+b'\0'+y for x,y in sorted(units.items()) if x!='program.c'))
 p=W/'runtime';p.mkdir(exist_ok=True)
 if not (p/'key').exists():
  for n,b in units.items():
   if n!='program.c':(p/n).write_bytes(b)
  for f in sorted(p.glob('*.c')):
   a,_=command(['gcc','-std=gnu11','-O2','-Wall','-Wextra','-DA1_DEVELOPMENT=0','-I../shim','-c',f.name,'-o',f.stem+'.o'],p,45)
   with (D/'BUILD.log').open('a') as l:l.write(json.dumps({'unit':f.name,**a})+'\n')
   assert a['exit']==0,a
  (p/'key').write_text(k)
 assert (p/'key').read_text()==k,'runtime bundle changes'
 (p/'program.c').write_bytes(prefix+src)
 a,_=command(['gcc','-std=gnu11','-O2','-Wall','-Wextra','-DA1_DEVELOPMENT=0','-I../shim','program.c',*[x.name for x in sorted(p.glob('*.o'))],'-o','image'],p,10)
 return a,p/'image'
def complete(a,out):
 if a['status']!='EXIT' or a['exit']!=0 or (a['ready'] is False):return False
 try:
  last=json.loads(out.splitlines()[-1]);return last.get('kind')=='public-projection'
 except Exception:return False
def firstdiff(a,b):
 for i,(x,y) in enumerate(zip(a.splitlines(),b.splitlines()),1):
  if x!=y:return {'line':i,'ref':x[:300].decode('utf8','replace'),'actual':y[:300].decode('utf8','replace')}
 return {'line':min(len(a.splitlines()),len(b.splitlines()))+1,'length_diff':True}
check=load('peer468',peer)
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a+')
fcntl.flock(lock,fcntl.LOCK_EX)
try:build()
finally:fcntl.flock(lock,fcntl.LOCK_UN)
cache={}
prior_rows=[x for x in panel if x[0]=='prior']
seen=set();extra=[]
for _,n,b,c,g,o,r in prior_rows:
 if sha(g) in seen:continue
 seen.add(sha(g))
 for i in range(12):
  c=g.replace(b'empty read source',('empty read source note '+str(i)+' ').encode(),1)
  extra.append(('benign-r2',f'{n}-diag-{i}',b,c,g,o,'diagnostic suffix'))
 if len(seen)==5:break
panel=prior_rows[:10]+extra+prior_rows[10:]+[x for x in panel if x[0]!='prior']
(D/'CONTINUATION-PANEL.json').write_text(json.dumps([dict(cohort=t,id=n,doc=sha(b),text=sha(c),good=sha(g),observer=o,rule=r) for t,n,b,c,g,o,r in panel],indent=2)+'\n')
start=time.monotonic()
for j,(t,n,b,c,g,o,r) in enumerate(panel):
 if time.monotonic()-start>420:break
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  row=dict(id=n,cohort=t,rule=r)
  try:
   d=json.loads(b);row['checker_good']=check.check(d,g);row['checker']=check.check(d,c)
   basegood=g;units,_=bundle(b,'production',None,0);_,offer,_=prepare(b,o);key=(sha(b),o)
   if key not in cache:
    ra,rr=command([str(W/'ref/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],W,8,b)
    ca,img=comp(g,units);ga,gr=command([str(img)],img.parent,8,offer,True) if ca['exit']==0 else ({'status':'NO_BUILD'},b'')
    cache[key]=ra,rr,ga,gr,ca
   ra,rr,ga,gr,ca=cache[key];row.update(ref=ra,good_run=ga,good_compile=ca)
   ca,img=comp(c,units);row['mutant_compile']=ca
   if ca['exit']==0:
    ma,mr=command([str(img)],img.parent,8,offer,True);row['mutant_run']=ma;row['equal']=mr==rr;row['complete']=complete(ma,mr)
    if mr!=rr:row['first_diff']=firstdiff(rr,mr)
   row['baseline_ok']=rr==gr and complete(ra,rr) and complete(ga,gr)
  except Exception as e:row['error']=str(e).replace(str(Q),'q0468')[:600]
  with (D/'CONTINUATION.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
  print(j,n,row.get('checker'),row.get('equal'),flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
