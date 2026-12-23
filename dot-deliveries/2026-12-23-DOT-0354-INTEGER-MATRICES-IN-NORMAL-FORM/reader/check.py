import sys,json,pathlib,hashlib,subprocess,resource,fcntl,tempfile,time
root=pathlib.Path.cwd()
sys.argv=['check.py','q0354']
sys.path.insert(0,'q0354/delivery')
import graph
I=[[1,0,0],[0,1,0],[0,0,1]]
A=[[2,4,0],[0,6,6],[0,0,12]]
d=[[2,0,0],[0,6,0],[0,0,12]]
bad=[[2,0,0],[0,3,0],[0,0,12]]
cases=[('hand-snf','snf',dict(m=3,n=3,A=A,D=d,U=I,Ui=I,V=[[1,-2,2],[0,1,-1],[0,0,1]],Vi=[[1,2,0],[0,1,1],[0,0,1]],B=A,q=[3,2]),1),('hand-bad-div','snf',dict(m=3,n=3,A=bad,D=bad,U=I,Ui=I,V=I,Vi=I,B=bad,q=[1,4]),0),('hand-ob','ob',dict(m=3,n=3,A=A,b=[1,0,0],y=[1,0,0],g=2,q=[1,2,0],t=0,r=1),1)]
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(128<<20,128<<20))
out=root/'q0354-root-review'; exe=root/'workshop-base344/build/evaluator'
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
for name,k,c,expected in cases:
 doc=graph.graph(k);payload=graph.inp(c) if k=='snf' else graph.obinp(c)
 x,m=graph.model(doc,payload)
 print(name,'model',x,m.W,m.C,m.E,'expected',expected,flush=True)
 start=graph.lib.make_start(doc,payload,m.W,m.C,name,k)
 print(type(start),flush=True)
 if isinstance(start,bytes): raw=start
 elif isinstance(start,str):raw=start.encode()
 else:raw=(json.dumps(start,separators=(',',':'),ensure_ascii=False)+'\n').encode()
 (out/(name+'.json')).write_bytes(raw)
 data=json.loads(raw);key=data['batch']+'/'+data['start']
 with open(root/'loom-workshop-r5/build.lock','r') as lock, tempfile.TemporaryFile() as f, tempfile.TemporaryFile() as e:
  fcntl.flock(lock,fcntl.LOCK_EX)
  t=time.monotonic()
  try:rc=subprocess.run([str(exe),key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=12,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:rc='timeout'
  f.seek(0); h=hashlib.sha256();n=0;last=b''
  for line in f: h.update(line); n+=len(line); last=line
  e.seek(0); err=e.read()
  fcntl.flock(lock,fcntl.LOCK_UN)
  print('native',name,rc,n,h.hexdigest(),round(time.monotonic()-t,6),'stderr',err[:300].decode('utf8','replace'),'last',last[-500:].decode('utf8','replace'),flush=True)
