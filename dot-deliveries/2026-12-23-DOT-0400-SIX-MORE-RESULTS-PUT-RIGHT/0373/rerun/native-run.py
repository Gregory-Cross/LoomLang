import pathlib,sys,json,hashlib,resource,subprocess,tempfile,fcntl,time
P=pathlib.Path(__file__).resolve().parents[1];rs=P/'rerun'
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));CAP=64*1024*1024
sha=lambda b:hashlib.sha256(b).hexdigest()
old=pathlib.Path(sys.argv[1]).resolve();draft=pathlib.Path(sys.argv[2]).resolve();L=pathlib.Path(sys.argv[3])
assert sha(old.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
assert sha(draft.read_bytes())=='8c273672173e14c2f5b393a74d2acec6d8576d7261010aee520a9848a8b201a7'
def cap():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def run(exe,b,key):
 with L.open('a')as l,tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();rc=None;fault=None
  try:rc=subprocess.run([str(exe),key,'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  finally:fcntl.flock(l,fcntl.LOCK_UN)
  n=o.tell();eb=e.tell();o.seek(0);e.seek(0);h=hashlib.sha256();paid=[0,0];E=0;pr=None
  if n>CAP or eb>CAP:fault='stream-cap'
  if rc is not None and rc<0:fault=fault or 'signal'+str(rc)
  if rc==4:fault=fault or 'storage-limit'
  err=e.read()
  for line in o:
   h.update(line)
   if fault:continue
   try:r=json.loads(line)
   except ValueError:fault='parse';continue
   if r['kind']=='private-event':
    paid=[a+b for a,b in zip(paid,r['event_debit'])];E=r['committed_prefix_after']
    if paid!=r['committed_pair']:fault='bad-prefix'
   if r['kind']=='public-projection':pr=r['projection']
  return dict(exit=rc,fault=fault,seconds=time.monotonic()-t,stdout_bytes=n,stdout_sha256=h.hexdigest(),stderr_bytes=eb,stderr_sha256=sha(err),diagnostic=err[:300].decode(errors='replace'),input_sha256=sha(b),paid=[*paid,E],projection=pr)
for name in ('OLD-START','NEW-START'):
 b=(P/(name+'.json')).read_bytes();d=json.loads(b);z=run(draft,b,d['batch']+'/'+d['start']);q=json.loads((P/(name+'-native-summary.json')).read_text());print(json.dumps(dict(key=name,historical_sample=True,match=z['input_sha256']==q['input_sha256'] and z['stdout_sha256']==q['stdout_sha256'] and z['exit']==q['status'] and z['stderr_sha256']==q['stderr_sha256'],**z),ensure_ascii=False),flush=True)
for row in map(json.loads,(rs/'native-plan.jsonl').open()):
 d=row['doc'];raw=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode();z=run(old if row['ed']==3 else draft,raw,d['batch']+'/'+d['start']);p=z['projection'] or {};kind=row['kind']
 if kind=='exact':ok=str(p.get('result'))==row['want'] and z['paid']==row['cost']
 elif kind=='Wshort':ok=p.get('stop',{}).get('axis')=='work'
 elif kind=='Cshort':ok=p.get('stop',{}).get('axis')=='construction'
 else:ok=p.get('stop',{}).get('axis') in ('work','construction')
 ok=ok and z['exit']==0 and z['fault'] is None and z['stderr_bytes']==0
 print(json.dumps(dict(key=row['key'],kind=kind,ed=row['ed'],match=ok,expected=row['want'],expected_cost=row['cost'],**z),ensure_ascii=False),flush=True)
