import sys,json,hashlib,fcntl
from pathlib import Path
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p.parent));import replay
replay.CAP=16*1024*1024
exe,lock=sys.argv[1:];exe=Path(exe).resolve();assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
for r in json.loads((p/'RAW-HASHES.json').read_text())['streams']:
 raw=(p/'starts'/('blind-'+r['case']+'.json')).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['input_sha256'];d=json.loads(raw)
 with open(lock,'r+b')as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  try:a=replay.capture(exe,raw,d)
  finally:fcntl.flock(lk,fcntl.LOCK_UN)
 assert a['exit']==0 and not a['incomplete'] and a['stderr_bytes']==0 and a['stdout_sha256']==r['stdout_sha256'] and a['projection']['result']==r['result'],a
 print(r['case'],a['projection']['result'],a['stdout_sha256'])
