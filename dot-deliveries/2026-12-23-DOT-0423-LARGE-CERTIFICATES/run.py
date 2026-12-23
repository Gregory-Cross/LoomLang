"""Run exact 0393 desk model and historical bound evaluator independently.
Model dependency: bound 0393/common.py; binary SHA recorded by 0302/0371.
Pass explicit local staging paths (not user evidence)."""
import sys,os,json,time,hashlib,resource,tempfile,subprocess,fcntl,pathlib
from checkers import *
def rss():return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
ROOT=pathlib.Path(__file__).parent
if len(sys.argv)!=5:raise SystemExit('usage: run.py MODE COMMON_PY HISTORICAL_EVALUATOR SHARED_LOCK')
mode,cm,binpath,lockpath=sys.argv[1:]
# only read and import the exact bound common.py
import importlib.util
spec=importlib.util.spec_from_file_location('bound_common',cm);common=importlib.util.module_from_spec(spec);sys.modules['bound_common']=common;spec.loader.exec_module(common)
assert sha(pathlib.Path(binpath).read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
MEM=1<<30;CAP=64<<20
resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM))
def model(doc):
 t=time.monotonic();r,m=common.modeled(doc,timeout_s=15,Wcap=10**9,Ecap=10**8)
 r.update(time_s=round(time.monotonic()-t,6),model_process_peak_rss_kib=rss(),doc_bytes=len(enc(doc)),doc_sha256=sha(enc(doc)))
 return r
def native(doc):
 raw=enc(doc);argv=[binpath,doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))]
 def limits():resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
 with open(lockpath,'ab')as l,tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e,tempfile.NamedTemporaryFile()as mt:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();fault=None;rc=None
  mem=None
  with tempfile.TemporaryFile()as inp:
   inp.write(raw);inp.seek(0)
   try:
    proc=subprocess.Popen(argv,stdin=inp,stdout=o,stderr=e,preexec_fn=limits)
    deadline=time.monotonic()+5
    while True:
     pid,st,usage=os.wait4(proc.pid,os.WNOHANG)
     if pid:break
     if time.monotonic()>=deadline:
      proc.kill();pid,st,usage=os.wait4(proc.pid,0);fault='time';break
     time.sleep(.01)
    rc=os.waitstatus_to_exitcode(st);proc.returncode=rc;mem=usage.ru_maxrss
   except OSError as ex:fault='launch-'+type(ex).__name__
  wall=time.monotonic()-t;nb=o.tell();ne=e.tell();o.seek(0);e.seek(0)
  h=hashlib.sha256();err=e.read();p=None;W=C=E=0;bad=None;pre=None;lines=0
  if nb>=CAP or ne>=CAP:fault='stream-cap'
  if fault:
   for x in iter(lambda:o.read(1<<20),b''):h.update(x)
  else:
   for x in o:
    lines+=1;h.update(x)
    try:r=json.loads(x)
    except ValueError:bad='invalid-json';continue
    if r.get('kind')=='private-event':
     W,C=r.get('committed_pair',[W,C]);E=r.get('committed_prefix_after',E)
    elif r.get('kind')=='pre-entry':pre=r.get('report')
    elif r.get('kind')=='public-projection':p=r.get('projection')
  fcntl.flock(l,fcntl.LOCK_UN)
  ok=(fault is None and rc==0 and not err and not bad and p is not None and 'result'in p)
  out=dict(status='RETURN'if ok else 'CAP'if fault else 'OTHER',fault=fault,exit=rc,time_s=round(wall,6),peak_rss_kib=mem,doc_bytes=len(raw),doc_sha256=sha(raw),record_bytes=nb,record_sha256=h.hexdigest(),record_lines=None if fault else lines,stderr_bytes=ne,stderr_sha256=sha(err),pre=pre)
  # Only complete success has full paid pair.
  if ok:out.update(result=p['result'],W=W,C=C,E=E)
  return out
def oracle(name,value,j):
 # Separate direct arithmetic predicate, used for coverage and wrong examples only.
 op,i,k=j;n=N[name];r=value[i]
 if name=='square':
  if op==0:return len(r)==3 and r[2]>0 and r[0]+r[2]<=112 and r[1]+r[2]<=112
  if op==2:return sum(x[2]**2 for x in value)==112**2
  s=value[k];return r[2]!=s[2] and any(x[d]+x[2]<=y[d]for x,y in ((r,s),(s,r))for d in range(2))
 if op==0:return len(r)==n and set(r)<={0,1} and (name=='sylvester' or r[i]==0 and sum(r)=={'petersen':3,'hoffman':7}[name])
 s=value[k]
 if name=='sylvester':return sum(x!=y for x,y in zip(r,s))==n//2
 return r[k]==s[i] and r[k]+sum(x*y for x,y in zip(r,s))==1
objects=certificates()
if mode=='model':
 out=ROOT/'MODEL.jsonl'
 with out.open('x',buffering=1)as f:
  for name,v in objects.items():
   jobs=duties(name)
   variants=[('full',v,jobs,1)]+[(f'prefix{n}',v,jobs[:n],1)for n in (1,2,4,8,16,32,64)if n<len(jobs)]
   # Include a representative nontrivial arithmetic pair (not just row tests) for each family.
   variants += [('pair01',v,[(1,0,1)],1)]
   if name=='square':variants += [('area',v,[(2,0,0)],1)]
   for k,w in enumerate(wrongs(name,v)):
    failed=[j for j in jobs if not oracle(name,w,j)];assert failed
    variants +=[(f'wrong{k}',w,jobs,0),(f'bad-duty{k}',w,[failed[0]],0)]
   for key,w,js,expect in variants:
    assert int(all(oracle(name,w,j)for j in js))==expect
    r=model(document(name,w,js,key));r.update(name=name,key=key,expected=expect,jobs=len(js),matching=r.get('result')==expect and r['status']=='RETURN')
    f.write(enc(r).decode())
    if key=='full':print(name,r,flush=True)
elif mode=='native':
 prior={(r['name'],r['key']):r for r in map(json.loads,(ROOT/'MODEL.jsonl').open())}
 out=ROOT/'NATIVE.jsonl'
 with out.open('x',buffering=1)as f:
  for name,v in objects.items():
   jobs=duties(name)
   variants=[('full',v,jobs)]+[(f'prefix{n}',v,jobs[:n])for n in (1,2,4,8,16,32,64)if n<len(jobs)]
   variants += [('pair01',v,[(1,0,1)])]
   if name=='square':variants += [('area',v,[(2,0,0)])]
   for k,w in enumerate(wrongs(name,v)):
    failed=[j for j in jobs if not oracle(name,w,j)];assert failed
    variants +=[(f'bad-duty{k}',w,[failed[0]])]
   for key,w,js in variants:
    m=prior[(name,key)]
    if m['status']!='RETURN':continue
    doc=document(name,w,js,key,grant={'W':m['W'],'C':m['C']})
    r=native(doc);r.update(name=name,key=key,jobs=len(js),matching=r['status']=='RETURN'and all(r.get(k)==m[k]for k in ('W','C','E','result')))
    f.write(enc(r).decode());print(name,key,r['status'],r['time_s'],r.get('matching'),flush=True)
elif mode=='supplement':
 def panels(name):
  j=duties(name);p={'square':[96,128,192],'sylvester':[33,40],'hoffman':[20,24]}[name];a=[(f'prefix{n}',j[:n])for n in p]
  if name=='square':a += [(f'partition-{lo}-{hi}',j[lo:hi])for lo,hi in [(0,116),(116,231),(231,232)]]
  else:
   n=N[name];a += [(f'pair-rich-{k}',j[n:n+k])for k in [16,24]]
  return a
 with (ROOT/'SUPPLEMENT.jsonl').open('x',buffering=1)as f:
  for name in ('square','sylvester','hoffman'):
   v=objects[name]
   for key,j in panels(name):
    m=model(document(name,v,j,key));assert m['result']==1 and m['status']=='RETURN'
    r=native(document(name,v,j,key,grant={'W':m['W'],'C':m['C']}));r.update(name=name,key=key,jobs=len(j),object_sha256=sha(enc(v)),model=m,matching=r['status']=='RETURN'and all(r.get(k)==m[k]for k in ('W','C','E','result')));f.write(enc(r).decode());print(name,key,r['status'],r['time_s'],r['matching'],flush=True)
elif mode=='twoswitch':
 with (ROOT/'TWO-SWITCH.jsonl').open('x',buffering=1)as f:
  for name,old,new in [('petersen',[(0,7),(1,5)],[(0,1),(7,5)]),('hoffman',[(0,1),(5,6)],[(0,5),(1,6)])]:
   v=[list(row)for row in objects[name]]
   for i,j in old:
    assert v[i][j]==v[j][i]==1;v[i][j]=v[j][i]=0
   for i,j in new:
    assert v[i][j]==v[j][i]==0;v[i][j]=v[j][i]=1
   v=tuple(map(tuple,v));jobs=duties(name)
   assert all(oracle(name,v,j)for j in jobs if j[0]==0)
   bad=[j for j in jobs if not oracle(name,v,j)];assert bad and all(j[0]==1 for j in bad)
   m=model(document(name,v,jobs,'switch-full'));p=model(document(name,v,[bad[0]],'switch-pair'))
   r=native(document(name,v,[bad[0]],'switch-pair',grant={'W':p['W'],'C':p['C']}))
   assert m['result']==p['result']==0
   f.write(enc(dict(name=name,old=old,new=new,failing_pair=bad[0],failure_count=len(bad),model=m,pair_model=p,native=r,matching=r['status']=='RETURN'and all(r.get(k)==p[k]for k in ('W','C','E','result')))).decode())
else:raise ValueError(mode)
