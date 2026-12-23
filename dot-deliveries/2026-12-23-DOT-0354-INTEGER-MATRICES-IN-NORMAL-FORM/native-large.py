import graph,sys,pathlib,json,resource,fcntl,tempfile,time,hashlib,subprocess
q=pathlib.Path(sys.argv[1]);d=q/'delivery';exe=sys.argv[2];lock=sys.argv[3]
assert hashlib.sha256(pathlib.Path(exe).read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
pred={r['id']:r for r in map(json.loads,(q/'model.jsonl').read_text().splitlines())}
cases=json.loads((d/'MATRICES.json').read_text())+list(map(json.loads,(d/'WRONG.jsonl').read_text().splitlines()))[:8]+json.loads((d/'OBSTRUCTION.json').read_text())
if len(sys.argv)>4:cases=[x for x in cases if x['id'] in sys.argv[4:]]
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(67_108_864,67_108_864))
for row in cases:
 k=row['id'];p=pred[k];c=row['certificate'];kind='ob' if k.startswith('OB') else 'snf';doc=graph.graph(kind)
 data=graph.lib.encode(graph.lib.make_start(doc,graph.obinp(c) if kind=='ob' else graph.inp(c),p['W'],p['C'],k,kind))
 with open(lock,'rb') as l:
  fcntl.flock(l,fcntl.LOCK_EX)
  with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
   t=time.monotonic()
   try:r=subprocess.run([exe,'DOT0332/'+k,'ordinary','program-stdin',str(len(data))],input=data,stdout=out,stderr=err,timeout=5,preexec_fn=limit);rc=r.returncode
   except subprocess.TimeoutExpired:rc='TIMEOUT'
   elapsed=time.monotonic()-t;out.seek(0);b=out.read();err.seek(0);e=err.read()
  fcntl.flock(l,fcntl.LOCK_UN)
 W=C=E=0;proj=[];parse=True
 for ln in b.splitlines():
  try:
   x=json.loads(ln)
   if x['kind']=='private-event':W+=x['event_debit'][0];C+=x['event_debit'][1];E+=x['committed_prefix_after']-x['committed_prefix_before']
   if x['kind']=='public-projection':proj.append(x['projection'])
  except (ValueError,KeyError,TypeError):parse=False
 result=proj[0].get('result') if len(proj)==1 else None
 good=rc==0 and parse and len(proj)==1 and result==int(p['expected']) and [W,C,E]==[p['W'],p['C'],p['E']] and not e
 print(json.dumps(dict(id=k,exit=rc,wall_s=elapsed,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),input_sha256=hashlib.sha256(data).hexdigest(),stderr=e.decode('utf8','backslashreplace')[:2000],paid=[W,C,E],expected=[p['W'],p['C'],p['E']],projection=result,passed=good,cap=len(b)>=67_108_864 or rc=='TIMEOUT')),flush=True)
