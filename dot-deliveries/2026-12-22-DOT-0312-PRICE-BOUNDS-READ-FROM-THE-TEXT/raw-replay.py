import argparse,fcntl,hashlib,json,resource,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--exe',type=Path,required=True);p.add_argument('--lock',type=Path,required=True);p.add_argument('--delivery',type=Path,required=True);a=p.parse_args()
resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,8000001))
def sha(x):return hashlib.sha256(x).hexdigest()
assert sha(a.exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
rows={x['id']:x for x in json.loads((a.delivery/'SELECTED-INDEX.json').read_bytes())};out=a.delivery/'selected-raw';out.mkdir(exist_ok=True);summary=[]
with a.lock.open('a') as lock:
 fcntl.flock(lock,fcntl.LOCK_EX)
 for k in ['H096-doubling','H100-nested-loop','H079-analysis','R312784']:
  raw=(a.delivery/'selected-docs'/(k+'.json')).read_bytes();assert sha(raw)==rows[k]['input_sha256'];d=json.loads(raw)
  with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
   try:status=subprocess.run([str(a.exe.resolve()),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=2,check=False).returncode
   except subprocess.TimeoutExpired:status=None
   f.seek(0);e.seek(0);body=f.read(8000001);err=e.read(8000001)
  x=rows[k]['native_actual'];match=status==x['exit']==0 and sha(body)==x['sha256'] and sha(err)==x['stderr_sha256']
  kept=len(body)<=250*1024 and len(err)<=250*1024
  if kept:(out/(k+'.jsonl')).write_bytes(body)
  summary.append(dict(id=k,exit=status,bytes=len(body),sha256=sha(body),stderr_sha256=sha(err),matches_original=match,raw_kept=kept))
print(json.dumps(summary,indent=2))
