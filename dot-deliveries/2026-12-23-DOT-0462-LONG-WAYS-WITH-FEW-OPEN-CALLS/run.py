"""Linux by Dot, staged bound peer compiler/evaluator. Limited runs serialized per case arm.
Digest while writing, retain only last 128 KiB (truncation recorded) and limited stderr.
"""
import os,sys,resource,subprocess,hashlib,json,pathlib,tempfile,threading,time,fcntl,argparse,collections,signal
Q=pathlib.Path(__file__).resolve().parent.parent
D=Q/'delivery'; PEER=Q/'tools'; source=Q/'source';ev=Q/'native-build/evaluator'; work=Q/'native-objects'
os.environ.update(LOOM_TREE=str(source),LOOM_WORK=str(work),LOOM_EVALUATOR=str(ev))
sys.path.insert(0,str(PEER))
import both
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));sys.dont_write_bytecode=True;work.mkdir(exist_ok=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def run(args,raw,cap,env=None,fds=()):
 t=time.monotonic();expired=False;count=lines=0;tail=collections.deque();size=0;h=hashlib.sha256()
 with tempfile.TemporaryFile() as err,tempfile.TemporaryFile() as inp:
  inp.write(raw);inp.seek(0)
  child=subprocess.Popen(args,stdin=inp,stdout=subprocess.PIPE,stderr=err,env=env,pass_fds=fds)
  def kill():
   nonlocal expired
   expired=True
   try:child.kill()
   except ProcessLookupError:pass
  timer=threading.Timer(cap,kill);timer.start()
  while True:
   data=child.stdout.read(65536)
   if not data:break
   count+=len(data);h.update(data);lines+=data.count(b'\n');tail.append(data);size+=len(data)
   while size-len(tail[0])>=131072:size-=len(tail.popleft())
  _,status,usage=os.wait4(child.pid,0);child.returncode=os.waitstatus_to_exitcode(status);timer.cancel()
  err.seek(0);er=err.read(4096)
 last=[];prices=[]
 for rawline in b''.join(tail).splitlines()[-12:]:
  try:r=json.loads(rawline)
  except ValueError:continue
  if isinstance(r,dict):
   if r.get('kind')=='public-projection':last.append(r)
   if all(x in r for x in ('committed','settled','event_debit')):prices.append({k:r[k]for k in ('committed','settled','event_debit')})
   # Bound output for public log; only retain metadata and known totals if defined.
   for k in ('committed','settled','total_committed','balance','remaining','event_debit'):
    if k in r and isinstance(r[k],(list,dict,int)):prices.append({k:r[k]})
 return dict(exit=child.returncode,sha256=h.hexdigest(),bytes=count,lines=lines,projection=last[-1] if last else None,
             elapsed=time.monotonic()-t,rss_kib=usage.ru_maxrss,cpu_user=usage.ru_utime,cpu_sys=usage.ru_stime,
             timed_out=expired,stderr=er.decode(errors='replace')[:500],trailing_price_fields=prices[-8:])
def compiled(image,doc,cap,observer):
 offer=both.a1_emit.prepare(both.a1_emit.written(doc),observer)[1]
 rr,rw=os.pipe();lr,lw=os.pipe()
 env={'PATH':'/usr/bin','LOOM_M1_READY':str(rw),'LOOM_M2_LIVE':str(lw),'LOOM_M2_CHALLENGE':'0'*32}
 try:
  res=run([str(image)],offer,cap,env,(rw,lw));os.close(rw);rw=None;os.close(lw);lw=None
  live=os.read(lr,8192)
  try:ld=json.loads(live)
  except ValueError:ld=None
  res['live']=ld
  res['live_closed']=bool(ld and ld.get('evidence')=='ok' and ld.get('blocks_allocated')==ld.get('blocks_freed') and ld.get('final_acquired')==ld.get('final_released'))
  return res
 finally:
  for f in rr,rw,lr,lw:
   if f is not None:os.close(f)
class Cap(Exception):pass
def build_timeout(*x):raise Cap('image build 90-second cap')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('names',nargs='+');p.add_argument('--arm',choices=['compiled','ref','both'],default='both');p.add_argument('--cap',type=int,default=600);p.add_argument('--observer',default='ordinary');args=p.parse_args()
 manifest={z['name']:z for z in json.loads((D/'GENERATED-BINDINGS.json').read_text())}
 for name in args.names:
  path=D/'generated'/f'{name}.json';raw=path.read_bytes();m=manifest[name];assert sha(raw)==m['sha256'];doc=json.loads(raw)
  for arm in ('compiled','ref')if args.arm=='both' else (args.arm,):
   entry=dict(name=name,observer=args.observer,arm=arm,input_sha256=sha(raw),expected=m['expected'],cap=args.cap)
   with open(Q.parent/'loom-workshop-r5/build.lock','a')as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    if arm=='compiled':
     t=time.monotonic();signal.signal(signal.SIGALRM,build_timeout);signal.alarm(90)
     try:image=both.image(doc,'production')
     except Exception as exc:entry['build_error']=str(exc)[:1000].replace(str(Q),'.')
     else:
      signal.alarm(0);entry.update(build_seconds=time.monotonic()-t,image_sha256=sha(image.read_bytes()))
      entry['result']=compiled(image,doc,args.cap,args.observer)
     finally:signal.alarm(0)
    else:
     entry['result']=run([str(ev),doc['batch']+'/'+doc['start'],args.observer,'program-stdin',str(len(raw))],raw,args.cap)
    fcntl.flock(lock,fcntl.LOCK_UN)
   print(json.dumps(entry,ensure_ascii=False).replace(str(Q),'.'),flush=True)
