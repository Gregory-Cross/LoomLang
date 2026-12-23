"""0450 streaming actual equivalence harness. Only execute after authorization and sealed source stage."""
import os, sys, resource, subprocess, hashlib, json, pathlib, tempfile, threading, time
Q=pathlib.Path(__file__).resolve().parent.parent
D=Q/'inputs/dot-deliveries'
a=next(D.glob('*0435*'))
b=next(D.glob('*0444*'))
PEER=Q/'tools'
source=Q/'source'
ev=Q/'native-build/evaluator'
work=Q/'native-objects'
os.environ.update(LOOM_TREE=str(source),LOOM_WORK=str(work),LOOM_EVALUATOR=str(ev))
sys.path.insert(0,str(PEER))
import both
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
sys.dont_write_bytecode=True
work.mkdir(exist_ok=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def run(args,raw,cap,env=None,fds=()):
    t=time.monotonic(); expired=False; count=lines=0; last=b''; tail=b''; h=hashlib.sha256()
    with tempfile.TemporaryFile() as err, tempfile.TemporaryFile() as inp:
        inp.write(raw);inp.seek(0)
        discard = os.getenv('DOT0458_DISCARD')=='yes'
        child=subprocess.Popen(args,stdin=inp,stdout=subprocess.DEVNULL if discard else subprocess.PIPE,stderr=err,env=env,pass_fds=fds,cwd=Q if os.getenv('DOT0458_PROFILE') else None)
        def kill():
            nonlocal expired
            expired=True
            try:child.kill()
            except ProcessLookupError:pass
        timer=threading.Timer(cap,kill);timer.start()
        while not discard:
            data=child.stdout.read(65536)
            if not data:break
            count+=len(data);h.update(data);lines+=data.count(b'\n')
            # Capture last complete record up to cap, stream whole answer regardless.
            tail+=data
            if len(tail)>2_000_000:
                tail=tail[-2_000_000:]
        _,status,usage=os.wait4(child.pid,0)
        child.returncode=os.waitstatus_to_exitcode(status);timer.cancel()
        err.seek(0);er=err.read(8192)
    try:last=json.loads(tail.splitlines()[-1])
    except (IndexError,ValueError):last=None
    terminal=bool(isinstance(last,dict) and last.get('kind')=='public-projection')
    return dict(exit=child.returncode,sha256=h.hexdigest(),bytes=count,lines=lines,terminal=terminal,projection=last,
                elapsed=time.monotonic()-t,rss_kib=usage.ru_maxrss,cpu_user=usage.ru_utime,cpu_sys=usage.ru_stime,
                timed_out=expired,stderr=er.decode(errors='replace')[:500])
def compiled(image,doc,cap,observer):
    offer=both.a1_emit.prepare(both.a1_emit.written(doc),observer)[1]
    rr,rw=os.pipe();lr,lw=os.pipe()
    env={'PATH':'/usr/bin','LOOM_M1_READY':str(rw),'LOOM_M2_LIVE':str(lw),'LOOM_M2_CHALLENGE':'0'*32}
    try:
        res=run([str(image)],offer,cap,env,(rw,lw))
        os.close(rw);rw=None;os.close(lw);lw=None
        live=os.read(lr,8192)
        try: ld=json.loads(live)
        except ValueError:ld=None
        res['live']=ld
        res['live_closed']=bool(ld and ld.get('evidence')=='ok' and ld.get('blocks_allocated')==ld.get('blocks_freed') and ld.get('final_acquired')==ld.get('final_released'))
        return res
    finally:
        for f in (rr,rw,lr,lw):
            if f is not None:os.close(f)
def model_rows(directory,names):
    rows=[]
    for n in names:rows.extend(json.loads(l) for l in (directory/n).read_text().splitlines())
    return rows
import argparse, fcntl
p=argparse.ArgumentParser()
p.add_argument('names',nargs='+');p.add_argument('--arm',choices=['compiled','ref','both','discard'],default='both');p.add_argument('--observer',default='ordinary');p.add_argument('--refcap',type=int,default=25);p.add_argument('--cap',type=int,default=600)
p.add_argument('--profile',action='store_true')
args=p.parse_args()
if args.profile:
 both.FLAGS.append('-pg');both.WORK=Q/'profile-objects';both.WORK.mkdir(exist_ok=True)
cases={}
for m in model_rows(a,['RESULTS.jsonl','SUPPLEMENT.jsonl']):
 if m.get('profile')=='a4-pair':cases[m['name']]=(a/'starts'/(m['name']+'-a4-pair.json'),m)
for m in model_rows(b,['RESULTS.jsonl']):
 name=m['kind']+str(m['digits']);cases[name]=(b/'starts'/(name+'.json'),m)
if (Q/'generated'/'MANIFEST.json').exists():
 for m in json.loads((Q/'generated'/'MANIFEST.json').read_text()):
  cases[m['name']]=(Q/'generated'/(m['name']+'.json'),m)
if args.arm=='discard':os.environ['DOT0458_DISCARD']='yes'
for name in args.names:
 path,m=cases[name];raw=path.read_bytes();assert sha(raw)==m['start_sha256'];doc=json.loads(raw)
 entry=dict(name=name,observer=args.observer,arm=args.arm,input_sha256=sha(raw),W=m.get('W'),C=m.get('C'),events=m.get('events'))
 with open(Q.parent/'loom-workshop-r5/build.lock','a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  if args.arm in ('compiled','both','discard'):
   t=time.monotonic()
   try:image=both.image(doc,'production')
   except Exception as exc:entry['build_error']=str(exc)[:800].replace(str(Q),'.')
   else:
    entry.update(build_seconds=time.monotonic()-t,image_sha256=sha(image.read_bytes()))
    if args.profile:os.environ['DOT0458_PROFILE']='yes'
    entry['compiled']=compiled(image,doc,args.cap,args.observer)
    if args.profile and (Q/'gmon.out').exists():
     dest=Q/'delivery'/('PROFILE-'+name+'.txt')
     with dest.open('w') as out:subprocess.run(['gprof','-b',str(image),str(Q/'gmon.out')],stdout=out,stderr=subprocess.STDOUT,timeout=25)
     (Q/'gmon.out').unlink()
  if args.arm in ('ref','both'):
   entry['ref']=run([str(ev),doc['batch']+'/'+doc['start'],args.observer,'program-stdin',str(len(raw))],raw,args.refcap)
  fcntl.flock(lock,fcntl.LOCK_UN)
 print(json.dumps(entry,ensure_ascii=False).replace(str(Q),'.'),flush=True)
