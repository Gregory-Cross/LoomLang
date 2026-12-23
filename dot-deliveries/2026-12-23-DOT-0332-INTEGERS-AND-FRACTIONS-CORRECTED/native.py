"""Bounded exact-price actual Linux native capture runner. Resume only missing frozen IDs."""
from library import *
import hashlib,resource,subprocess,tempfile,time,fcntl,sys
from collections import Counter
D=Path(__file__).resolve().parent
ROOT=D.parents[1];EXE=ROOT/'workshop-base3332/build/evaluator';LOCK=ROOT/'loom-workshop-r5/build.lock'
CAP=64*1024*1024; MEM=1024**3
def sha(b):return hashlib.sha256(b).hexdigest()
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1))
def read(f,parse=False):
 f.seek(0);hh=hashlib.sha256();size=0;paid=[0,0];cum=[0,0];events=0;rows=0;projections=[];pre=0;bad=None
 for ln in f:
  size+=len(ln);hh.update(ln)
  if parse and bad is None:
   try:
    o=json.loads(ln)
    if o['kind']=='private-event':
     rows+=1
     for i,v in enumerate(o['event_debit']):paid[i]+=v
     events+=o['committed_prefix_after']-o['committed_prefix_before'];cum=o['committed_pair']
    elif o['kind']=='public-projection':projections.append(o['projection'])
    elif o['kind']=='pre-entry':pre+=1
   except (ValueError,KeyError,TypeError) as ex:bad=type(ex).__name__
 out=dict(bytes=size,sha256=hh.hexdigest())
 if parse:out.update(paid=paid,cumulative=cum,E=events,rows=rows,projections=projections,pre=pre,parse_error=bad)
 return out
def capture(exe,doc,r):
 obs=r.get('observer','ordinary');W,C=r['W'],r['C'];cmd=unpack(r['cmd']);raw=encode(make_start(doc,cmd,W,C,r['key'],r['kind']))
 assert len(raw)==r['bytes'] and sha(raw)==r['sha256'],r['key']
 start=time.monotonic();code=None;fault=None
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:
   child=subprocess.run([str(exe),'DOT0332/'+r['key'],obs,'program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4.8,preexec_fn=limits,check=False)
   code=child.returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as ex:fault='launch-'+str(ex.errno)
  out=read(o,True);err=read(e)
  if out['bytes']>CAP or err['bytes']>CAP:fault='stream-cap'
  if code is not None and code<0 and not fault:fault='signal-'+str(-code)
  if code==4 and not fault:fault='storage-exhaustion'
  pp=out.pop('projections');p=pp[0] if len(pp)==1 else None
  if fault:outcome='incomplete';value=None
  elif code!=0:outcome='tool-error' if code==2 else 'unexpected-exit';value=None
  elif out['parse_error'] or out['pre'] or p is None:outcome='bad-capture';value=None
  elif 'result' in p:outcome='return';value=p['result']
  elif 'stop' in p:outcome='stop';value=None
  elif 'failure' in p:outcome='failure';value=None
  else:outcome='unknown';value=None
  good=outcome=='return' and code==0 and fault is None and out['parse_error'] is None and out['pre']==0 and len(pp)==1 and err['bytes']==0 and out['paid']==out['cumulative']==[W,C] and out['E']==r['E'] and value==r['shown']
  result=dict(key=r['key'],kind=r['kind'],cohort=r['cohort'],op=r['op'],position=r['position'],doc_sha256=r['sha256'],observer=obs,outcome=outcome,result=value,exit=code,incomplete=fault,stdout=out,stderr=err,projection_count=len(pp),wall_s=round(time.monotonic()-start,5),passed=good)
  if not good:
   e.seek(0);result['diagnostic']=e.read(1000).decode('utf8','replace')
   if not fault:
    o.seek(0);b=o.read(100000)
    (D/f'capture-{r["key"]}.txt').write_bytes(b)
 return result
def main():
 assert sha(EXE.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 assert sha((D/'predictions.jsonl').read_bytes())=='9478fec9ac00476a856afcaf00c24c15fe41db4f84b6e68d3bf7b15c96f419a4'
 docs={k:json.loads((D/f'{k}-F.json').read_bytes()) for k in ('integer','fraction')}
 rows=[json.loads(l) for l in (D/'predictions.jsonl').read_text().splitlines()]
 # Smoke exact ten hand, and one from each wrong class first; no input tuning.
 order=sorted(rows,key=lambda r: (0 if r['cohort']=='hand' else 1 if r['cohort']=='wrong' and int(r['key'][-4:])<12 else 2 if r['cohort']=='skew' else 3,r['kind'],r['key']))
 log=D/'native-results.jsonl'
 done={r['key'] for r in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
 pending=[r for r in order if r['key'] not in done]
 i=0
 with log.open('a',buffering=1) as f:
  while i<len(pending):
   if (D/'STOP_AFTER_GROUP').exists():return
   with LOCK.open('ab') as l:
    fcntl.flock(l,fcntl.LOCK_EX); deadline=time.monotonic()+4.4;batch=0
    while i<len(pending) and batch<200:
     r=pending[i];ans=capture(EXE,docs[r['kind']],r);f.write(json.dumps(ans,separators=(',',':'),ensure_ascii=False)+'\n');i+=1;batch+=1
     if time.monotonic()>=deadline:break
   time.sleep(.015)
   if i%200<batch:print('progress',len(done)+i,'/',len(rows),flush=True)
 print('complete',len(done)+i)
if __name__=='__main__':main()
