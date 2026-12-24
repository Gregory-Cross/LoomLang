"""Run paired benign document bytes independently. Incremental stream digest/terminal summary."""
import argparse,hashlib,json,os,resource,selectors,signal,subprocess,tempfile,time,fcntl,re
from pathlib import Path
a=argparse.ArgumentParser();a.add_argument('work',type=Path);a.add_argument('lock',type=Path);a.add_argument('plan',type=Path);a.add_argument('out',type=Path);a.add_argument('--cap',type=int,default=8*1024**2);a.add_argument('--seconds',type=int,default=15);a.add_argument('--starts',type=Path);args=a.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=lambda v:json.dumps(v,ensure_ascii=False,separators=(',',':')).encode()
ref=args.work/'ref-build/evaluator';startroot=args.starts or args.work/'starts'
def lim():resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def waitlock(*_):raise TimeoutError('slot wait180')
signal.signal(signal.SIGALRM,waitlock)
def capture(data,o):
 d=json.loads(data);key=d['batch']+'/'+d['start'];h=hashlib.sha256();err=bytearray();buf=bytearray();total=0;lines=0;last=None;paid=None;why=''
 with tempfile.TemporaryFile() as inp:
  inp.write(data);inp.seek(0);p=subprocess.Popen([str(ref),key,o,'program-stdin',str(len(data))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=lim,start_new_session=True)
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,0);sel.register(p.stderr,selectors.EVENT_READ,1);deadline=time.monotonic()+args.seconds
  while sel.get_map():
   t=deadline-time.monotonic()
   if t<=0:why='timeout';break
   for k,_ in sel.select(t):
    v=k.data;rem=(args.cap+1-total) if v==0 else (1024**2+1-len(err));b=os.read(k.fileobj.fileno(),min(65536,rem))
    if not b:sel.unregister(k.fileobj);continue
    if v==1:
     err.extend(b)
     if len(err)>1024**2:why='stderr cap';break
    else:
     h.update(b);total+=len(b);buf.extend(b)
     while (i:=buf.find(b'\n'))>=0:
      line=bytes(buf[:i]);del buf[:i+1];lines+=1
      try:last=json.loads(line)
      except (ValueError,UnicodeError):why='invalid record line';break
      if 'committed_pair' in last:paid=last['committed_pair']
     if why:break
     if total>args.cap:why='stdout cap';break
     if len(buf)>8*1024**2:why='line cap';break
   if why:break
  if not why:
   try:p.wait(timeout=max(.001,deadline-time.monotonic()))
   except subprocess.TimeoutExpired:why='timeout'
  if why:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   p.wait()
  sel.close();p.stdout.close();p.stderr.close()
  code=p.returncode
 cls='incomplete';end=None;pub=None
 pref=bool(re.search(rb'(?m)^(refused:|program:|document:|reader:)',err))
 if not why and code==2 and total==0 and pref:cls='refusal'
 if not why and code==0 and not buf and last:
  if last.get('kind')=='pre-entry':cls='report';end=last.get('report')
  elif last.get('kind')=='public-projection':
   pub=last['projection'];end={k:v for k,v in pub.items() if k in ['result','stop','failure']};cls=next(iter(end),'incomplete')
 return {'exit':code,'class':cls,'reason':why,'bytes':total,'lines':lines,'sha256':h.hexdigest(),'paid':paid,'ending_sha':sha(raw(end)) if end is not None else None,'public_sha':sha(raw(pub)) if pub is not None else None,'recognized_refusal':pref}
with args.out.open('w') as g:
 for row in json.loads(args.plan.read_text()):
  old=(startroot/row['old']).read_bytes();new=(startroot/row['short']).read_bytes()
  assert sha(old)==row['start_sha']==sha(new)
  with args.lock.open('rb') as lock:
   try:signal.alarm(180);fcntl.flock(lock,fcntl.LOCK_EX)
   except TimeoutError:
    print('deferred',row['name'],flush=True);continue
   finally:signal.alarm(0)
   try:
    for o in ['ordinary','linked-exact']:
     r,b=capture(old,o),capture(new,o)
     result={'name':row['name'],'observer':o,'start_sha':row['start_sha'],'old':r,'short':b,'whole_match':r['class']!='incomplete' and b['class']!='incomplete' and (r['exit'],r['bytes'],r['sha256'])==(b['exit'],b['bytes'],b['sha256']),'expected_paid':row.get('expected_paid'),'expected_ending_sha':row.get('expected_ending_sha')}
     result['matches_shelf']=all(x['paid']==row.get('expected_paid') and x['ending_sha']==row.get('expected_ending_sha') and x['class']!='incomplete' for x in (r,b)) if 'expected_paid'in row else None
     g.write(json.dumps(result,separators=(',',':'))+'\n');g.flush()
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
  print(row['name'],flush=True)
