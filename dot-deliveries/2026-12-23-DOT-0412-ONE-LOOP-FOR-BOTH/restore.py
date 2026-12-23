import base64,gzip,hashlib,json,sys
from pathlib import Path
p=Path(__file__).parent;out=Path(sys.argv[1])
for r in json.loads((p/'ARCHIVE.json').read_text()):
 parts=[]
 for c in r['chunks']:
  b=(p/c['path']).read_bytes();assert len(b)==c['bytes'] and hashlib.sha256(b).hexdigest()==c['sha256'];parts.append(base64.b64decode(b))
 b=gzip.decompress(b''.join(parts));assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
 f=out/r['path'];f.parent.mkdir(parents=True,exist_ok=True);assert not f.exists();f.write_bytes(b)
