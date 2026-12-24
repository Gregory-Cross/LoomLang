import pathlib,sys,json,subprocess,fcntl,resource
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';folder=d/'contrib/second-set';lock=open(q.parent/'loom-workshop-r5/build.lock','a')
rows=[json.loads(l) for p in sorted(folder.glob('answers-*.jsonl')) for l in p.read_text().splitlines()]
out=d/'SWEEP.jsonl';done={(x['name'],x['observer']) for x in map(json.loads,out.read_text().splitlines())} if out.exists() else set()
for row in rows:
 for o in sorted(row['answers']):
  if (row['name'],o) in done:continue
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:
   resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
   z=subprocess.run([sys.executable,'-B',str(folder/'run.py'),'--case',row['name'],'--observer',o,'--jsonl','--',str(q/'build-clean/evaluator')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=70)
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  try:
   vals=[json.loads(x) for x in z.stdout.splitlines()];assert len(vals)==2
   result=vals[0];assert vals[-1]['total']==1
  except Exception:result=dict(name=row['name'],observer=o,verdict='NOT RUN runner failure')
  result['runner_exit']=z.returncode;result['runner_stderr_bytes']=len(z.stderr)
  with out.open('a') as f:f.write(json.dumps(result,sort_keys=True)+'\n')
  print(row['name'],o,result['verdict'],flush=True)
