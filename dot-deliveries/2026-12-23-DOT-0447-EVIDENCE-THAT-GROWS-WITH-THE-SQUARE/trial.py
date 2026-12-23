"""Exact bounded archive roundtrip; inputs only the named card tree."""
import base64,gzip,io,tarfile,pathlib,json,hashlib,time,resource,sys,collections
from delta import D1,P1,dump,load
root=pathlib.Path(sys.argv[1]);out=root/'delivery'
def sha(b):return hashlib.sha256(b).hexdigest()
a=json.loads((root/'public-inputs.json').read_text())
for r in a['files']:
 b=(root/'inputs'/r['path']).read_bytes();assert sha(b)==r['sha256'] and len(b)==r['bytes']
print('bound inputs',len(a['files']),flush=True)
p=next((root/'inputs/dot-deliveries').glob('*0411*'))
z={}
def add(name,b,kind):
 h=sha(b)
 if h in z:z[h][2].append(name)
 else:z[h]=[b,kind,[name]]
for r in json.loads((p/'ARCHIVE.json').read_text()):
 b=base64.b64decode(''.join((p/k).read_text().strip() for k in r['chunks']),validate=True)
 assert sha(b)==r['gzip_sha256'];b=gzip.decompress(b);assert sha(b)==r['raw_sha256']
 with tarfile.open(fileobj=io.BytesIO(b)) as t:
  for f in r['files']:
   name=f['path'];assert pathlib.Path(name).name==name;m=t.getmember(name);assert m.isfile();b=t.extractfile(m).read()
   assert sha(b)==f['sha256'] and len(b)==f['bytes']
   if name.endswith('.jsonl'):add('0411/'+name,b,'historical-actual')
p=next((root/'inputs/dot-deliveries').glob('*0302*'))
for f in sorted((p/'evaluator').glob('G28-*.jsonl')):add('0302/'+f.name,f.read_bytes(),'historical-actual')
p=next((root/'inputs/dot-deliveries').glob('*0442*'))
for f in sorted(p.glob('BLIND-EXAMPLE-*.jsonl')):add('0442/'+f.name,f.read_bytes(),'model-control')
ten=set(sorted((h for h in z if z[h][1]=='historical-actual'),key=lambda h:(-len(z[h][0]),h))[:10])
print('raw streams',len(z),'ten largest',len(ten),flush=True)
# 6 synthetic frame-prefix streams; scalar terminal; no semantic claim.
for j in (8,16,32,64,128,256):
 rows=[dict(kind='synthetic-frame',i=i,pending_construction=[dict(site='d.t',completed=[dict(position=k+1,reference=['formed',k+1]) for k in range(i)],contribution_reads=[dict(position=k+1,contribution=1) for k in range(i)])],start_context={'scope':'synthetic','grant':{'W':3*j+3,'C':j+1}})for i in range(j)]
 rows.append({'kind':'synthetic-projection','result':0})
 add('synthetic/'+str(j),b''.join(map(dump,rows)),'synthetic')
def summarize(o):
 return collections.Counter({k:len(dump(v))-1 for k,v in o.items()})
with (out/'RESULTS.jsonl').open('w') as f:
 for h,(b,kind,names) in z.items():
  raw=b.splitlines(keepends=True);objs=list(map(load,raw));res={'names':names,'kind':kind,'sha256':h,'old_bytes':len(b),'lines':len(raw),'large':h in ten}
  # Repeated exact top-level value bytes in previous adjacent object; and total field bytes, not overlap of nested estimates.
  tot=collections.Counter();equal=collections.Counter();prev={}
  for obj in objs:
   tot.update(summarize(obj))
   for k,v in obj.items():
    if k in prev and dump(prev[k])==dump(v):equal[k]+=len(dump(v))-1
   prev=obj
  res['value_bytes']=dict(tot);res['adjacent_equal_bytes']=dict(equal)
  for C in (D1,P1):
   enc=C();t=time.perf_counter_ns();encoded=[dump(enc.line(x)) for x in objs];te=time.perf_counter_ns()-t
   dec=C();t=time.perf_counter_ns();got=b''.join(dump(dec.read(load(x))) for x in encoded);td=time.perf_counter_ns()-t
   assert got==b
   res[C.__name__]={'bytes':sum(map(len,encoded)),'encode_ns':te,'decode_ns':td,'sha256':sha(b''.join(encoded)),'roundtrip':True,'nodes':len(enc.nodes) if isinstance(enc,P1) else None}
   if '0442/' in names[0] and 'original' in names[0] and isinstance(enc,D1):
    (out/'READER-THREE.jsonl').write_bytes(b''.join(encoded[i] for i in (1,3,5)))
  f.write(json.dumps(res,sort_keys=True)+'\n');f.flush()
print('roundtrips completed',len(z),'maxrss KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
# Faults, noncanonical proper paths and invalid framing. Physical completion external.
x={'kind':'event','array':[1,2],'flag':True};y={'kind':'event','array':[1,2,3],'flag':1}
for C in D1,P1:
 e=C();a=e.line(x);b=e.line(y);d=C();assert dump(d.read(a))==dump(x) and dump(d.read(b))==dump(y)
 for bad in (b[:1]+[9]+b[2:],b[:2]+[0]+b[3:]):
  d=C();d.read(a)
  try:d.read(bad)
  except (ValueError,KeyError,TypeError,IndexError):pass
  else:raise AssertionError('bad accepted')
print('four order/predecessor controls refused; boolean/int changes exact',flush=True)
