"""Verify every archived ledger and write decoded bytes only in a fresh chosen directory."""
import pathlib,json,hashlib,gzip,base64,sys
d=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]);out.mkdir()
def sha(a):return hashlib.sha256(a).hexdigest()
for x in json.loads((d/'ARCHIVES.json').read_text()):
 if 'parts'not in x:continue
 chunks=[]
 for p in x['parts']:
  b=(d/p['path']).read_bytes()
  assert len(b)==p['bytes'] and sha(b)==p['sha256']
  chunks.append(b)
 raw=gzip.decompress(base64.b64decode(b''.join(chunks)))
 assert len(raw)==x['bytes'] and sha(raw)==x['sha256']
 (out/x['raw_name']).write_bytes(raw)
print('all archive ledgers verified')
