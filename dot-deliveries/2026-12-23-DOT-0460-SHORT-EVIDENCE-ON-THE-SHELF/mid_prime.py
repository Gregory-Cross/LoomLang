import importlib.util,sys,pathlib,signal,tempfile,fcntl,subprocess,os,time,json,hashlib,resource
from run import Q,D,IMG,encode,template,make,sizes,Meter,End,timer
A=next((Q/'inputs/dot-deliveries').glob('*0447*'));spec=importlib.util.spec_from_file_location('prior_delta',A/'delta.py');delta=importlib.util.module_from_spec(spec);spec.loader.exec_module(delta)
def run(i,n):
 doc,raw,claim=encode(template(i),i,make(i,n));streams={k:Meter() for k in ['raw','D1']};enc=delta.D1();dec=delta.D1();at=0;peak=0;final=None;err=None;prev=None;checkpoint=None
 with (Q.parent/'loom-workshop-r5/build.lock').open('ab') as lock,tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as stderr:
  inp.write(raw);inp.seek(0);fcntl.flock(lock,fcntl.LOCK_EX);tick=time.monotonic()
  p=subprocess.Popen([str(IMG),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=stderr)
  signal.signal(signal.SIGALRM,timer);signal.setitimer(signal.ITIMER_REAL,90 if n==1009 else 30)
  try:
   for b in p.stdout:
    x=delta.load(b);l=delta.dump(enc.line(x));assert delta.dump(dec.read(delta.load(l)))==b
    streams['raw'].add(b);streams['D1'].add(l);at+=1;peak=max(peak,len(b))
    if at==13810:
     import base64
     cp=delta.dump(['CP1',at,base64.b64encode(prev).decode(),hashlib.sha256(prev).hexdigest(),hashlib.sha256(b).hexdigest()])
     check=delta.D1();check.i=at-1;check.previous=delta.load(prev)
     assert delta.dump(check.read(delta.load(l)))==b
     checkpoint={'checkpoint':cp.decode(),'target_frame':l.decode(),'checkpoint_bytes':len(cp),'previous_raw_bytes':len(prev),'target_frame_bytes':len(l),'target_raw_bytes':len(b),'checkpoint_sha256':hashlib.sha256(cp).hexdigest(),'target_raw_sha256':hashlib.sha256(b).hexdigest()}
    prev=b
    if x.get('kind')=='public-projection':final=x
   _,st,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  except Exception as e:
   err='TIMEOUT' if isinstance(e,End) else f'{type(e).__name__}: {e}'
   p.kill();_,st,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  finally:signal.setitimer(signal.ITIMER_REAL,0);p.stdout.close()
  elapsed=time.monotonic()-tick;stderr.seek(0);eb=stderr.read(500).decode(errors='replace')
 if checkpoint:(D/'CHECKPOINT-PRIME-MID.json').write_text(json.dumps(checkpoint,ensure_ascii=False,indent=2)+'\n')
 return dict(family=i+8,size=n,status='COMPLETE' if p.returncode==0 and final and err is None else err or 'NO_TERMINAL',lines=at,peak_line=peak,seconds=elapsed,child_rss_kib=u.ru_maxrss,consumer_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,terminal=final,stderr=eb,exit=p.returncode,input_sha256=hashlib.sha256(raw).hexdigest(),streams={k:v.finish() for k,v in streams.items()})
if __name__=='__main__':
 x=run(0,1009)
 (D/'PRIME-DIRECT.json').write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
 print(x['status'],x['lines'],flush=True)
