import gzip,json,io,sys,resource,collections,importlib
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
from reader import Reader
counts=collections.Counter()
with gzip.open(sys.argv[1],'rt') as f:
 for x in f:
  n,o,text=json.loads(x);result=Reader().run(io.BytesIO(text.encode()));counts[result['status']]+=1
  if not result['status'].startswith('PASS'):print(n,o,result['status'],result['lines'])
print(dict(counts))
