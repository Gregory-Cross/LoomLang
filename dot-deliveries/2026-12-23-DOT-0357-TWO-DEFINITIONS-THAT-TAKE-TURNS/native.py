import json,sys,pathlib,hashlib,resource,tempfile,subprocess,fcntl,time
q=pathlib.Path(sys.argv[1]);d=q/'delivery';exe=sys.argv[2];lock=sys.argv[3]
assert hashlib.sha256(pathlib.Path(exe).read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000))
for x in map(json.loads,(q/'model.jsonl').read_text().splitlines()):
 for p in x['arms']:
  key=p['id'];raw=(d/(key+'.json')).read_bytes();assert hashlib.sha256(raw).hexdigest()==p['sha256']
  with open(lock,'rb') as l,tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
   fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
   try:r=subprocess.run([exe,'DOT0357/'+key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=out,stderr=err,timeout=5,preexec_fn=cap);rc=r.returncode
   except subprocess.TimeoutExpired:rc='TIMEOUT'
   wall=time.monotonic()-t; out.seek(0);b=out.read();err.seek(0);e=err.read();fcntl.flock(l,fcntl.LOCK_UN)
  W=C=E=0;pr=[];calls=[];parse=True;acts=[]
  for ln in b.splitlines():
   try:
    row=json.loads(ln)
    if row['kind']=='private-event':
     W+=row['event_debit'][0]; C+=row['event_debit'][1];E+=row['committed_prefix_after']-row['committed_prefix_before']
     if row['event']=='call' and 'commit' in row['terminal']:
      calls.append(dict(site=row['site'],activation=row['activation'],commit=row['terminal']['commit'],publication=next(f['publication'] for f in row['fragments'] if f['phase']=='Commit')))
    if row['kind']=='public-projection':pr.append(row['projection'])
   except (ValueError,TypeError,KeyError):parse=False
  result=pr[0].get('result') if len(pr)==1 else None
  matched=rc==0 and parse and len(pr)==1 and result==p['result'] and [W,C,E]==[p['W'],p['C'],p['E']] and not e
  print(json.dumps(dict(id=key,exit=rc,wall_s=wall,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),stderr=e.decode('utf8','backslashreplace')[:1000],actual=[W,C,E],expected=[p['W'],p['C'],p['E']],result=result,matched=matched,cap=len(b)>=8_000_000 or rc=='TIMEOUT',calls=calls)),flush=True)
