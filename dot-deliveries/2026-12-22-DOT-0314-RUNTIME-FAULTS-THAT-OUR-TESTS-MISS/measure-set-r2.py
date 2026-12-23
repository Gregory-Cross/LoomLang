"""Healthy chosen-bank runtime timing and live-counter control, no mutation."""
import argparse,json,os,resource,secrets,subprocess,tempfile,time,contextlib
from pathlib import Path
import run as r
p=argparse.ArgumentParser()
for k in ('public','work','delivery','prior','standins','lock'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
for k in vars(a):setattr(a,k,getattr(a,k).resolve())
resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1))
real=r.locked;held=None
@contextlib.contextmanager
def same_lock(path):
 global held
 if held is not None:assert path.resolve()==held;yield
 else:
  with real(path):
   held=path.resolve()
   try:yield
   finally:held=None
r.locked=same_lock
b=r.Builder(a);base={(x['id'],x['observer']):x for x in r.rows(a.work/'baseline.jsonl')};selected=r.load(a.delivery/'CHOSEN.json')['selected_documents'];results=[]
todo=[(d,ob) for d in selected for ob in d['observers']];i=0
while i<len(todo):
 with same_lock(a.lock):
  start=time.monotonic();n=0
  while i<len(todo) and n<20 and time.monotonic()-start<4.5:
   d,ob=todo[i];i+=1;n+=1;ref=base[d['id'],ob];exe,meta=b.build(ref['bundle'],'base')
   if exe is None:results.append({'id':d['id'],'observer':ob,'status':'NOT RUN','build':meta['status']});continue
   raw=(a.work/'offers'/(d['id']+'-'+ob+'.json')).read_bytes();actual,data,err=r.child(a,exe,raw)
   results.append({'id':d['id'],'observer':ob,'status':'match' if actual['exit']==ref['run']['exit'] and actual['sha256']==ref['run']['sha256'] and actual['stderr_sha256']==ref['run']['stderr_sha256'] and not actual['error'] else 'mismatch','run':actual,'image_sha256':meta['image_sha256']})
   if actual['error'] or actual['seconds']>1:break
r.dump(a.work/'MEASURE.json',{'rows':results,'sum_child_s':round(sum(x.get('run',{}).get('seconds',0) for x in results),6),'match_rows':sum(x['status']=='match' for x in results)})
print('timing rows',len(results),'matches',sum(x['status']=='match' for x in results))
