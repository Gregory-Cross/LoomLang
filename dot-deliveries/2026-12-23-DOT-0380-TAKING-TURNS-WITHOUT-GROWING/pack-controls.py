"""Lossless exact small raw captures bundle, per-file SHA and lengths."""
from pathlib import Path
import hashlib,json,lzma,base64,sys
P=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
if sys.argv[1]=='store':
 fs=sorted([f for f in P.iterdir() if f.is_file() and ((f.name.startswith(('control-','linked-')) and f.suffix in ('.stdout','.stderr')) or (f.name.startswith('smoke-') and f.suffix in ('.jsonl','.stderr')))])
 records=[]
 for f in fs:
  b=f.read_bytes();records.append(dict(path=f.name,sha256=sha(b),bytes=len(b),data=base64.b64encode(b).decode()))
 raw=json.dumps(records,separators=(',',':')).encode();packed=base64.b64encode(lzma.compress(raw,preset=6));assert len(packed)<120000
 q=P/'RAW-CONTROLS.xz.b64';q.write_bytes(packed+b'\n');restored=json.loads(lzma.decompress(base64.b64decode(q.read_bytes().strip(),validate=True)))
 for f,r in zip(fs,restored):
  b=base64.b64decode(r['data']);assert b==f.read_bytes() and sha(b)==r['sha256'];f.unlink()
 (P/'RAW-CONTROLS.json').write_text(json.dumps({'codec':'xz-base64 records containing original base64','raw_manifest':[dict(path=r['path'],sha256=r['sha256'],bytes=r['bytes']) for r in records]},indent=2)+'\n');print('packed',len(records),'raw bytes',sum(r['bytes'] for r in records),'payload',len(packed))
else:
 q=Path(sys.argv[2]);q.mkdir(exist_ok=True,parents=True)
 rows=json.loads(lzma.decompress(base64.b64decode((P/'RAW-CONTROLS.xz.b64').read_bytes().strip(),validate=True)))
 for r in rows:
  b=base64.b64decode(r['data']);assert len(b)==r['bytes'] and sha(b)==r['sha256'];f=q/r['path'];assert not f.exists();f.write_bytes(b)
