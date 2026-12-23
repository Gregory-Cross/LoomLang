"""Re-run the independent reader's immutable E3 start bytes, with no model use."""
import sys,pathlib,json,subprocess,tempfile,fcntl,resource,hashlib,time
p=pathlib.Path(__file__).resolve().parent;exe=pathlib.Path(sys.argv[1]).resolve();lock=pathlib.Path(sys.argv[2]).resolve()
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(128<<20,128<<20))
for c in json.loads((p/'cases.json').read_text()):
 name=c['name'];raw=(p/(name+'.json')).read_bytes();d=json.loads(raw);key=d['batch']+'/'+d['start']
 with lock.open('ab') as l,tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:rc=subprocess.run([str(exe),key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=5,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:rc='timeout'
  f.seek(0);h=hashlib.sha256();n=0;last=b'';paid=None
  for line in f:
   h.update(line);n+=len(line);last=line
   try:
    v=json.loads(line)
    if v.get('kind')=='private-event':paid=v.get('committed_pair')
   except (ValueError,KeyError,TypeError):pass
  e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 try:proj=json.loads(last).get('projection',{})
 except (ValueError,TypeError):proj={}
 expected=c['expected'];got=proj.get('result');match=rc==0 and n<128<<20 and not err and (got==f'code.{expected}(⟨⟩)' if expected is not None else got in ('truth.0(⟨⟩)','option.0(⟨⟩)',0))
 print(json.dumps(dict(name=name,expected=expected,rc=rc,result=got,match=match,paid=paid if rc==0 else None,bytes=n,sha=h.hexdigest(),elapsed=round(time.monotonic()-t,6),stderr=err[:300].decode('utf8','replace'))),flush=True)
 assert match
