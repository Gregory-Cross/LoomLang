import pathlib,sys,json,hashlib,resource,subprocess,tempfile,signal,time,fcntl,os,zlib
from codec import Codec,splice,unsplice
Q=pathlib.Path(__file__).resolve().parent.parent;D=Q/'delivery'
sys.path.insert(0,str(Q/'work'))
from cases import template,make,original,encode,sizes
IMG=Q.parent/'q0426/build/evaluator'
assert hashlib.sha256(IMG.read_bytes()).hexdigest()=='d5311621ce357ab00906952e09e0c74a45af2f622b37c701302774ba687881f9'
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
class End(Exception):pass
def timer(*a):raise End()
class Meter:
 def __init__(self):self.n=0;self.z=0;self.h=hashlib.sha256();self.c=zlib.compressobj(6,zlib.DEFLATED,31)
 def add(self,b):self.n+=len(b);self.h.update(b);self.z+=len(self.c.compress(b))
 def finish(self):self.z+=len(self.c.flush());return dict(bytes=self.n,gzip=self.z,sha256=self.h.hexdigest())
def run(i,n,x,seconds):
 doc,raw,claim=encode(template(i),i,x)
 streams={k:Meter() for k in ['raw','D1','shallow','splice']}
 enc=Codec();dec=Codec();se=Codec(False);sd=Codec(False);a=b'';at=0;peak=0;final=None;err=None;fallback=0;checked=0;samples=[]
 with (Q.parent/'loom-workshop-r5/build.lock').open('ab') as lock,tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as stderr:
  inp.write(raw);inp.seek(0);fcntl.flock(lock,fcntl.LOCK_EX);tick=time.monotonic()
  p=subprocess.Popen([str(IMG),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=stderr)
  signal.signal(signal.SIGALRM,timer);signal.setitimer(signal.ITIMER_REAL,seconds)
  try:
   for b in p.stdout:
    # Each line committed to counters only after every inverse succeeds.
    l=enc.line(b);l2=se.line(b);l3=splice(a,b,at+1)
    if dec.read(l)!=b or sd.read(l2)!=b or unsplice(a,l3,at+1)!=b:raise ValueError('inverse mismatch')
    at+=1;checked+=1;peak=max(peak,len(b));fallback+=int(b'\"raw\",' in l[:40])
    for k,v in zip(streams,[b,l,l2,l3]):streams[k].add(v)
    a=b
    if at<=5:samples.append([b.decode(),l.decode()])
    if b'\"public-projection\"' in b[:200]:final=json.loads(b)
   _,st,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  except (End,Exception) as e:
   err='TIMEOUT' if isinstance(e,End) else f'{type(e).__name__}: {e}'
   p.kill();_,st,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  finally:signal.setitimer(signal.ITIMER_REAL,0);p.stdout.close()
  elapsed=time.monotonic()-tick;stderr.seek(0);eb=stderr.read(500).decode(errors='replace')
 status='COMPLETE' if err is None and p.returncode==0 and final else err or 'NO_TERMINAL'
 row=dict(family=i+8,size=n,status=status,lines=at,inverse_checked=checked,claim=claim,terminal=final,elapsed_s=elapsed,peak_line=peak,child_rss_kib=u.ru_maxrss,consumer_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,stderr=eb,exit=p.returncode,input_sha256=hashlib.sha256(raw).hexdigest(),fallback=fallback,streams={k:v.finish() for k,v in streams.items()})
 if samples:
  (D/f'sample-{i+8}-{n}.json').write_text(json.dumps(samples,ensure_ascii=False)+'\n')
 return row
def main():
 panel=[(i,sizes[i][-1],make(i,sizes[i][-1])) for i in range(6)]
 panel.append((0,1009,make(0,1009)))
 panel.extend((i,n,make(i,n)) for j in range(4) for i in range(6) for n in [sizes[i][j]])
 panel.extend((i,'original-'+str(j),original(i,j)) for j in (1,2) for i in range(6))
 seen=set();out=D/'RUNS.jsonl'
 if out.exists():seen={(r['family']-8,r['size']) for r in map(json.loads,out.open())}
 spent=0
 with out.open('a',buffering=1) as f:
  for i,n,x in panel:
   if (i,n) in seen:continue
   if spent>=360:break
   row=run(i,n,x,90 if n==1009 else 30);spent+=row['elapsed_s'];f.write(json.dumps(row,ensure_ascii=False)+'\n');print(i+8,n,row['status'],row['lines'],row['streams']['raw']['bytes'],flush=True)
if __name__=='__main__':main()
