"""Pack exact generated public starts into a text-friendly archive, inverse checked.
Invoke --unpack before using run.py or the reader counter on a downloaded packet.
"""
import pathlib,json,gzip,base64,hashlib,sys
D=pathlib.Path(__file__).resolve().parent
A=D/'GENERATED.gz.b64'
M=D/'ARCHIVE-BINDINGS.json'
def h(b):return hashlib.sha256(b).hexdigest()
if '--unpack' in sys.argv:
 obj=json.loads(M.read_text());coded=A.read_bytes();assert h(coded)==obj['base64_sha256']
 raw=gzip.decompress(base64.b64decode(coded));assert h(raw)==obj['raw_sha256']
 entries=json.loads(raw);assert set(entries)==set(x['path']for x in obj['files'])
 G=D/'generated';G.mkdir(exist_ok=True)
 for rec in obj['files']:
  p=rec['path'];assert pathlib.PurePosixPath(p).name==p and p.endswith('.json')
  b=base64.b64decode(entries[p]);assert h(b)==rec['sha256'] and len(b)==rec['bytes']
  (G/p).write_bytes(b)
 print('verified unpack',len(entries))
else:
 G=D/'generated';entries={x.name:base64.b64encode(x.read_bytes()).decode() for x in sorted(G.glob('*.json'))}
 rows=[dict(path=p,sha256=h(base64.b64decode(s)),bytes=len(base64.b64decode(s)))for p,s in entries.items()]
 raw=(json.dumps(entries,sort_keys=True,separators=(',',':'))+'\n').encode()
 coded=base64.b64encode(gzip.compress(raw,compresslevel=9,mtime=0))+b'\n'
 assert gzip.decompress(base64.b64decode(coded))==raw
 A.write_bytes(coded);M.write_text(json.dumps(dict(raw_sha256=h(raw),base64_sha256=h(coded),files=rows),indent=2)+'\n')
 for rec in rows:
  assert h((G/rec['path']).read_bytes())==rec['sha256']
 print('verified pack',len(entries),len(raw),'->',len(coded))
