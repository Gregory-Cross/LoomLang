"""Recheck exact archived frame bytes and old normalized model on all original purchases."""
import base64,hashlib,json,io,lzma,resource,subprocess,sys,time,fcntl,tempfile,collections
from pathlib import Path
from compare import readplan,norm,capture,enc
from model import model
P=Path(__file__).resolve().parent;E=Path(sys.argv[1]);LOCK=Path(sys.argv[2])
assert hashlib.sha256(E.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
sha=lambda b:hashlib.sha256(b).hexdigest()
m={a['kind']:a for a in json.load(open(P/'ARCHIVES.json'))}
def stream(kind):
 a=m[kind];b=base64.b64decode(''.join((P/q).read_text()for q in a['parts']));assert sha(b)==a['compressed_sha256']and len(b)==a['compressed_bytes']
 f=lzma.LZMAFile(io.BytesIO(b),'rb');h=hashlib.sha256();n=0
 for line in f:h.update(line);n+=len(line);yield json.loads(line)
 assert h.hexdigest()==a['sha256']and n==a['bytes'];f.close()
plan=readplan();assert len(plan)==17988
resource.setrlimit(resource.RLIMIT_AS,(1073741824,)*2);resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,)*2);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
counts=collections.Counter();start=time.monotonic();batch=None;lk=open(LOCK,'a')
with (P/'R1-REPLAY-RESUME.jsonl').open('w')as out:
 try:
  for j,(p,c,r)in enumerate(zip(stream('plan'),stream('counts'),stream('raw'),strict=True)):
   n,k,ast,d,obs=plan[j];assert p==json.loads(enc(plan[j])),j
   ix,a,b,rc,error=r;a=base64.b64decode(a);b=base64.b64decode(b);assert ix==j==c['i']and sha(a)==c['sha256']
   expect=model(d,obs);assert norm(a,b,rc)==expect and c['match'] and error is None,(j,c)
   if j<14829:continue
   if batch is None:
    fcntl.flock(lk,fcntl.LOCK_EX);batch=time.monotonic()
   aa,bb,rr,ee=capture(E,d,obs);same=(aa,bb,rr,ee)==(a,b,rc,error)
   row={'i':j,'key':k,'observer':obs,'plan_match':True,'old_model_match':True,'native_match':same,'rc':rr,'error':ee,'stdout_sha256':sha(aa),'stderr_sha256':sha(bb),'stdout_bytes':len(aa),'stderr_bytes':len(bb),'expected_stdout_sha256':sha(a),'expected_stderr_sha256':sha(b),'expected_rc':rc}
   if not same:row['diagnostic']=bb.decode(errors='replace')[:400]
   out.write(json.dumps(row,separators=(',',':'))+'\n');counts[(same,ee)]+=1
   if (j+1)%80==0 or time.monotonic()-batch>=4.6 or ee:
    fcntl.flock(lk,fcntl.LOCK_UN);batch=None;out.flush();time.sleep(.025)
   if (j+1)%1000==0:print(j+1,counts,flush=True)
 finally:
  if batch is not None:fcntl.flock(lk,fcntl.LOCK_UN)
  lk.close()
print('complete',sum(counts.values()),counts,'elapsed',time.monotonic()-start,flush=True)
assert sum(counts.values())==17988-14829
