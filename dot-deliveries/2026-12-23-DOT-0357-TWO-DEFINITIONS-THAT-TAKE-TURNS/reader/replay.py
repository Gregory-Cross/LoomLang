import sys,pathlib,json,subprocess,tempfile,fcntl,resource,hashlib,time
root=pathlib.Path.cwd()
sys.path.insert(0,'q0357/delivery');import machines
p=root/'q0357-root-review';m=json.loads((p/'machine.json').read_text())
exe=root/'workshop-base356/build/evaluator';assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8<<20,8<<20))
for mode,expected in [('mutual',(217,17)),('dispatch',(351,27))]:
 d=machines.compile(m,mode);raw=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode();(p/(mode+'.json')).write_bytes(raw)
 with open(root/'loom-workshop-r5/build.lock','r') as l,tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=5,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:rc='timeout'
  f.seek(0);out=f.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 (p/(mode+'.jsonl')).write_bytes(out);(p/(mode+'.err')).write_bytes(err)
 rows=[json.loads(x) for x in out.splitlines()]
 paid=[x for x in rows if x.get('kind')=='private-event'];last=rows[-1].get('projection',{}) if rows else {};pair=paid[-1]['committed_pair'] if paid else None
 print(mode,'exit',rc,'result',last,'paid',pair,'expected',expected,'matches',last.get('result')==17 and pair==list(expected),'sha256',hashlib.sha256(out).hexdigest(),'elapsed',time.monotonic()-t,'stderr',err[:100],flush=True)
