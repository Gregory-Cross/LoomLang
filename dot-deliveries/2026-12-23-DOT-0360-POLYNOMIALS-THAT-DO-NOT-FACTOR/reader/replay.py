import sys,pathlib,json,subprocess,tempfile,fcntl,resource,hashlib,time
root=pathlib.Path.cwd();sys.argv=['replay.py','q0360'];sys.path.insert(0,'q0360/delivery');import graph
p=root/'q0360-root-review';exe=root/'workshop-base356/build/evaluator'
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(128<<20,128<<20))
for c in json.loads((p/'cases.json').read_text()):
 name=c['name'];d=graph.start(c['cert'],'review-'+name,10000000,10000000);raw=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode();(p/(name+'.json')).write_bytes(raw)
 key=d['batch']+'/'+d['start']
 with open(root/'loom-workshop-r5/build.lock','r') as l,tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:rc=subprocess.run([str(exe),key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=5,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:rc='timeout'
  f.seek(0);h=hashlib.sha256();n=0;last=b'';paid=None
  for line in f:
   h.update(line);n+=len(line);last=line
   try:
    v=json.loads(line)
    if v.get('kind')=='private-event':paid=v.get('committed_pair')
   except:pass
  e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 try:proj=json.loads(last).get('projection',{})
 except:proj={}
 expected=c['expect'];got=proj.get('result');match=rc==0 and (got==f'answer.{expected}(⟨⟩)' if expected is not None else got in (0,'option.0(⟨⟩)','truth.0(⟨⟩)'))
 print(json.dumps(dict(name=name,expected=expected,rc=rc,result=got,match=match,paid=paid,bytes=n,sha=h.hexdigest(),elapsed=round(time.monotonic()-t,6),stderr=err[:300].decode('utf8','replace'))),flush=True)
