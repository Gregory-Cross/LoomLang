"""Exact Linux regular observer capture; standard library only."""
import pathlib,subprocess,tempfile,time,resource,hashlib,json
CAP=8_000_001
def sha(b):return hashlib.sha256(b).hexdigest()
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def capture(exe,data,key,observer):
 t=time.monotonic();fault=None
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  try:status=subprocess.run([str(exe),key,observer,'program-stdin',str(len(data))],input=data,stdout=f,stderr=e,timeout=2,preexec_fn=limits).returncode
  except subprocess.TimeoutExpired:status=None;fault='timeout'
  f.seek(0);body=f.read(CAP);e.seek(0);diag=e.read(CAP)
 if len(body)>=CAP or len(diag)>=CAP:fault='stream cap'
 if status is not None and status<0:fault='signal '+str(-status)
 return {'exit':status,'fault':fault,'bytes':len(body),'sha256':sha(body),'stderr_bytes':len(diag),'stderr_sha256':sha(diag),'wall_s':round(time.monotonic()-t,6)},body,diag
def strict_lines(b):
 if b and not b.endswith(b'\n'):raise ValueError('incomplete line')
 def pairs(xs):
  ans={}
  for k,v in xs:
   if k in ans:raise ValueError('duplicate key')
   ans[k]=v
  return ans
 return [json.loads(x.decode('utf-8'),object_pairs_hook=pairs) for x in b.split(b'\n')[:-1]]
