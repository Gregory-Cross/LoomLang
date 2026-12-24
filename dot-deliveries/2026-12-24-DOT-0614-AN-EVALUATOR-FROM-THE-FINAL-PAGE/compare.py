"""Bounded private capture, publish only digests/comparison counts. No raw record storage."""
import argparse,collections,csv,fcntl,hashlib,json,os,re,resource,selectors,signal,subprocess,tempfile,time,lzma
from pathlib import Path
A=argparse.ArgumentParser()
A.add_argument('--work',type=Path,required=True);A.add_argument('--lock',type=Path,required=True)
A.add_argument('--panel',choices=['set','draw'],required=True);A.add_argument('--engine',choices=['reference','blind'],required=True)
A.add_argument('--blind',type=Path); A.add_argument('--begin',type=int,default=0);A.add_argument('--end',type=int,default=100000)
A.add_argument('--out',type=Path,required=True);args=A.parse_args()
CAP=8*1024**2;ERR=1024**2;DEADLINE=15;OBS=['ordinary','linked-exact']
sha=lambda b:hashlib.sha256(b).hexdigest()
def limit():resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def capture(cmd,data):
 # Public input temporary, stdout & stderr read incrementally in bounded memory only.
 with tempfile.TemporaryFile() as f:
  f.write(data);f.seek(0);p=subprocess.Popen(cmd,stdin=f,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=limit,start_new_session=True)
  s=selectors.DefaultSelector();s.register(p.stdout,selectors.EVENT_READ,0);s.register(p.stderr,selectors.EVENT_READ,1)
  b=[bytearray(),bytearray()];deadline=time.monotonic()+DEADLINE; why=''
  while s.get_map():
   t=deadline-time.monotonic()
   if t<=0:why='time';break
   for k,_ in s.select(t):
    v=k.data;z=os.read(k.fileobj.fileno(),min(65536,(CAP,ERR)[v]+1-len(b[v])))
    if not z:s.unregister(k.fileobj);continue
    b[v].extend(z)
    if len(b[v])>(CAP,ERR)[v]:why='stdout cap' if v==0 else 'stderr cap';break
   if why:break
  if not why:
   try:p.wait(timeout=max(.001,deadline-time.monotonic()))
   except subprocess.TimeoutExpired:why='time'
  if why:
   # Only the process group created by this invocation.
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   p.wait()
  s.close();p.stdout.close();p.stderr.close();out,err=map(bytes,b)
  pref=re.search(rb'(?m)^(refused:|program:|document:|reader:)',err)
  return p.returncode,out, bool(pref),why
def summarize(code,out,pref,why):
 # Public projection and prices only; privately compare semantic hash, no internal event body persisted.
 info={'exit':code,'sha256':sha(out),'bytes':len(out),'lines':out.count(b'\n'),'prefix':pref,'limit':why,'class':'incomplete','paid':None,'answer':None}
 if why:return info
 if code==2 and not out and pref:info['class']='refusal';return info
 if code!=0:return info
 try:
  if not out.endswith(b'\n'):return info
  lines=[json.loads(l) for l in out.splitlines()];last=lines[-1]
  if last.get('kind')=='pre-entry':info['class']='report';info['answer']=sha(json.dumps(last['report'],sort_keys=True,ensure_ascii=False).encode());return info
  p=last['projection']
  info['projection_sha']=sha(json.dumps(p,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
  if last.get('kind')=='reduced-semantic-record-not-full-wire':
   info['public_sha']=sha(json.dumps(last['public_projection'],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
  else:
   info['public_sha']=sha(json.dumps(last,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode())
  v={k:p[k] for k in ['result','stop','failure'] if k in p}
  if len(v)!=1:return info
  info['class']=next(iter(v));info['answer']=sha(json.dumps(v,sort_keys=True,ensure_ascii=False).encode())
  info['paid']=last['paid'] if last.get('kind')=='reduced-semantic-record-not-full-wire' else next((row['committed_pair'] for row in reversed(lines) if 'committed_pair' in row),[0,0])
 except (ValueError,KeyError,IndexError,TypeError):pass
 return info
folder=args.work/'tree/compiler/m2/editions/E4/tests'
if args.panel=='set':
 src=folder/'starts.jsonl'; want={(r['name'],r['observer']):(int(r['exit']),int(r['bytes']),r['sha256']) for r in csv.DictReader((folder/'expected.tsv').open(),delimiter='\t')}
else:src=args.work/'draw.jsonl';want={}
raw=src.read_bytes(); assert raw.endswith(b"\n"); docs=[x+b"\n" for x in raw.split(b"\n")[:-1]]
ref=args.work/'ref-build/evaluator'
start=time.monotonic(); counts=collections.Counter()
def timeout_handler(*a):raise TimeoutError('shared heavy slot wait180')
signal.signal(signal.SIGALRM,timeout_handler)
with args.out.open('w') as f:
 for i in range(args.begin,min(args.end,len(docs))):
  data=docs[i];d=json.loads(data);key=d['batch']+'/'+d['start'];name=d['start']
  # One document, paired observer offers serially. Natural lock release per doc.
  with args.lock.open('rb') as lock:
   try:signal.alarm(180);fcntl.flock(lock,fcntl.LOCK_EX)
   except TimeoutError:print('lock wait, no run',i,flush=True);continue
   finally:signal.alarm(0)
   try:
    with tempfile.NamedTemporaryFile() as inp:
     inp.write(data);inp.flush()
     for o in OBS:
      cmd=[str(ref),key,o,'program-stdin',str(len(data))] if args.engine=='reference' else ['perl',str(args.blind),inp.name,o]
      code,out,pref,why=capture(cmd,data)
      s=summarize(code,out,pref,why);s.update(i=i,name=name,observer=o,start_sha=sha(data))
      if want:
       w=want[name,o]
       s['sealed_match']=not why and (code,len(out),sha(out))==w and (code!=2 or pref)
      f.write(json.dumps(s,separators=(',',':'))+'\n');f.flush();counts[s['class']]+=1
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
 print('done',args.panel,args.engine,args.begin,args.end,dict(counts),'seconds',round(time.monotonic()-start,3),flush=True)
