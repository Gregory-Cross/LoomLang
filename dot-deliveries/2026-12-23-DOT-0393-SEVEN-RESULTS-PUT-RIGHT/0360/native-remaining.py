import graph,pathlib,sys,json,hashlib,subprocess,tempfile,time,resource,fcntl
q=pathlib.Path(sys.argv[1]);d=q/'delivery';exe=sys.argv[2];lock=sys.argv[3]
assert hashlib.sha256(pathlib.Path(exe).read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
pred={x['id']:x for x in map(json.loads,(q/'model.jsonl').read_text().splitlines())}
cases=[x for i,x in enumerate(map(json.loads,(d/'WRONG.jsonl').read_text().splitlines())) if i//9 not in (0,1,3,6,10,15,24)]
if len(sys.argv)>4:
 cases=(json.loads((d/'POLYNOMIALS.json').read_text())+list(map(json.loads,(d/'WRONG.jsonl').read_text().splitlines())))
 cases=[x for x in cases if x['id'] in sys.argv[4:]]
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(67_108_864,67_108_864))
for x in cases:
 k=x['id'];p=pred[k];raw=(json.dumps(graph.start(x['cert'],k,p['W'],p['C']),ensure_ascii=False,separators=(',',':'))+'\n').encode()
 with open(lock,'rb') as l,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic()
  try:r=subprocess.run([exe,'DOT0360/'+k,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=5,preexec_fn=cap);rc=r.returncode
  except subprocess.TimeoutExpired:rc='TIMEOUT'
  wall=time.monotonic()-t;o.seek(0);data=o.read();e.seek(0);err=e.read();fcntl.flock(l,fcntl.LOCK_UN)
 W=C=E=0;pr=[];parse=True
 for ln in data.splitlines():
  try:
   rec=json.loads(ln)
   if rec['kind']=='private-event':W+=rec['event_debit'][0];C+=rec['event_debit'][1];E+=rec['committed_prefix_after']-rec['committed_prefix_before']
   elif rec['kind']=='public-projection':pr.append(rec['projection'])
  except (ValueError,TypeError,KeyError):parse=False
 val=pr[0].get('result') if len(pr)==1 else None;shown=p['shown'];shown=int(shown) if shown.isdigit() else shown
 ok=rc==0 and parse and val==shown and [W,C,E]==[p['W'],p['C'],p['E']] and not err
 print(json.dumps(dict(id=k,exit=rc,wall_s=wall,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),input_sha256=hashlib.sha256(raw).hexdigest(),stderr=err.decode('utf8','backslashreplace')[:2000],actual=[W,C,E],expected=[p['W'],p['C'],p['E']],projection=val,passed=ok,cap=len(data)>=67_108_864 or rc=='TIMEOUT'),ensure_ascii=False),flush=True)
