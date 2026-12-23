import sys,pathlib,json,gzip,base64,hashlib
d=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]);out.mkdir(exist_ok=False)
sha=lambda b:hashlib.sha256(b).hexdigest()
for m in json.loads((d/'LEDGER-ARCHIVES.json').read_text()):
 pieces=[]
 for x in m['parts']:
  b=(d/x['path']).read_bytes();assert sha(b)==x['sha256'] and len(b)==x['bytes'];pieces.append(b)
 z=base64.b64decode(b''.join(pieces));assert sha(z)==m['gzip_sha256']
 raw=gzip.decompress(z);assert sha(raw)==m['sha256'] and len(raw)==m['bytes']
 (out/m['path']).write_bytes(raw)
