"""Bounded Linux E3/E4 actual capture against frozen mathematical/price predictions."""
import argparse,fcntl,hashlib,json,pathlib,resource,subprocess,tempfile,time,sys,os
from checker import make_start
from panel import fromjson
P=pathlib.Path;HERE=P(__file__).resolve().parent
CAP=64*1024*1024;MEM=1<<30
def sha(b):return hashlib.sha256(b).hexdigest()
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def digest(f):
 f.seek(0);h=hashlib.sha256();total=0
 for b in iter(lambda:f.read(1<<20),b''):h.update(b);total+=len(b)
 return h.hexdigest(),total
def capture(argv,data,t):
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  status=None;incomplete=None
  try:status=subprocess.run(argv,input=data,stdout=o,stderr=e,timeout=t,preexec_fn=limit).returncode
  except subprocess.TimeoutExpired:incomplete='timeout'
  except OSError as exc:incomplete='launch-error '+str(exc.errno)
  od,osize=digest(o);ed,esize=digest(e)
  if osize>CAP or esize>CAP:incomplete='stream cap'
  elif status is not None and status<0:incomplete='signal '+str(-status)
  e.seek(0);diag=e.read(min(4096,esize)).decode(errors='replace')
  r=dict(exit=status,incomplete=incomplete,stdout_sha256=od,stdout_bytes=osize,stderr_sha256=ed,stderr_bytes=esize)
  if status!=0 or incomplete or not osize:
   r['diagnostic']=diag;r['status']='NOT RUN' if incomplete else 'diagnostic';return r,None
  o.seek(0);paid=[0,0];commits=0;count=0;project=None;eventlast=None
  try:
   for line in o:
    if not line.endswith(b'\n'):raise ValueError('missing LF')
    row=json.loads(line);count+=1
    if row['kind']=='private-event':
     paid=[a+b for a,b in zip(paid,row['event_debit'])]
     assert paid==row['committed_pair']
     commits=row['committed_prefix_after'];eventlast=row
    elif row['kind']=='public-projection':project=row['projection']
   if project is None or row['kind']!='public-projection':raise ValueError('no projection')
  except Exception as ex:
   r.update(status='incomplete-record',diagnostic=str(ex));return r,None
  result=project.get('result')
  state='prime' if result=='prime.0(⟨⟩)' else 'composite' if result=='composite.0(⟨⟩)' else 'unknown' if result=='unknown.0(⟨⟩)' else 'refused' if result in ('truth.0(⟨⟩)','option.0(⟨⟩)') else project.get('stop',{}).get('axis','unexpected')
  r.update(status=state,result=result,paid=paid,events=commits,lines=count,projection=project)
  selected=None
  if osize<=200000:
   o.seek(0);selected=o.read()
  return r,selected
def chunks(prefix):
 return [json.loads(l) for f in sorted(HERE.glob(prefix+'-*.jsonl')) for l in f.open()]
def main():
 a=argparse.ArgumentParser();a.add_argument('e3');a.add_argument('e4');a.add_argument('--node',default='node');a.add_argument('--lock',required=True);a.add_argument('--out',required=True);a.add_argument('--only',choices=['all','3','4'],default='all');p=a.parse_args()
 out=P(p.out);out.mkdir()
 e3=P(p.e3).resolve();e4=P(p.e4).resolve()
 assert sha(e3.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 assert sha(e4.read_bytes())=='48ac1bf19d14dad53e8ed7204c6cb4ecbb1e325d5e68523e01fff0a5869c409b'
 data=chunks('CERTIFICATES');prs={(x['id'],x['edition']):x for x in json.load(open(HERE/'PREDICTIONS.json'))}
 assert len(data)==307
 editions=[3,4] if p.only=='all' else [int(p.only)]
 for ed in editions:
  with open(p.lock,'a+b') as lock,(out/f'E{ed}-results.jsonl').open('x',buffering=1) as ledger:
   batch=0;begin=0.;matches=0;count=0
   for i,row in enumerate(data):
    name=row['id'];prediction=prs[name,ed]
    doc=make_start(fromjson(row['input']),name,ed)
    raw=(json.dumps(doc,separators=(',',':'))+'\n').encode()
    observers=['ordinary']+(['linked-exact'] if name in ('p7','composite15','unknown17') else [])
    for obs in observers:
     if not batch or time.monotonic()-begin>4.0 or batch>=60:
      if batch:fcntl.flock(lock,fcntl.LOCK_UN)
      fcntl.flock(lock,fcntl.LOCK_EX);begin=time.monotonic();batch=0
     argv=[str(e3),doc['batch']+'/'+name,obs,'program-stdin',str(len(raw))] if ed==3 else [p.node,'--jitless','--max-old-space-size=128',str(e4),obs]
     r,small=capture(argv,raw,min(4,4.8-(time.monotonic()-begin)));batch+=1;count+=1
     r.update(id=name,edition=ed,group=row['group'],n=row['n'],observer=obs,input_sha256=sha(raw),expected=prediction['status'])
     same=r.get('status')==prediction['status'] and r.get('paid')==prediction['paid'] and r.get('events')==prediction['events'] and r.get('result')==prediction['result']
     r['matches']=same
     if same:matches+=1
     if small is not None and name in ('p2','p3','composite15','unknown17','bad-factor15'):
      (out/f'E{ed}-{name}-{obs}.jsonl').write_bytes(small)
      (out/f'E{ed}-{name}.json').write_bytes(raw)
     ledger.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
     if i%20==0 or r.get('status')=='NOT RUN' or not same:print(f"E{ed} {name} {obs} {r['status']} paid {r.get('paid')} events {r.get('events')} {'MATCH' if same else 'NOT MATCH'} {r.get('incomplete') or ''}",flush=True)
   if batch:fcntl.flock(lock,fcntl.LOCK_UN)
  print(f"E{ed}: {matches}/{count} exact predicted outcome/price/event matches",flush=True)
if __name__=='__main__':main()
