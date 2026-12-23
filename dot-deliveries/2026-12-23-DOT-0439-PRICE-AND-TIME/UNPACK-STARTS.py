from pathlib import Path
import gzip,json,base64,hashlib
d=Path(__file__).resolve().parent
for name,b,h in json.loads(gzip.decompress(base64.b64decode(''.join(p.read_text().strip() for p in sorted(d.glob('STARTS-*.gzip.b64')))))):
 p=d/name; raw=base64.b64decode(b)
 assert hashlib.sha256(raw).hexdigest()==h
 p.parent.mkdir(exist_ok=True)
 p.write_bytes(raw)
print('unpacked and SHA-verified starts')
