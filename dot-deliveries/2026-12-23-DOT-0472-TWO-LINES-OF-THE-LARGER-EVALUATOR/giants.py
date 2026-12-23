import pathlib,subprocess,json,hashlib,threading,time,resource,re,sys
from test import q,d,doc,raw,lim
def stream(image,z,cap):
 a=raw(z);path=q/(image+'-build')/'evaluator'
 # Pipe stdout drained continuously, hash line-wise; only small structural classifiers kept.
 p=subprocess.Popen([str(path),z['batch']+'/'+z['start'],'ordinary','program-stdin',str(len(a))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=lim)
 h=hashlib.sha256();n=0;lines=0;target=[];projection=False;err=bytearray()
 def drain():
  nonlocal n,lines,projection
  for line in p.stdout:
   h.update(line);n+=len(line);lines+=1
   if len(line)<100_000:
    try:
     r=json.loads(line)
     if r.get('kind')=='public-projection':projection=True
     if r.get('kind')=='private-event':target.append(dict(occurrence=r.get('occurrence'),phase=r.get('phase'),commit='commit' in r.get('terminal',{}),requested=r.get('requested'),deficits=r.get('deficits')))
    except ValueError:pass
   else:
    if b'"kind":"public-projection"' in line:projection=True
    # large rows only report line length, no payload retained
    target.append(dict(large_line_bytes=len(line)))
 def errs():
  while True:
   b=p.stderr.read(65536)
   if not b:return
   err.extend(b[:max(0,262144-len(err))])
 t=[threading.Thread(target=drain),threading.Thread(target=errs)]
 for w in t:w.start()
 p.stdin.write(a);p.stdin.close();s=time.monotonic();timedout=False
 try:p.wait(timeout=cap)
 except subprocess.TimeoutExpired:timedout=True;p.kill();p.wait()
 for w in t:w.join()
 return dict(name=z['start'],image=image,seconds=time.monotonic()-s,exit=p.returncode,cap=cap,timeout=timedout,sha256=h.hexdigest(),bytes=n,lines=lines,projection=projection,events=target,stderr=err.decode(errors='replace').replace(str(q.parent),'<scratch>'))
N=8000000;R=1<<23;w=1+23+R+4*(2*(R+2)).bit_length()+23+1+R+3
def docs():
 for name,amount,W,C,s in [('oversize',N,w,N+1,None),('work-short',N,w-1,N+1,None),('construction-short',N,w,N,None),('hold',N,w,N+1,'hold'),('commit',N,w,N+1,'commit'),('exact-width',N-1,w,N,None)]:
  yield 'new',doc('giant-'+name,'a4-pair',1,amount,'shl',W,C,s),120 if name=='exact-width' else 20
 for image in ['old','new']:
  z=doc('giant-add-after-shl','a4-pair',1,N-1,'shl',1000000000,100000000)
  sites=z['program']['definitions']['d']['sites'];sites['shift']=sites.pop('r');sites.update(r=['let','shift','sum'],sum=['prim','add',['l1','l2']],l1=['local','d.r'],l2=['local','d.r'])
  z['selection']=['d','sum',1]
  yield image,z,120
with (d/'GIANTS.jsonl').open('w') as out:
 for image,z,cap in docs():
  r=stream(image,z,cap);out.write(json.dumps(r)+'\n');out.flush()
