import json,hashlib,pathlib,subprocess,resource,tempfile,fcntl,collections
from suggest import rewrite
base=next(pathlib.Path('../inputs/dot-deliveries').glob('*0361*'));prior=next(pathlib.Path('../inputs/dot-deliveries').glob('*0365*'))
exe=pathlib.Path('../../workshop-base356/build/evaluator').resolve()
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
CAP=8000001
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def run(d,b):
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e,pathlib.Path('../../loom-workshop-r5/build.lock').open('rb') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:r=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=limit,timeout=5).returncode
  except subprocess.TimeoutExpired:r=None
  o.seek(0);raw=o.read();e.seek(0);err=e.read()
 z={'exit':r,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'stderr':err.decode(errors='replace'),'start_sha256':hashlib.sha256(b).hexdigest()}
 if r==0 and not err:
  a=list(map(json.loads,raw.splitlines()));p=a[-1]['projection'];es=[x for x in a if x['kind']=='private-event']
  z.update(status='complete',result=p.get('result'),stop=p.get('stop'),paid=[sum(x['event_debit'][i] for x in es) for i in (0,1)],E=len(es),calls={d+'@'+s:n for (d,s),n in collections.Counter((q['definition'],q['occurrence']) for q in es if q['event']=='call').items()})
 else:z['status']='stream-cap' if len(raw)>=CAP else 'timeout' if r is None else 'abnormal'
 return z
def main():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 old={r['graph']:r for r in map(json.loads,(prior/'PROGRAMS.jsonl').read_text().splitlines()) if r['card']=='0361'}
 out=pathlib.Path('../actual-starts');out.mkdir(exist_ok=True)
 for p in sorted(base.glob('*START.json')):
  b=p.read_bytes();d=json.loads(b);g,ls,kept=rewrite(d['program']);assert kept
  # Model ledger graph_sha is exact canonical graph hash, match using known encoded variants.
  graph_sha=hashlib.sha256(json.dumps(d['program'],separators=(',',':'),sort_keys=True,ensure_ascii=False).encode()).hexdigest()
  row={'name':p.name,'prior':old.get(p.name),'graph_sha_sorted':graph_sha,'suggestions':ls,'applied':kept}
  row['original']=run(d,b)
  d['program']=g;nb=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode();(out/p.name).write_bytes(nb);row['changed']=run(d,nb)
  s,r=row['original'],row['changed']
  if s['status']==r['status']=='complete':
   row['predicted_delta']=sum(q['W']*s['calls'].get(q['def']+'@'+q['site'],0) for q in kept)
   row['delta']=[s['paid'][i]-r['paid'][i] for i in (0,1)]
   row['match']=s['result']==r['result'] and s['stop']==r['stop']==None and row['delta']==[row['predicted_delta'],0]
  print(json.dumps(row,separators=(',',':'),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
