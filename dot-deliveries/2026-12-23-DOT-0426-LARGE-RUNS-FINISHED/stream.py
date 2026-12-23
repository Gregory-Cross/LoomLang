"""Prior inputs at immutable public bindings. Stream all complete records, no output cap.
Use only passed bound generator sources; no mutable previous working files."""
import json,hashlib,pathlib,sys,os,resource,time,subprocess,signal,tempfile,fcntl,collections,gzip,copy,re,importlib.util
HERE=pathlib.Path(__file__).resolve().parent;R=HERE.parent
I=R/'inputs/dot-deliveries'
A=next(I.glob('*0423*'));B=next(I.glob('*0419*'))
sys.path.insert(0,str(B))
import e3,witness,upper,model
spec=importlib.util.spec_from_file_location('old_checker',A/'checkers.py');ch=importlib.util.module_from_spec(spec);spec.loader.exec_module(ch)
MEM=4<<30;TIME=3600;resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM))
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
def readrows(path):return list(map(json.loads,path.open()))
def result(m):
 v=m.get('output',m.get('result'))
 if isinstance(v,(list,tuple))and v[0]=='case':return f'{v[1]}.{v[2]}(⟨⟩)'
 return v
predA={(r['name'],r['key']):r for r in readrows(A/'MODEL.jsonl')}
predB={r['key']:r for r in readrows(B/'LOWER-MODEL.jsonl')+readrows(B/'UPPER-MODEL.jsonl')+readrows(B/'HAND-CONTROLS.jsonl')}
BIN=R/'build/evaluator';LOCK=R.parent/'loom-workshop-r5/build.lock'
SAMPLES=R/'samples';SAMPLES.mkdir(exist_ok=True)
class Deadline(Exception):pass
def alarm(*a):raise Deadline()
def run(key,doc,raw,pred,source):
 # Keep first and last 100 lines as actually emitted, exact digest; no physical output storage.
 first=[];last=collections.deque(maxlen=100);hashes=hashlib.sha256();total=lines=paid=0;projection=None;event=None;pre=None;reason=None
 cpu=time.process_time()
 with LOCK.open('ab')as lock,tempfile.TemporaryFile()as inp,tempfile.TemporaryFile()as err:
  inp.write(raw);inp.seek(0);print(key,'waiting shared slot',flush=True);fcntl.flock(lock,fcntl.LOCK_EX);print(key,'slot acquired',flush=True)
  t=time.monotonic();rc=None;usage=None;proc=None
  try:
   proc=subprocess.Popen([str(BIN),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=err,bufsize=1<<20)
   old=signal.signal(signal.SIGALRM,alarm);signal.setitimer(signal.ITIMER_REAL,TIME)
   try:
    for l in proc.stdout:
     total+=len(l);lines+=1;hashes.update(l)
     if lines%250000==0:
      print(key,'stream progress',lines,total,flush=True)
      with (HERE/'PREFIX-CHECKPOINTS.jsonl').open('a',buffering=1)as ck:ck.write(enc(dict(key=key,lines=lines,bytes=total,prefix_sha256=hashes.copy().hexdigest())).decode())

     if lines<=100:first.append(l)
     last.append(l)
     if b'"kind":"private-event"'in l:
      event=l;paid+=1
     elif b'"kind":"public-projection"'in l:projection=l
     elif b'"kind":"pre-entry"'in l:pre=l
    _,st,usage=os.wait4(proc.pid,0);rc=os.waitstatus_to_exitcode(st);proc.returncode=rc
   except Deadline:
    reason='timeout'
    proc.kill();_,st,usage=os.wait4(proc.pid,0);rc=os.waitstatus_to_exitcode(st);proc.returncode=rc
   finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old);proc.stdout.close()
  except OSError as ex:reason='launch-'+type(ex).__name__
  wall=time.monotonic()-t;err.seek(0);errb=err.read();fcntl.flock(lock,fcntl.LOCK_UN)
 # Samples stored compressed temporary; public transport packed separately.
 batch=key.replace('/','_')
 sample={}
 for tag,part in [('first',first),('last',list(last))]:
  b=b''.join(part);p=SAMPLES/(batch+'.'+tag+'.gz');p.write_bytes(gzip.compress(b,mtime=0))
  sample[tag]={'name':p.name,'bytes':len(b),'sha256':sha(b),'lines':len(part)}
  if key=='0423-petersen-full' and tag=='last':(R/'reader-last100.jsonl').write_bytes(b)
 out={'key':key,'source':source,'doc_sha256':sha(raw),'doc_bytes':len(raw),'binary_sha256':sha(BIN.read_bytes()),'record_sha256':hashes.hexdigest(),'record_bytes':total,'record_lines':lines,'private_event_lines':paid,'exit':rc,'reason':reason,'elapsed_s':round(wall,6),'consumer_cpu_s':round(time.process_time()-cpu,6),'child_user_s':round(usage.ru_utime,6)if usage else None,'child_sys_s':round(usage.ru_stime,6)if usage else None,'peak_rss_kib':usage.ru_maxrss if usage else None,'stderr_bytes':len(errb),'stderr_sha256':sha(errb),'stderr_head':errb[:350].decode(errors='replace'),'sample':sample,'expected':{'result':result(pred),'W':pred['W'],'C':pred['C'],'E':pred['E']}}
 if pre:
  try:out['pre_entry']=json.loads(pre).get('report')
  except ValueError:out['pre_entry']='unreadable'
 if rc==0 and not errb and projection and event and reason is None:
  try:
   ev=json.loads(event);p=json.loads(projection);r=p['projection']['result'];W,C=ev['committed_pair'];E=ev['committed_prefix_after']
   identity=all((x['batch'],x['start'],x['observer'])==(doc['batch'],doc['start'],'ordinary')for x in (ev,p))
   out.update(result=r,W=W,C=C,E=E,identity=identity,matching=identity and paid==E and r==result(pred) and (W,C,E)==(pred['W'],pred['C'],pred['E']))
  except (KeyError,ValueError,TypeError)as ex:out['reason']='record-parse-'+type(ex).__name__
 out['status']='MATCH'if out.get('matching')else 'TIMEOUT'if reason=='timeout'else 'NOT_COMPLETE'if rc!=0 or reason or not projection else 'MISMATCH'
 return out
def docA(name,val,key,prior_key):
 m=predA[name,prior_key];d=ch.document(name,val,ch.duties(name),key,grant={'W':m['W'],'C':m['C']})
 # exact historical model doc (generous grant), compared before current replay
 old=ch.document(name,val,ch.duties(name),key)
 assert sha(ch.enc(old))==m['doc_sha256']
 return d,ch.enc(d),m
def a_cases():
 for name,v in ch.certificates().items():
  d,raw,m=docA(name,v,'full','full');yield f'0423-{name}-full',d,raw,m,'0423 full'
  for k,x in enumerate(ch.wrongs(name,v)):
   key=f'wrong{k}';d,raw,m=docA(name,x,key,key);yield f'0423-{name}-{key}',d,raw,m,'0423 whole wrong'
 # Degree-preserving supplemental whole tests (old full price, old grant)
 for x in readrows(A/'TWO-SWITCH.jsonl'):
  name=x['name'];v=[list(row)for row in ch.certificates()[name]]
  for i,j in x['old']:v[i][j]=v[j][i]=0
  for i,j in x['new']:v[i][j]=v[j][i]=1
  m=x['model'];d=ch.document(name,v,ch.duties(name),'switch-full')
  assert sha(ch.enc(d))==m['doc_sha256']
  d['grant']={'W':m['W'],'C':m['C']};yield f'0423-{name}-switch-full',d,ch.enc(d),m,'0423 whole 2-switch'
def b_cases():
 for row in json.loads((B/'CERTIFICATES.json').read_bytes()):
  key=row['key'];g=e3.lower_graph(row['kind'],row['n'],row['r'],row['l'])
  d=e3.make_start(g,row['values'],max(row['n'],row['r']+2),key);raw=e3.raw(d);p=predB[key]
  assert sha(raw)==p['start_sha256'],key
  yield '0419-'+key,d,raw,p['model'],'0419 whole lower'
 for row in readrows(B/'HAND-CONTROLS.jsonl'):
  k=row['key'];kind,n,r=('schur',4,2)if k=='hand-S2-near'else('vdw',8,2)
  g=e3.lower_graph(kind,n,r,3);d=e3.make_start(g,row['values'],n,k);raw=e3.raw(d)
  assert sha(raw)==row['start_sha256'];yield '0419-'+k,d,raw,row['model'],'0419 whole lower extra'
 for name,kind,n,r in [('S3-upper','schur',14,3),('W3-upper','vdw',9,2)]:
  tree=json.loads((B/(name+'.tree.json')).read_bytes());g=json.loads((B/(name+'.program.json')).read_bytes())
  assert g==upper.upper_graph(kind,n,r)
  for fault in ('','missing_child','prefix','bad_leaf'):
   x=copy.deepcopy(tree)
   if fault=='missing_child':x[2].pop()
   elif fault=='prefix':x[2][0][0][-1]=(x[2][0][0][-1]+1)%r
   elif fault=='bad_leaf':
    y=x
    while y[1]!=0:y=y[2][0]
    y[2]=[0,0,0]
   key=name+('-'+fault if fault else '')
   d=e3.make_start(g,x,max(n,r+2),key,W=50_000_000,C=10_000_000);raw=e3.raw(d);p=predB[key]
   assert sha(raw)==p['start_sha256'],key
   yield '0419-'+key,d,raw,p['model'],'0419 whole upper'
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else 'base'
 file=HERE/'RUNS.jsonl'
 done={r['key'] for r in readrows(file)}if file.exists()else set()
 # first smallest for independent reader, then larger 0419 whole upper ahead of controls,
 # then remaining 0423. Keep queue progressing without separate output cap.
 def selection():
  ar=list(a_cases());br=list(b_cases())
  yield ar[0]
  yield from (x for x in br if x[0]=='0419-S3-upper')
  yield from (x for x in ar[1:] if x[0].endswith('-full')and '-switch-'not in x[0])
  yield from (x for x in br if x[0]!='0419-S3-upper')
  yield from (x for x in ar[1:] if not x[0].endswith('-full')or '-switch-'in x[0])
 cases=selection() if mode=='base'else []
 with file.open('a',buffering=1)as f:
  for key,d,raw,m,src in cases:
   if key in done:continue
   row=run(key,d,raw,m,src);f.write(enc(row).decode());print(key,row['status'],row['record_bytes'],row['elapsed_s'],flush=True)
if __name__=='__main__':main()
