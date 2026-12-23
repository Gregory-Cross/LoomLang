import pathlib,hashlib,json,base64,lzma,tarfile,io,resource,zlib,importlib.util
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
Q=pathlib.Path(__file__).resolve().parent.parent
A=next((Q/'inputs/dot-deliveries').glob('*0426*'));B=next((Q/'inputs/dot-deliveries').glob('*0447*'));m=json.loads((A/'SAMPLE-ARCHIVE.json').read_bytes())
spec=importlib.util.spec_from_file_location('prior_delta',B/'delta.py');d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
sha=lambda b:hashlib.sha256(b).hexdigest()
xz=base64.b64decode(b''.join((A/p['path']).read_bytes() for p in m['parts']));assert sha(xz)==m['xz_sha256']
tar=lzma.decompress(xz);assert sha(tar)==m['tar_sha256']
recurse={'pending_arguments','pending_primitives','pending_construction','pending_loops','fragments','private_projection_accesses','projection'}
def patch(a,b,sel):
 if not isinstance(a,dict):return d.diff(a,b)
 r=sorted(a.keys()-b.keys());u=[]
 for k in sorted(b):
  old=a.get(k,d.M)
  p=d.diff(old,b[k]) if sel and k in recurse else (None if old is not d.M and d.dump(old)==d.dump(b[k]) else ['v',b[k]])
  if p is not None:u.append([k,p])
 return ['o',r,u] if r or u else None
with tarfile.open(fileobj=io.BytesIO(tar)) as t,(Q/'delivery/SIMPLE.jsonl').open('w') as o:
 for r in m['members']:
  if not r['key'].startswith('larger-'):continue
  b=t.extractfile(r['path']).read();assert sha(b)==r['sha256']
  rr=dict(key=r['key'],position=r['position'],raw=len(b))
  for sel in [False,True]:
   a=d.M;previous=d.M;z=[]
   for i,l in enumerate(b.splitlines(keepends=True),1):
    x=d.load(l);p=patch(a,x,sel);frame=d.dump(['D1',i,i-1,p]);previous=d.apply(previous,p);assert d.dump(previous)==l
    z.append(frame);a=x
   short=b''.join(z);c=zlib.compressobj(6,zlib.DEFLATED,31);rr['selective' if sel else 'shallow']={'bytes':len(short),'gzip':len(c.compress(short)+c.flush()),'exact':True}
  o.write(json.dumps(rr)+'\n')
