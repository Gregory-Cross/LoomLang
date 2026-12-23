import pathlib,sys,json,hashlib,resource,subprocess,tempfile,signal,time,fcntl,random,collections,os
from cases import *
from rewrite import rewrite,sites
from model import Model,Cap
Q=pathlib.Path(__file__).resolve().parent.parent; D=Q/'delivery';LOCK=Q.parent/'loom-workshop-r5/build.lock'
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,separators=(',',':'),ensure_ascii=False,sort_keys=True)+'\n').encode()
def put(f,row):f.write(enc(row).decode());f.flush()
olds=[template(i) for i in range(6)];news=[rewrite(t)for t in olds]
def write_programs():
 for i in range(6):
  p=D/f'program-{i+8:02d}-anf.json';p.write_bytes(enc(news[i]))
 print('site counts',[(sites(a),sites(b))for a,b in zip(olds,news)],flush=True)
def run_model(t,i,x):
 doc,raw,claim=encode(t,i,x);m=Model(t,doc);v=None;status='RETURN'
 try:v=m.run()
 except Cap:status='CAP'
 except (KeyError,ValueError,RecursionError)as e:status='MODEL_ERROR:'+str(e)
 return dict(status=status,result=v,W=m.W,C=m.C,E=m.E,input_sha256=sha(raw),claim=claim)
def compare_models():
 rng=random.Random(45620261223);deadline=time.monotonic()+120
 with (D/'MODEL.jsonl').open('w',buffering=1)as f:
  for k in range(2000+12):
   if time.monotonic()>deadline:break
   if k<12:
    i=k//2;n='original-'+str(k%2+1);x=original(i,k%2+1);bad=None
   else:
    i=(k-12)%6; n=rng.choice(sizes[i]);bad=rng.choice((False,True));x=make(i,n,bad,k)
   a=run_model(olds[i],i,x);b=run_model(news[i],i,x)
   same=a['status']==b['status']=='RETURN' and a['result']==b['result']
   expected_value=None if bad is None else expected(i,x,bad)
   put(f,dict(k=k,family=i+8,size=n,wrong=bad,input=x,expected=expected_value,old=a,new=b,same=same))
   if k<12 or k%100==0:print('model',k,i,n,a['status'],b['status'],same,a['result'],flush=True)
class End(Exception):pass
def timer(*a):raise End()
def native(t,i,x,img,tag):
 doc,raw,claim=encode(t,i,x); h=hashlib.sha256();n=lines=events=0;final=None;last=None;reason=None;pending=collections.Counter();peak=collections.Counter();old=signal.signal(signal.SIGALRM,timer)
 with LOCK.open('ab')as l,tempfile.TemporaryFile()as inp,tempfile.TemporaryFile()as err:
  inp.write(raw);inp.seek(0);fcntl.flock(l,fcntl.LOCK_EX)
  tick=time.monotonic();p=subprocess.Popen([str(img),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=err)
  signal.setitimer(signal.ITIMER_REAL,12)
  try:
   for line in p.stdout:
    n+=len(line);h.update(line);lines+=1
    if n>64000000:reason='OUTPUT_CAP';raise End()
    row=json.loads(line)
    if row['kind']=='private-event':
     last=row;events+=1
     for k in ('pending_arguments','pending_primitives','pending_construction','pending_loops'):
      if k in row:
       payload=row[k];pbytes=len(enc(payload))-1;pending[k]+=pbytes
       peak[k]=max(peak[k],pbytes)
    if row['kind']=='public-projection':final=row['projection']
   _,st,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  except End:
   if reason is None:reason='TIMEOUT'
   p.kill();_,st,u=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(st)
  finally:
   signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old);p.stdout.close()
  err.seek(0);eb=err.read();elapsed=time.monotonic()-tick
 status='RETURN' if p.returncode==0 and final and 'result'in final and reason is None and not eb else reason or 'NO_RETURN'
 return dict(status=status,result=final.get('result')if final else None,terminal=final,record_bytes=n,record_lines=lines,sha256=h.hexdigest(),exit=p.returncode,stderr=eb[:300].decode(errors='replace'),elapsed_s=elapsed,peak_rss_kib=u.ru_maxrss,W=last['committed_pair'][0]if last else None,C=last['committed_pair'][1]if last else None,E=last['committed_prefix_after']if last else None,event_lines=events,pending=dict(pending),peak_pending=dict(peak),input_sha256=sha(raw),claim=claim,tag=tag)
def run_native():
 img=Q/'evaluator';assert sha(img.read_bytes())=='d5311621ce357ab00906952e09e0c74a45af2f622b37c701302774ba687881f9'
 deadline=time.monotonic()+130
 with (D/'NATIVE.jsonl').open('w',buffering=1)as f:
  panel=[(i,n,make(i,n))for npos in range(5) for i,n in enumerate([s[npos] for s in sizes])]
  panel += [(i,'original-'+str(j),original(i,j))for j in (1,2)for i in range(6)]
  for i,n,x in panel:
   if time.monotonic()>deadline:break
   for arm,t in [('old',olds[i]),('new',news[i])]:
    a=native(t,i,x,img,arm)
    put(f,dict(family=i+8,size=n,input=x,**a));print(i+8,n,arm,a['status'],a['record_bytes'],a['result'],flush=True)
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
 write_programs()
 if sys.argv[1]=='model':
    with LOCK.open('ab')as l:
      fcntl.flock(l,fcntl.LOCK_EX);compare_models()
 elif sys.argv[1]=='native':run_native()
