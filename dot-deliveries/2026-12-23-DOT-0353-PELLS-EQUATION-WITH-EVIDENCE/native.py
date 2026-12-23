"""Native E3 serial bounded capture. Frozen predictions supply exact grants only.
Usage: python -B native.py EVALUATOR LOCK PREDICTIONS.jsonl LOG.jsonl
Both paths must identify the exact documented workshop and shared build slot.
"""
from checker import *
import hashlib,resource,subprocess,tempfile,time,fcntl,sys
P=Path(__file__).resolve().parent
CAP=128*1024*1024;MEM=1024**3
EXPECTED_EXE='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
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
def capture(exe,doc,r,keep=False):
 v=unpack(r['input']);raw=encode(start(doc,v,r['W'],r['C'],r['key']))
 assert sha(raw)==r['sha256'] and len(raw)==r['bytes'],r['key']
 now=time.monotonic();code=None;fault=None
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:code=subprocess.run([str(exe),'DOT0353/'+r['key'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=4.8,preexec_fn=limits,check=False).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as ex:fault='launch-'+str(ex.errno)
  out=read(o,True);err=read(e);pp=out.pop('projections');p=pp[0] if len(pp)==1 else None
  if out['bytes']>CAP or err['bytes']>CAP:fault='stream-cap'
  if code is not None and code<0 and not fault:fault='signal-'+str(-code)
  if code==4 and not fault:fault='storage-exhaustion'
  result=p.get('result') if p is not None else None
  good=(not fault and code==0 and out['parse_error'] is None and out['pre']==0 and len(pp)==1 and err['bytes']==0 and out['paid']==out['cumulative']==[r['W'],r['C']] and out['E']==r['E'] and result==r['out'])
  if fault:
   out.update(paid=None,cumulative=None,E=None,rows=None)
   p=None;result=None
  ans=dict(key=r['key'],cohort=r['cohort'],expect=r['expected'],prediction=r['out'],result=result,projection=p,doc_sha256=r['sha256'],exit=code,cap=fault,status='MATCH' if good else 'INCOMPLETE' if fault else 'MISMATCH',stdout=out,stderr=err,projection_count=len(pp),child_s=round(time.monotonic()-now,6))
  if keep:
   (P/('raw-'+r['key']+'.input')).write_bytes(raw)
   for name,f in [('stdout',o),('stderr',e)]:
    f.seek(0);(P/('raw-'+r['key']+'.'+name)).write_bytes(f.read())
  return ans
def main():
 exe=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve();pred=Path(sys.argv[3]);log=Path(sys.argv[4]);assert sha(exe.read_bytes())==EXPECTED_EXE
 doc=compile_program();assert encode(doc)==(P/'PROGRAM.json').read_bytes()
 rows=list(map(json.loads,pred.read_text().splitlines()));rows=[r for r in rows if r['status']=='MODEL_RETURN']
 # Preserve ordering: all small d positive/sister (early), then all wrong and shape controls.
 order=sorted(rows,key=lambda r:(0 if r['key'] in ('positive-2','negative-2','positive-13','second-13','none-3','square-4') else 1 if r['cohort'] in ('positive','negative','none','square') else 2,r['key']))
 done={r['key'] for r in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
 pending=[r for r in order if r['key'] not in done];i=0;groups=0;active=0
 with log.open('a',buffering=1) as f:
  while i<len(pending):
   with lock.open('ab') as l:
    fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();deadline=t+4.4;batch=0
    while i<len(pending) and batch<100:
     r=pending[i];ans=capture(exe,doc,r,keep=r['key'] in ('positive-2','negative-2','square-4','second-13'))
     f.write(json.dumps(ans,ensure_ascii=False,separators=(',',':'))+'\n');i+=1;batch+=1
     if ans['status']=='MISMATCH':
      print('MISMATCH',ans,flush=True);return 1
     if time.monotonic()>=deadline:break
    active+=time.monotonic()-t;groups+=1
   time.sleep(.02)
   print('progress',len(done)+i,'/',len(rows),'groups',groups,'active_s',round(active,6),flush=True)
 print('complete',len(done)+i,'groups',groups,'active_s',round(active,6),flush=True)
 return 0
if __name__=='__main__':sys.set_int_max_str_digits(0);raise SystemExit(main())
