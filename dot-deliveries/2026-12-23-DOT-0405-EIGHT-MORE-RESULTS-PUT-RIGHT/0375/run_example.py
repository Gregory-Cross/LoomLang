"""Historical workshop runner for the standalone exercises; not a compiler build."""
import argparse,hashlib,json,pathlib,fcntl,subprocess,resource,tempfile,sys
a=argparse.ArgumentParser();a.add_argument('start');a.add_argument('--evaluator',required=True);a.add_argument('--lock',required=True);a.add_argument('--record',required=True);args=a.parse_args()
data=pathlib.Path(args.start).read_bytes();d=json.loads(data);e=pathlib.Path(args.evaluator).resolve()
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(2**30,2**30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
with open(args.lock,'a') as lk,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as err:
 fcntl.flock(lk,fcntl.LOCK_EX)
 if hashlib.sha256(e.read_bytes()).hexdigest()!='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad':sys.exit('UNKNOWN: different evaluator; no current-source qualification')
 try:rc=subprocess.run([str(e),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(data))],input=data,stdout=o,stderr=err,timeout=12,preexec_fn=cap).returncode
 except subprocess.TimeoutExpired:sys.exit('UNKNOWN: wall timeout')
 o.seek(0);raw=o.read();err.seek(0);error=err.read()
 if rc!=0 or error or not raw.endswith(b'\n'):sys.exit('UNKNOWN: incomplete run')
 rows=[json.loads(x) for x in raw.splitlines()]
 if rows[-1].get('kind')!='public-projection':sys.exit('UNKNOWN: no projection')
 with open(args.record,'xb') as f:f.write(raw)
 for r in rows:
  if r.get('kind')=='private-event':print(r.get('event'),r.get('event_debit'),r.get('settled'),r.get('requested'),r.get('deficits'))
 print(json.dumps(rows[-1]['projection'],ensure_ascii=False))
