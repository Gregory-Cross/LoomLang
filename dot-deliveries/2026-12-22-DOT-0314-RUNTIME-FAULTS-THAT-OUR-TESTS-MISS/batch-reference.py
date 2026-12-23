import argparse,contextlib,json,resource,time
from pathlib import Path
import run as r
p=argparse.ArgumentParser()
for name in ('public','work','delivery','prior','standins','lock','evaluator'):p.add_argument('--'+name,type=Path,required=True)
a=p.parse_args()
for k in vars(a):setattr(a,k,getattr(a,k).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1));assert r.sha(a.evaluator.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
original=r.locked;held=None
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
exe_sha=r.sha(a.evaluator.read_bytes());dst=a.work/'reference.jsonl';before=r.rows(dst);done={(x['id'],x['observer']) for x in before};assert len(done)==len(before)
P=r.load(a.work/'panel.json');base={(x['id'],x['observer']):x for x in r.rows(a.work/'baseline.jsonl')};todo=[(p,o) for p in P for o in r.OBS if (p['id'],o) not in done];i=0
with dst.open('a') as out:
 while i<len(todo):
  with same_lock(a.lock):
   start=time.monotonic();n=0
   while i<len(todo) and n<200 and time.monotonic()-start<5:
    p,ob=todo[i];raw=(a.work/'docs'/(p['id']+'.json')).read_bytes();assert r.sha(raw)==p['sha256'];d=json.loads(raw);meta,b,e=r.ref(a,raw,d,ob);r.capture_file(a,'reference-raw',p['id'],ob,b,e);oldrow=base.get((p['id'],ob));agree=False;first=None
    if oldrow and oldrow['complete'] and r.complete(meta,b):
     old=(a.work/'baseline-raw'/(p['id']+'-'+ob+'.jsonl')).read_bytes();err=(a.work/'baseline-raw'/(p['id']+'-'+ob+'.err')).read_bytes();agree=(old==b and err==e and oldrow['run']['exit']==meta['exit']);first=r.first_diff(old,b)
    out.write(r.jline(dict(id=p['id'],observer=ob,evaluator_sha256=exe_sha,run=meta,complete=r.complete(meta,b),exact_agreement=agree,first_difference_line=first)));out.flush();n+=1;i+=1
    if meta['seconds']>1 or meta['error'] is not None:break
   print('batch',n,'active',round(time.monotonic()-start,4),'remaining',len(todo)-i,flush=True)
print('reference total',len(r.rows(dst)),flush=True)
