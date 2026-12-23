"""Decode all delivered raw streams under explicit SHA/length verification."""
import sys,pathlib,json,base64,hashlib,lzma,io
D=pathlib.Path(sys.argv[1]);O=pathlib.Path(sys.argv[2]);O.mkdir(exist_ok=True)
for a in json.loads((D/'ARCHIVES.json').read_text()):
 z=base64.b64decode(''.join((D/x).read_text() for x in a['parts']))
 assert len(z)==a['xz_bytes'] and hashlib.sha256(z).hexdigest()==a['xz_sha256']
 n=0;h=hashlib.sha256()
 with lzma.LZMAFile(io.BytesIO(z),'rb') as f,(O/(a['kind']+'.data')).open('wb') as g:
  for b in iter(lambda:f.read(1<<20),b''):n+=len(b);h.update(b);g.write(b)
 assert n==a['raw_bytes'] and h.hexdigest()==a['raw_sha256']
m=json.loads((D/'FROZEN-PLAN.json').read_text());b=base64.b64decode(''.join((D/x).read_text() for x in m['parts']))
assert hashlib.sha256(b).hexdigest()==m['sha256'];(O/'frozen-plan.xz').write_bytes(b)
