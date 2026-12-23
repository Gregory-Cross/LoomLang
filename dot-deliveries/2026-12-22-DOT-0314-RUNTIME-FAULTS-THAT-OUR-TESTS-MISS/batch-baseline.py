import argparse,contextlib,json,resource,time
from pathlib import Path
import run as r
p=argparse.ArgumentParser()
for k in ('public','work','delivery','prior','standins','lock'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
for k in vars(a):setattr(a,k,getattr(a,k).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1));original=r.locked;held=None
@contextlib.contextmanager
def same_lock(path):
 global held
 if held is not None:
  assert path.resolve()==held;yield
 else:
  with original(path):
   held=path.resolve()
   try:yield
   finally:held=None
r.locked=same_lock
prep=r.load(a.work/'prepared.json');builder=r.Builder(a);dst=a.work/'baseline.jsonl';previous=r.rows(dst);done={(x['id'],x['observer']) for x in previous};assert len(previous)==len(done);todo=[x for x in prep if not all((x['id'],ob) in done for ob in r.OBS)];i=0
with dst.open('a') as out:
 while i<len(todo):
  with same_lock(a.lock):
   start=time.monotonic();n=0
   while i<len(todo) and n<20 and time.monotonic()-start<5:
    item_start=time.monotonic();x=todo[i];image=None;build={'status':'emitter-refused','detail':x['problem']}
    if x['bundle']:image,build=builder.build(x['bundle'],'base')
    for ob in r.OBS:
     if (x['id'],ob) in done:continue
     if image is None:meta=None;ok=False
     else:
      offer=(a.work/'offers'/(x['id']+'-'+ob+'.json')).read_bytes();assert r.sha(offer)==x['offer_sha'][ob];meta,b,e=r.child(a,image,offer);r.capture_file(a,'baseline-raw',x['id'],ob,b,e);ok=r.complete(meta,b)
     out.write(r.jline(dict(id=x['id'],observer=ob,bundle=x['bundle'],build=build,run=meta,complete=ok)));out.flush()
    n+=1;i+=1
    if time.monotonic()-item_start>=2:break
   print('baseline batch',n,'active',round(time.monotonic()-start,4),'remaining',len(todo)-i,flush=True)
print('baseline total',len(r.rows(dst)),flush=True)
