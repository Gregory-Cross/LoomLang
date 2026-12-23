"""Restore exact frozen guarded-plan bytes to an explicitly named scratch file."""
import sys,json,hashlib,base64,gzip
from pathlib import Path
D=Path(__file__).resolve().parent
a=json.load(open(D/'R1-SMALL-MUL-PLAN-ARCHIVE.json'));sha=lambda b:hashlib.sha256(b).hexdigest()
parts=[]
for x in a['parts']:
 b=(D/x['path']).read_bytes();assert len(b)==x['bytes'] and sha(b)==x['sha256']
 parts.append(base64.b64decode(b))
z=b''.join(parts);assert len(z)==a['gzip_bytes'] and sha(z)==a['gzip_sha256']
raw=gzip.decompress(z);assert len(raw)==a['raw_bytes'] and sha(raw)==a['raw_sha256']
print(len(raw),sha(raw))
if len(sys.argv)>1:
 p=Path(sys.argv[1]);assert not p.exists()
 p.write_bytes(raw)
