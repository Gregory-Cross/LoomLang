"""Hash stream and aggregate public outcomes/counters, no raw record file."""
import pathlib,json,hashlib,subprocess,threading,time,sys,os
q=pathlib.Path(__file__).resolve().parent.parent
def capture(exe,raw,observer,budget=20):
 doc=json.loads(raw);h=hashlib.sha256();size=rows=events=formations=activations=0;last=None;commits=0;total=None;timed=False;err=0;bad=False
 x=subprocess.Popen([str(exe),doc['batch']+'/'+doc['start'],observer,'program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0)
 def give():
  try:x.stdin.write(raw);x.stdin.close()
  except OSError:pass
 def drain():
  nonlocal err
  while True:
   b=x.stderr.read(65536)
   if not b:break
   err+=len(b)
 def stop():
  nonlocal timed
  timed=True;x.kill()
 t=threading.Thread(target=give,daemon=True);e=threading.Thread(target=drain,daemon=True);t.start();e.start();timer=threading.Timer(budget,stop);timer.start()
 try:
  # Parent stdout buffered reader line cap 16MiB.
  import io
  f=io.BufferedReader(x.stdout)
  while True:
   line=f.readline(16*1024*1024+1)
   if not line:break
   h.update(line);size+=len(line);rows+=1
   if not line.endswith(b'\n') or len(line)>16*1024*1024:bad=True;x.kill();break
   try:z=json.loads(line)
   except ValueError:bad=True;continue
   if z.get('kind')=='private-event':
    events+=1;commits=z.get('committed_prefix_after',commits);total=z.get('committed_pair',total)
    a=z.get('activation');activations=max(activations,a if type(a)==int else 0)
    if 'commit' in z.get('terminal',{}) and z.get('event') in ('add','sub','compare','tuple','case','length'):formations+=1
   elif z.get('kind')=='public-projection':last={k:v for k,v in z['projection'].items() if k in ('result','stop','selected_debit','available')}
  code=x.wait()
 finally:timer.cancel();t.join(1);e.join(1)
 return dict(exit=code,timeout=timed,malformed_or_cut=bad,bytes=size,sha256=h.hexdigest(),stderr_bytes=err,rows=rows,events=events,formations=formations,max_activation=activations,commits=commits,total=total,projection=last,complete=not timed and not bad and code==0 and last is not None and not err)
if __name__=='__main__':
 import fcntl
 d=q/'delivery';lock=open(q.parent/'loom-workshop-r5/build.lock','a');result=[]
 done={(x['name'],x['observer']) for x in map(json.loads,(d/'EXTRA-BASELINE.jsonl').read_text().splitlines())}
 for row in json.loads((d/'EXTRAS.json').read_text()):
  n=row['name'];raw=(d/'contrib/documents'/f'{n}.json').read_bytes()[:-1]
  for o in ('ordinary','linked-exact'):
   if (n,o) in done:continue
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:r=capture(q/'build/evaluator',raw,o,35 if n=='counter-50000' else 20)
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
   result.append(dict(name=n,observer=o,**r))
   with (d/'EXTRA-BASELINE.jsonl').open('a') as f:f.write(json.dumps(result[-1])+'\n')
   print(n,o,r['complete'],r['formations'],r['max_activation'],flush=True)
