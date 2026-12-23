import harness as h,sys,threading,math
from pathlib import Path
def stream(args,inp,cap,cwd,ready=False):
 import os,tempfile,subprocess,time,json,hashlib,resource
 t=time.monotonic();hash=hashlib.sha256();n=l=0;terminal=None;settled=None;paid=None;timed=False;last=None;rf=wf=None;e=h.env.copy()
 if ready:rf,wf=os.pipe();os.set_blocking(rf,False);e['LOOM_M1_READY']=str(wf)
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as err:
  f.write(inp);f.seek(0)
  p=subprocess.Popen(args,cwd=cwd,env=e,stdin=f,stdout=subprocess.PIPE,stderr=err,pass_fds=(wf,) if ready else ())
  if ready:os.close(wf)
  def kill():
   nonlocal timed
   timed=True
   try:p.kill()
   except ProcessLookupError:pass
  timer=threading.Timer(cap,kill);timer.start()
  for line in p.stdout:
   hash.update(line);n+=len(line);l+=line.endswith(b'\n')
   try:
    x=json.loads(line)
    if x.get('kind')=='public-projection':terminal=x.get('projection',{}).get('result')
    if x.get('kind')=='pre-entry':terminal='PRE_ENTRY'
    if x.get('phase')=='Commit' and 'settled' in x:
     settled=x['settled'];paid=x.get('committed_prefix_after',paid)
   except ValueError:pass
  rc=p.wait();timer.cancel();err.seek(0);eb=err.read()
  r=dict(exit=rc,timeout=timed,seconds=round(time.monotonic()-t,6),bytes=n,lines=l,sha256=hash.hexdigest(),stderr_sha256=hashlib.sha256(eb).hexdigest(),stderr_bytes=len(eb),result=terminal,settled=settled,paid=paid,children_peak_rss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
  if ready:r['ready']=os.read(rf,2)==b'R';os.close(rf)
 return r
def one(row):
 name=row['name'];form=row['form'];raw=(h.Q/'starts'/f'{name}-{form}.json').read_bytes();d=h.json.loads(raw)
 expected=row['expected'];v=expected[1]
 target=expected[0]+'.0('+ (str(v) if isinstance(v,int) else '<'+','.join(map(str,v))+'>')+')'
 cap=600 if 'digits' in name and any(s in name for s in ('50digits','100digits','200digits')) else 30
 out={'name':name,'form':form,'input_sha256':h.sha(raw),'expected':expected,'cap':cap}
 h.fcntl.flock(h.lock,h.fcntl.LOCK_EX)
 try:
  a=stream([str(h.W/'ref/evaluator'),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],raw,cap,h.W)
  out['ref']=a
  if a['settled']:a['cost']=[d['grant']['W']-a['settled'][0],d['grant']['C']-a['settled'][1]]
  try:
   c,img,offer,hash=h.comp(raw,'ordinary');out['build']=c;out['c_sha']=hash
   if img:
    b=stream([str(img)],offer,cap,img.parent,True);out['native']=b
    if b['settled']:b['cost']=[d['grant']['W']-b['settled'][0],d['grant']['C']-b['settled'][1]]
    out['equal']=not(a['timeout'] or b['timeout']) and a['exit']==b['exit'] and a['sha256']==b['sha256'] and a['bytes']==b['bytes'] and a['lines']==b['lines'] and a['result'] is not None
  except Exception as e:out['compiler_blocked']=type(e).__name__;out['compiler_reason']=str(e).replace(str(h.Q),'<scratch>')[:180]
 finally:h.fcntl.flock(h.lock,h.fcntl.LOCK_UN)
 return out
if __name__=='__main__':
 rows=list(map(h.json.loads,open(h.D/'CONVERSION.jsonl')))
 # All 59 after, smaller inputs then 50/100/200, plus before subset; freeze order before running.
 def order(r):return (int('digits' in r['name'] and r['name']!='prime-20digits'),r['form']!='after',r['name'])
 for row in sorted(rows,key=order):
  if row['form']=='before' and row['name'] not in ('prime-2','prime-3','prime-5','prime-1009','prime-20digits','prime-50digits','prime-100digits','prime-200digits'):continue
  print(h.json.dumps(one(row),separators=(',',':')),flush=True)
