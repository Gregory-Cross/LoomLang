import argparse,fcntl,hashlib,json,pathlib,resource,subprocess,sys,tempfile,time,traceback
from checker import check
p=argparse.ArgumentParser();p.add_argument('docs');p.add_argument('image');p.add_argument('writer');p.add_argument('lock');p.add_argument('output');p.add_argument('start',type=int);p.add_argument('stop',type=int);a=p.parse_args()
sys.path.insert(0,str(pathlib.Path(a.writer).resolve()))
import a1_emit,calls
def pin(profile=None):return hashlib.sha256(("TEST ONLY "+a1_emit.edition_name(profile)).encode()).hexdigest()
a1_emit.edition=pin;calls.edition=pin
def writer(f):
 try:x=f();return dict(status='OK',sha256=[hashlib.sha256(z).hexdigest() for z in x[:-1]])
 except Exception as e:
  frame=traceback.extract_tb(e.__traceback__)[-1]
  return dict(status=type(e).__name__,reason=str(e),place=pathlib.Path(frame.filename).name+':'+str(frame.lineno))
def caps():
 resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(2**21,2**21));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def native(raw,key,obs,length):
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:r=subprocess.run([a.image,key,obs,'program-stdin',str(len(raw) if length is None else length)],input=raw,stdout=o,stderr=e,preexec_fn=caps,timeout=5);rc=r.returncode
  except (subprocess.TimeoutExpired,ValueError) as ex:return dict(status='LIMIT' if isinstance(ex,subprocess.TimeoutExpired) else 'TOOL-HARNESS',reason=type(ex).__name__)
  o.seek(0);b=o.read();e.seek(0);z=e.read()
 rows=[]
 try:rows=[json.loads(x) for x in b.splitlines()]
 except ValueError:pass
 diag=z.decode('utf8','replace');report=rows[0].get('report') if rows and rows[0].get('kind')=='pre-entry' else None
 if rc==2 and not b and z:status='TOOL'
 elif rc==0 and report is not None and len(rows)==1:status='PRE'
 elif rc==0 and rows and b.endswith(b'\n') and rows[-1].get('kind') in ('public-projection','check-reader','unpriced-boundary'):status='RUN'
 else:status='INCOMPLETE'
 return dict(status=status,rc=rc,reason=diag,report=report,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
with open(a.lock,'a') as lock,open(a.output,'w') as out:
 fcntl.flock(lock,fcntl.LOCK_EX)
 for i,line in enumerate(open(a.docs)):
  if i<a.start:continue
  if i>=a.stop:break
  x=json.loads(line);raw=bytes.fromhex(x.pop('raw_hex'));assert hashlib.sha256(raw).hexdigest()==x['sha256']
  x['emit']=writer(lambda:a1_emit.emit(raw,'production'))
  for obs in ('ordinary','linked-exact'):
   y=dict(x,observer=obs,table=check(raw,obs),prepare=writer(lambda:a1_emit.prepare(raw,obs)),evaluator=native(raw,x['key'],obs,x['length']))
   print(json.dumps(y,ensure_ascii=False,separators=(',',':')),file=out)
  out.flush()
