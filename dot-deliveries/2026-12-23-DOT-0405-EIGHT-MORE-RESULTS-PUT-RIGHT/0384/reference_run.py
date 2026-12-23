"""Historical exact reference check; fail closed on abnormal/incomplete; never infer admission of other starts."""
import pathlib,resource,hashlib,json,tempfile,subprocess,fcntl,time
EV_SHA='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def sha(b):return hashlib.sha256(b).hexdigest()
def wire(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def load(b):
 def unique(ps):
  d={}
  for k,v in ps:
   if k in d:raise ValueError('duplicate member '+k)
   d[k]=v
  return d
 return json.loads(b,object_pairs_hook=unique,parse_constant=lambda s:(_ for _ in ()).throw(ValueError('nonfinite '+s)))
def run(d,evaluator,lock,observer='ordinary',raw=None,cap=8000001,seconds=5):
 exe=pathlib.Path(evaluator).resolve();assert sha(exe.read_bytes())==EV_SHA
 b=wire(d)if raw is None else raw
 assert load(b)==d
 def lim():
  resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(cap,cap));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 with open(lock,'a')as lk,tempfile.TemporaryFile()as f,tempfile.TemporaryFile()as e:
  fcntl.flock(lk,fcntl.LOCK_EX)
  try:
   try:p=subprocess.run([str(exe),d['batch']+'/'+d['start'],observer,'program-stdin',str(len(b))],input=b,stdout=f,stderr=e,timeout=seconds,preexec_fn=lim);rc=p.returncode;err=None
   except subprocess.TimeoutExpired:rc=None;err='timeout'
  finally:fcntl.flock(lk,fcntl.LOCK_UN)
  f.seek(0);e.seek(0);a=f.read(cap);ee=e.read(cap)
 if len(a)>=cap or len(ee)>=cap:err='stream-cap'
 row={'exit':rc,'cap':err,'stdout_sha256':sha(a),'stderr_sha256':sha(ee),'stdout_bytes':len(a),'stderr_bytes':len(ee),'input_sha256':sha(b),'stderr_head':ee.decode(errors='replace')[:500],'observer':observer}
 if err:row['status']='CAP';return row
 if rc==2 and not a:row['status']='DIAGNOSTIC';return row
 if rc!=0 or ee or not a.endswith(b'\n'):row['status']='INCOMPLETE';return row
 try:
  rs=[load(l)for l in a.splitlines()]
  if len(rs)==1 and rs[0]['kind']=='pre-entry':row.update(status='GROUND',report=rs[0]['report']);return row
  if rs[-1]['kind']!='public-projection':raise ValueError('missing projection')
  p=rs[-1]['projection'];ev=[x for x in rs if x['kind']=='private-event'];paid=[x for x in ev if 'commit'in x['terminal']]
  row.update(status='RETURN'if 'result'in p else 'STOP'if'stop'in p else'FAILURE',terminal={k:p[k]for k in ('result','stop','failure')if k in p},paid=[sum(x['event_debit'][i]for x in paid)for i in (0,1)],events=len(paid),calls=[(x['definition'],x['occurrence'])for x in paid if x['event']=='call'],lets=[(x['definition'],x['occurrence'])for x in rs if x.get('transition')=='let-extension'])
 except Exception as ex:row.update(status='INCOMPLETE',parse_error=str(ex))
 return row
