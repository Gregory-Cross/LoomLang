from harness import *
from cases import *
ds=[pre('a4-pair','builtin'),pre('a3b-pair','builtin'),limit('funded-r1',1)]
ds[2]['pool'].pop('amount');ds[2]['program']['definitions']['d']['sites']['b']=['literal','one']
for d in ds:
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  b=written(d);c,img,offer,h=comp(b,'ordinary');a,o=command([str(img)],img.parent,offer,cap=30,ready=True);v=json.loads(o.splitlines()[-1])
  if v.get('kind')=='pre-entry':
   # report public reason field only, retain no raw report text.
   print(json.dumps(dict(name=d['start'],profile=d['context']['descriptors']['profile'],keys=list(v),cause=v.get('report',{}).get('cause'),reason=v.get('report',{}).get('reason'),edition=v.get('report',{}).get('edition'),report_keys=list(v.get('report',{})),stdout_sha256=a['sha256'])),flush=True)
  else:print(json.dumps(dict(name=d['start'],result=v.get('projection',{}).get('result'),stdout_sha256=a['sha256'])),flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
