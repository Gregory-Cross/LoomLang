import pathlib,json,base64,gzip,hashlib,fcntl,collections
from capture64 import capture,sha
p=pathlib.Path('q0413');a=next((p/'inputs/dot-deliveries').glob('*0410*'))
z=gzip.decompress(base64.b64decode((a/'RESULTS.jsonl.000.gz.b64').read_text()));assert sha(z)=='2084f5c1f7b67a9a27bbdb0d86a8b3a2acfe21f45ae37eb44983b34bcabdc645'
prior={(r['name'],r['observer']):r for r in map(json.loads,z.splitlines())if r['model']=='blind'};assert len(prior)==640
with open('loom-workshop-r5/build.lock','a')as lk:
 fcntl.flock(lk,fcntl.LOCK_EX)
 for f in sorted((p/'trial').glob('*.json')):
  b=f.read_bytes();name=f.stem
  try:
   d=json.loads(b);key=d.get('fixture_key')or d['batch']+'/'+d['start']
  except (ValueError,KeyError,TypeError,AttributeError):key=name
  for o in ('ordinary','linked-exact'):
   e=prior[name,o];r,x,y=capture(p/'build/evaluator',[key,o,'program-stdin',str(len(b))],b,timeout=5)
   r.update(name=name,observer=o,input_sha256=sha(b),sealed_exit=e['sealed_exit'],sealed_sha256=e['sealed_sha256'],ending=e['ending'],same=(r['exit']==e['sealed_exit']and ((not x)if e['sealed_exit']==2 else sha(x)==e['sealed_sha256']) and not r['incomplete']))
   print(json.dumps(r,ensure_ascii=False),flush=True)
