from pathlib import Path
import sys,json,hashlib
D=Path(__file__).resolve().parent; I=Path(sys.argv[1]); manifest=json.loads((D/'INPUT_BINDINGS.json').read_text()); count=0
for f in manifest['shards']:
 p=D/f['path']; b=p.read_bytes(); assert hashlib.sha256(b).hexdigest()==f['sha256'];assert len(b)==f['bytes']
 for x in json.loads(b):
  p=I/x['path'];r=p.read_bytes(); assert hashlib.sha256(r).hexdigest()==x['sha256'],x['path'];assert len(r)==x['bytes'];count+=1
assert count==manifest['direct']+manifest['expanded'];print(count,'input bindings verified')
