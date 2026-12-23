"""Reconstruct exact large UTF-8 sources/logs from adjacent text shards; verify every hash."""
import hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
def verify(data,record):
 assert len(data)==record['bytes'] and hashlib.sha256(data).hexdigest()==record['sha256'],record['path']
for rec in json.loads((root/'RECONSTRUCTION.json').read_text())['files']:
 data=b''
 for part in rec['parts']:
  b=(root/part['path']).read_bytes();verify(b,part);data+=b
 verify(data,rec);(out/rec['path']).write_bytes(data)
 print(rec['path'],rec['bytes'],rec['sha256'])
