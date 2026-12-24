"""Real evaluator runs, full stream digests, no raw records retained."""
import argparse,hashlib,json,os,sys,resource,subprocess,threading,time,fcntl,select
from pathlib import Path
base=Path(__file__).resolve().parent;root=base.parents[1]; sys.path.insert(0,str(base/'examples/11-prime-certificate'))
from produce import raw,make_start,input_of
from panel import mutants
from make_program import build
ap=argparse.ArgumentParser()
ap.add_argument('--skip',type=int,default=0);ap.add_argument('--limit',type=int,default=100000)
ap.add_argument('--time',type=int,default=30);ap.add_argument('--large-time',type=int,default=180);ap.add_argument('--lock-time',type=int,default=90);ap.add_argument('--order',default='ORDER.txt');ap.add_argument('--groups',default='wrong,mutant,edge,large,carmichael,prime,composite')
ap.add_argument('--model',required=True);ap.add_argument('--reference',required=True)
ap.add_argument('--out',default='RUNS.jsonl');a=ap.parse_args()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ref(b,start,limit):
 h=hashlib.sha256();lines=size=ndiv=0;paid=None;div=[0,0];last=None;expired=False;err=[];last_event=None
 p=subprocess.Popen([a.reference,'prime0529/'+start,'ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap)
 def kill():
  nonlocal expired
  expired=True;p.kill()
 timer=threading.Timer(limit,kill);timer.start()
 th=threading.Thread(target=lambda:err.append(p.stderr.read(100000)));th.start()
 try:
  p.stdin.write(b);p.stdin.close()
  for l in p.stdout:
   h.update(l);size+=len(l);lines+=1
   last=l
   # Canonical top-level event field and adjacent event_debit distinguish
   # reached division events from pending-primitives mentioning divmod.
   if b'"kind":"private-event"' in l:
    last_event=l
    if b'"event":"divmod","event_debit":' in l:
     x=json.loads(l)
     if x.get('kind')=='private-event' and x.get('event')=='divmod' and x.get('debit_attempted'):
      ndiv+=1;dd=x['event_debit'];div=[div[i]+dd[i] for i in range(2)]
 except (BrokenPipeError,ValueError) as e:err.append(str(e).encode())
 finally:
  code=p.wait();timer.cancel();th.join()
  for f in (p.stdin,p.stdout,p.stderr):
   if f and not f.closed:f.close()
 try:last=json.loads(last) if last else None
 except ValueError:last=None;err.append(b'truncated final line')
 try:paid=json.loads(last_event).get('committed_pair') if last_event else None
 except ValueError:paid=None;err.append(b'truncated final event')
 return dict(exit='timeout' if expired else code,size=size,lines=lines,sha256=h.hexdigest(),last=last.get('kind') if last else None,result=(last or {}).get('projection',{}).get('result'),stop=(last or {}).get('projection',{}).get('stop'),paid=paid,ndiv=ndiv,div=div,error=b' '.join(err).decode(errors='replace')[:150])
def modelstart():
 return subprocess.Popen(['node','--max-old-space-size=2048',str(base/'model-stream.mjs'),a.model],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,preexec_fn=cap)
def modelstop(m):
 if m and m.poll() is None:m.terminate();m.wait(timeout=10)
def model(m,b,limit):
 try:
  m.stdin.write(raw({'start':b.decode(),'observer':'ordinary'}));m.stdin.flush()
  if not select.select([m.stdout],[],[],limit)[0]:raise TimeoutError()
  l=m.stdout.readline()
  if not l:raise RuntimeError('model ended')
  return m,json.loads(l)
 except (TimeoutError,RuntimeError,BrokenPipeError,ValueError) as e:
  modelstop(m);return modelstart(),{'exit':'timeout-or-error','error':type(e).__name__}
def status(r):
 if r.get('exit')!=0:return 'incomplete'
 if r.get('last')=='pre-entry':return 'pre-entry'
 if r.get('last')!='public-projection':return 'incomplete'
 if r.get('stop'):return 'refusal'
 return {'prime.0(⟨⟩)':'prime','not-shown.0(⟨⟩)':'not-shown'}.get(r.get('result'),'other')
out=base/a.out
prior={json.loads(l)['key'] for l in out.open()} if out.exists() else set()
corpus=[json.loads(l) for l in (base/'CORPUS.jsonl').open()]
mu={key:p for key,_,_,_,p in mutants()}
program=build();m=modelstart();lockpath=root/'loom-workshop-r5/build.lock'
try:
 with out.open('a') as f,lockpath.open('r') as lock:
  done=0;starttime=time.monotonic()
  wanted=set(a.groups.split(','))
  bykey={r['key']:r for r in corpus}
  order=(base/a.order).read_text().splitlines()
  assert len(order)==len(set(order))==len(corpus)
  for key in order:
    row=bykey[key];kind=row['kind']
    if kind not in wanted or key in prior:continue
    if done>=a.limit:break
    if row['data'] is None:continue
    prog=mu.get(key,program)
    assert hashlib.sha256(raw(prog)).hexdigest()==row['program_sha256']
    d=make_start(input_of(row['data']),prog);b=raw(d)
    t0=time.monotonic()
    while True:
     try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
     except BlockingIOError:
      if time.monotonic()-t0>=a.lock_time:
       print('LOCK DEFERRED',key,a.lock_time,flush=True)
       raise SystemExit(75)
      time.sleep(.2)
    lockwait=time.monotonic()-t0;limit=a.large_time if kind=='large' else a.time
    try:
     rt0=time.monotonic();r=ref(b,d['start'],limit);reftime=time.monotonic()-rt0
     mt0=time.monotonic();m,s=model(m,b,limit);modeltime=time.monotonic()-mt0
    finally:fcntl.flock(lock,fcntl.LOCK_UN)
    rs,ss=status(r),status(s)
    comp='match' if r.get('exit')==s.get('exit')==0 and r['sha256']==s['sha256'] and r['size']==s['size'] else 'different' if r.get('exit')==s.get('exit')==0 else 'incomplete'
    obj=dict(key=key,kind=kind,expected=row['expected'],start_sha256=hashlib.sha256(b).hexdigest(),reference=r,model=s,reference_status=rs,model_status=ss,comparison=comp,width=(row['data'][0].bit_length() if isinstance(row['data'][0],int) else None),lock_wait_s=round(lockwait,3),reference_s=round(reftime,3),model_s=round(modeltime,3),timeout_s=limit)
    f.write(json.dumps(obj,separators=(',',':'))+'\n');f.flush();done+=1
    if done<=5 or done%10==0:print(done,key,rs,ss,comp,round(time.monotonic()-starttime,1),flush=True)
finally:modelstop(m)
