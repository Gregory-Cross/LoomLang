import importlib.util,sys,gzip,json,io,time,resource,collections
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def mod(p):
 s=importlib.util.spec_from_file_location('test_reader',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
rows=[]
with gzip.open(sys.argv[1],'rt') as f:
 for line in f:
  if len(rows)==30:break
  rows.append(json.loads(line)[2].encode())
for path in sys.argv[2:]:
 m=mod(path);t=time.monotonic();counts=collections.Counter();n=0
 for _ in range(40):
  for raw in rows:
   r=m.Reader().run(io.BytesIO(raw));counts[r['status']]+=1;n+=r['lines']
 print(path.rsplit('/',1)[-1],n,dict(counts),time.monotonic()-t)
