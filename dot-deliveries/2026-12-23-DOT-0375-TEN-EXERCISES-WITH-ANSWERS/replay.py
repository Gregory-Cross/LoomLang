import json,subprocess,pathlib,time,resource,hashlib,gzip,base64
P=pathlib.Path(__file__).resolve().parent;R=P.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
def arc(n,b):
 z=gzip.compress(b,mtime=0);files=[]
 for i in range(0,len(z),65000):
  p=f'captures/{n}-{i//65000:02}.gz.b64';(P/p).write_bytes(base64.b64encode(z[i:i+65000])+b'\n');files.append(p)
 return {'bytes':len(b),'sha256':sha(b),'gzip_sha256':sha(z),'chunks':files}
(P/'captures').mkdir(exist_ok=True)
with open(P/'RUNS.jsonl','w') as log,open(P/'CAPTURES.jsonl','w') as archive:
 for r in json.load(open(P/'PREDICTIONS.json')):
  data=(P/r['file']).read_bytes();d=json.loads(data);n=r['start'];ts=time.monotonic()
  with open(R/'last.out','w+b') as o,open(R/'last.err','w+b') as e:
   try:st=subprocess.run([str(R.parent/'workshop-base356/build/evaluator'),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(data))],input=data,stdout=o,stderr=e,timeout=12,preexec_fn=cap).returncode
   except subprocess.TimeoutExpired:st='TIMEOUT'
   elapsed=time.monotonic()-ts;o.seek(0);e.seek(0);raw=o.read();err=e.read()
  try:rs=[json.loads(x) for x in raw.splitlines()]
  except ValueError:rs=[]
  ev=[x for x in rs if x.get('kind')=='private-event'];last=rs[-1] if rs else {};proj=last.get('projection',{})
  paid=ev[-1].get('committed_pair') if ev else None
  checks={'status':st==0 and not err and last.get('kind')=='public-projection','paid':paid==r['expected_paid']}
  if r['expected_stop']:checks['outcome']=proj.get('stop',{}).get('axis')==r['expected_stop']
  elif r['expected_failure']:checks['outcome']=proj.get('failure',{}).get('payload')==r['expected_failure']
  else:checks['outcome']=proj.get('result')==r['expected_result']
  if r['expected_deficits'] is not None:checks['deficits']=ev[-1].get('deficits')==r['expected_deficits']
  x=r.get('extra') or {}
  if 'requested' in x:checks['request']=ev[-1].get('requested')==x['requested']
  if 'calls' in x:checks['calls']=sum(e.get('event')=='call' and e.get('terminal',{}).get('commit') is not None for e in ev)==x['calls']
  if 'gets' in x:checks['gets']=sum(e.get('event')=='get' and e.get('terminal',{}).get('commit') is not None for e in ev)==x['gets']
  rec={'start':n,'status':st,'seconds':round(elapsed,6),'stderr':err.decode(errors='replace')[:300],'bytes':len(raw),'sha256':sha(raw),'input_sha256':sha(data),'paid':paid,'projection':proj,'last_event':{k:ev[-1].get(k) for k in ('event','site','event_debit','requested','deficits','settled','committed_pair')} if ev else None,'events':len(ev),'checks':checks,'pass':all(checks.values())}
  log.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n')
  archive.write(json.dumps({'start':n,'stdout':arc(n+'-stdout',raw),'stderr':arc(n+'-stderr',err)},separators=(',',':'))+'\n')
  print(n,st,paid,proj,checks,flush=True)
