"""Copy intact files and reassemble exact line shards into a separate directory."""
from pathlib import Path
import hashlib,json,sys,shutil
root=Path(__file__).resolve().parent;out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
m=json.loads((root/'RECONSTRUCTION.json').read_text())['files'];parts={p['path'] for r in m for p in r['parts']}
def verify(b,r):assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
for p in root.rglob('*'):
 if p.is_file() and str(p.relative_to(root)) not in parts:
  q=out/p.relative_to(root);q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
for r in m:
 b=b''
 for p in r['parts']:
  t=(root/p['path']).read_bytes();verify(t,p);b+=t
 verify(b,r);q=out/r['path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);print(r['path'],r['bytes'],r['sha256'])
