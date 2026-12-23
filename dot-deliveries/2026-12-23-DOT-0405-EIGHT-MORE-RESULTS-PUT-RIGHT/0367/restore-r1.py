from pathlib import Path
import base64,gzip,hashlib,json,sys
D=Path(__file__).resolve().parent
sha=lambda x:hashlib.sha256(x).hexdigest()
for r in json.loads((D/'R1-ARCHIVE.json').read_text()):
 z=b''
 for c in r['parts']:
  b=(D/c['file']).read_bytes()
  assert len(b)==c['bytes'] and sha(b)==c['sha256']
  z+=base64.b64decode(b)
 assert sha(z)==r['gzip_sha256']
 b=gzip.decompress(z)
 assert len(b)==r['bytes'] and sha(b)==r['sha256']
 print(r['file'],len(b),sha(b))
 if '--write' in sys.argv:
  with open(D/r['file'],'xb') as f:f.write(b)
