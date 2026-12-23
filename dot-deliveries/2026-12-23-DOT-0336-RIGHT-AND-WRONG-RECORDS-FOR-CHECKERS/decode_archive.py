"""Decode exactly one named archive to stdout, verifying transport/original binding."""
from pathlib import Path
import json,hashlib,gzip,base64,sys
d=Path(__file__).resolve().parent
meta=json.loads((d/'ARCHIVE-INDEX.json').read_text())[sys.argv[1]]
z=[]
for c in meta['chunks']:
 b=(d/c['path']).read_bytes();assert len(b)==c['bytes'] and hashlib.sha256(b).hexdigest()==c['sha256']
 z.append(base64.b64decode(b))
z=b''.join(z);assert len(z)==meta['gzip_bytes'] and hashlib.sha256(z).hexdigest()==meta['gzip_sha256']
r=gzip.decompress(z);assert len(r)==meta['raw_bytes'] and hashlib.sha256(r).hexdigest()==meta['raw_sha256'] and r.count(b'\n')==meta['rows']
sys.stdout.buffer.write(r)
