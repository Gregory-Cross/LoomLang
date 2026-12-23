from pathlib import Path
import json,hashlib,base64,gzip,time,subprocess,resource,fcntl
P=Path(__file__).parent;Q=P.parent;exe=Q.parent/'workshop-base356/build/evaluator';lock=Q.parent/'loom-workshop-r5/build.lock'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000))
def archive(key,n,b):
 z=gzip.compress(b,mtime=0);parts=[]
 for i in range(0,len(z),65000):
  p=f'{key}-{n}-{i//65000:02}.gz.b64';(P/'captures'/p).write_bytes(base64.b64encode(z[i:i+65000])+b'\n');parts.append(p)
 return dict(bytes=len(b),sha256=sha(b),gz_sha256=sha(z),parts=parts)
def check(r,st,raw,err,ob):
 try:lines=[json.loads(l) for l in raw.splitlines()]
 except ValueError:lines=[]
 fin=lines[-1] if lines else {};p=fin.get('projection',{});report=fin.get('report',{});events=[x for x in lines if x.get('kind')=='private-event'];last=events[-1] if events else {}
 k='tool' if st==2 else 'pre' if fin.get('kind')=='pre-entry' else 'return' if 'result'in p else 'failure' if 'failure'in p else 'host' if 'cause'in p.get('stop',{}) else 'stop' if 'axis'in p.get('stop',{}) else 'incomplete'
 checks={'kind':k==r['kind'],'status':st==(2 if r['kind']=='tool' else 0),'transport':(not raw and bool(err)) if r['kind']=='tool' else (bool(raw) and raw.endswith(b'\n') and not err)}
 if r['kind']=='pre':checks.update(cause=report.get('cause')==r['cause'],rows=len(lines)==1)
 if r['kind'] in ('return','stop','host','failure'):
  checks['paid']=last.get('committed_pair')==r['paid'];checks['site']=r['site'] is None or last.get('site')==r['site'];checks['observer']=('available'in p and 'selected_debit'in p) if ob=='linked-exact' else ('available'not in p and 'selected_debit'not in p)
  if r['kind']=='return':checks['value']=p.get('result')==r['expected']
  elif r['kind']=='failure':checks['failure']=p.get('failure')=={'held':[],'payload':r['expected']}
  elif r['kind']=='host':checks['cause']=p.get('stop')=={'cause':r['cause']}
  else:checks['axis']=p.get('stop')=={'axis':r['cause']}
  if r['sample'] is not None and ob=='linked-exact':checks['sample']=[p.get('selected_debit'),p.get('available')]==r['sample']
  for x in ('request','deficits'):
   if r.get(x) is not None:checks[x]=last.get('requested' if x=='request' else x)==r[x]
 if r.get('stderr'):checks['diagnostic']=r['stderr'] in err.decode(errors='replace')
 return k,p,report,last,checks,lines
if __name__=='__main__':
 (P/'captures').mkdir(exist_ok=True)
 with open(P/'RESULTS.jsonl','w') as f:
  for i,r in enumerate(map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines())):
   b=(P/r['path']).read_bytes();assert sha(b)==r['sha256']
   for ob in r['observers']:
    with open(lock,'a') as l:
     fcntl.flock(l,fcntl.LOCK_EX)
     with open(Q/'native.out','w+b') as o,open(Q/'native.err','w+b') as e:
      t=time.monotonic()
      try:st=subprocess.run([str(exe),r['purchase'],ob,'program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=cap,timeout=12).returncode
      except subprocess.TimeoutExpired:st='TIMEOUT'
      sec=time.monotonic()-t;o.seek(0);e.seek(0);raw=o.read();err=e.read()
     fcntl.flock(l,fcntl.LOCK_UN)
    k,p,rep,last,checks,lines=check(r,st,raw,err,ob);key=f'{i:03}-{r["key"]}-{ob}'
    row=dict(key=r['key'],index=i,observer=ob,status=st,kind=k,projection=p,report=rep,paid=last.get('committed_pair'),site=last.get('site'),request=last.get('requested'),deficits=last.get('deficits'),terminal=last.get('terminal'),checks=checks,seconds=round(sec,6),record=archive(key,'out',raw),stderr=err.decode(errors='replace'),error=archive(key,'err',err))
    print(json.dumps(row,ensure_ascii=False,separators=(',',':')),file=f,flush=True)
    print(key,k,st,all(checks.values()),[x for x,y in checks.items() if not y],flush=True)
