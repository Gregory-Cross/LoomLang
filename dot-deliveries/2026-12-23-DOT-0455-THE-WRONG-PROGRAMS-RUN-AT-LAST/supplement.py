import pathlib,json,hashlib,base64,gzip,resource,subprocess,sys,time,os,fcntl,importlib.util,collections,shutil
Q=pathlib.Path(__file__).resolve().parent.parent; I=Q/'inputs';D=Q/'delivery';W=Q/'work'
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
resource.setrlimit(resource.RLIMIT_FSIZE,(16<<20,16<<20))
sha=lambda x:hashlib.sha256(x).hexdigest()
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def prior(n):return next((I/'dot-deliveries').glob('*'+n+'-*'))
for f in json.loads((Q/'public-inputs.json').read_text())['files']:
 b=(I/f['path']).read_bytes();assert len(b)==f['bytes'] and sha(b)==f['sha256'],f['path']
def archive(p,n):
 m=json.loads((p/(n+'-ARCHIVE.json')).read_text());a=[]
 for f in m['parts']:
  b=(p/(f.get('path') or f['name'])).read_bytes();assert sha(b)==f['sha256'] and len(b)==f.get('bytes',f.get('size'));a.append(b)
 z=base64.b64decode(b''.join(a));assert sha(z)==m['gzip_sha256']; raw=gzip.decompress(z);assert sha(raw)==m['raw_sha256'] and len(raw)==m['raw_size']
 out={}
 for f,y in zip(json.loads(raw),m['files']):
  b=base64.b64decode(f['data']);assert sha(b)==y['sha256'] and len(b)==y.get('bytes',y.get('size')) and f['path']==y['path'];out[f['path']]=b
 assert len(out)==len(m['files'])
 return out
P=prior('0438');R=prior('0449');V=prior('0453');H=prior('0302')
B=archive(R,'BLIND');A=archive(V,'VARIANTS')
check=load('check455',R/'checker.py')
rows=[];docs={};codes={};expected={r['id']:r for r in map(json.loads,(P/'TRIAL.jsonl').read_text().splitlines())}
for line in (P/'DOCS.jsonl').read_bytes().splitlines():
 d=json.loads(line);name=d['start'];c=('\n'.join(check.required_lines(d))+'\n').encode();b=(json.dumps(d,separators=(',',':'))+'\n').encode()
 assert sha(c)==expected[name]['sha256'] and len(c)==expected[name]['bytes'];docs[name]=b;codes[name]=c
canon=[('canonical',n,docs[n],codes[n],codes[n],'linked-exact',n) for n in docs]
blind=[]
for a in json.loads((R/'BLIND-RULES.json').read_text()):
 c=B[a['mutant']];b=B[a['start']];g=(I/a['good_c']).read_bytes();assert sha(c)==a['mutant_sha256'] and sha(b)==a['start_sha256'] and sha(g)==a['good_c_sha256']
 blind.append(('blind',a['id'],b,c,g,a['observer'],a['rule']))
benign=[]
for a in map(json.loads,(V/'BENIGN.jsonl').read_text().splitlines()):
 if a['new'][0]:continue
 name=a['id'];c=A['bank/benign/'+name+'.c'];b=docs[a['base']];g=codes[a['base']];assert sha(c)==a['sha256'] and sha(b)==a['start_sha256']
 benign.append(('benign',name,b,c,g,'linked-exact',a['rule']))
orig={x['id']:x for x in json.loads((R/'BLIND-RULES.json').read_text())}
panel=[('stored',n,docs[orig[n]['base']],c,g,o,r) for t,n,b,c,g,o,r in blind if orig[n]['start_sha256']!=orig[n]['good_document_sha256']]
assert len(panel)==70
assert all(sha(b)==orig[n]['good_document_sha256'] for t,n,b,c,g,o,r in panel)
(D/'PANEL-SUPP.json').write_text(json.dumps([{'cohort':t,'id':n,'start_sha256':sha(b),'mutant_sha256':sha(c),'good_sha256':sha(g),'observer':o,'rule':r} for t,n,b,c,g,o,r in panel],indent=2)+'\n')
(D/'PANEL-SUPP.sha256').write_text(sha((D/'PANEL-SUPP.json').read_bytes())+'  PANEL-SUPP.json\n')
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
  desc={'status':status,'exit':p.returncode,'seconds':round(time.monotonic()-t,6),'bytes':len(out),'sha256':sha(out),'lines':out.count(b'\n'),'stderr_head':err[:600].decode('utf8','replace').replace(str(Q),'q0455'),'ready':(marker==b'R') if ready else None}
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
 if a['exit']==0:a['image_sha256']=sha((p/'image').read_bytes())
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
lock=(Q.parent/'loom-workshop-r5/build.lock').open('a+')
start=time.monotonic()
fcntl.flock(lock,fcntl.LOCK_EX)
try:assert sha((W/'ref/evaluator').read_bytes())=='a89b0fde391e77b6c8eb12edfa3654400d4ab5ff7dbf7bc5db6102e51f1e6b09'
finally:fcntl.flock(lock,fcntl.LOCK_UN)
for j,(t,n,b,c,g,o,r) in enumerate(panel):
 if time.monotonic()-start>100:break
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  basegood=g;d=json.loads(b);key=d['batch']+'/'+d['start'];row={'id':n,'cohort':t,'rule':r,'observer':o}
  try:
   units,meta=bundle(b,'production',None,0)
   raw,_=emit(b,'production')
   if raw!=g:row.update(result='BASELINE_SOURCE_MISMATCH',generated_sha256=sha(raw),expected_sha256=sha(g))
   else:
    _,offer,_=prepare(b,o)
    ra,rr=command([str(W/'ref/evaluator'),key,o,'program-stdin',str(len(b))],W,8,b)
    ca,img=comp(g,units)
    row.update(ref=ra,good_compile=ca)
    if ca['exit']!=0:row['result']='BASELINE_COMPILE_FAIL'
    else:
     ga,gr=command([str(img)],img.parent,8,offer,True);row['good_run']=ga
     if not complete(ra,rr) or not complete(ga,gr) or rr!=gr:row['result']='BASELINE_RECORD_MISMATCH';row['first_difference']=firstdiff(rr,gr)
     elif t=='canonical':row['result']='MATCH'
     else:
      ca,img=comp(c,units);row['mutant_compile']=ca
      if ca['status']!='EXIT':row['result']='COMPILE_TIMEOUT'
      elif ca['exit']!=0:row['result']='COMPILE_REFUSED'
      else:
       ma,mr=command([str(img)],img.parent,8,offer,True);row['mutant_run']=ma
       if not complete(ma,mr):row['result']='MUTANT_RUNTIME_INCOMPLETE'
       elif mr==rr:row['result']='COMPLETE_EQUAL'
       else:row['result']='COMPLETE_DIFFERENT';row['first_difference']=firstdiff(rr,mr)
  except Exception as e:row.update(result='BLOCKED',error=str(e).replace(str(Q),'q0455')[:600])
  with (D/'RESULTS-SUPP.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
  print(j,n,row['result'],flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 if j%20==19:time.sleep(.05)
