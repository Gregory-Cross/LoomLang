import pathlib,hashlib,json,base64,lzma,tarfile,io,resource,zlib
from codec import Codec,splice,unsplice
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
Q=pathlib.Path(__file__).resolve().parent.parent
A=next((Q/'inputs/dot-deliveries').glob('*0426*'));m=json.loads((A/'SAMPLE-ARCHIVE.json').read_bytes())
sha=lambda x:hashlib.sha256(x).hexdigest()
ps=[]
for p in m['parts']:
 b=(A/p['path']).read_bytes();assert len(b)==p['bytes'] and sha(b)==p['sha256'];ps.append(b)
xz=base64.b64decode(b''.join(ps));assert len(xz)==m['xz_bytes'] and sha(xz)==m['xz_sha256']
tar=lzma.decompress(xz);assert len(tar)==m['tar_bytes'] and sha(tar)==m['tar_sha256']
with tarfile.open(fileobj=io.BytesIO(tar)) as t, (Q/'delivery/ARCHIVE-SAMPLES.jsonl').open('w') as o:
 for r in m['members']:
  if not r['key'].startswith('larger-'):continue
  b=t.extractfile(r['path']).read();assert sha(b)==r['sha256'] and len(b)==r['bytes']
  e=Codec();d=Codec();se=Codec(False);sd=Codec(False);a=b'';short=[];shallow=[];sp=[];lines=b.splitlines(keepends=True)
  for i,x in enumerate(lines,1):
   y=e.line(x);v=se.line(x);w=splice(a,x,i);assert d.read(y)==sd.read(v)==unsplice(a,w,i)==x
   short.append(y);shallow.append(v);sp.append(w);a=x
  def meter(x):
   c=zlib.compressobj(6,zlib.DEFLATED,31);return {'bytes':len(x),'gzip':len(c.compress(x)+c.flush()),'sha256':sha(x)}
  o.write(json.dumps(dict(key=r['key'],position=r['position'],lines=len(lines),raw=meter(b),D1=meter(b''.join(short)),shallow=meter(b''.join(shallow)),splice=meter(b''.join(sp))))+'\n')
