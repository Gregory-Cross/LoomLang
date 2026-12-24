from pathlib import Path
import sys,json,hashlib
D=Path(__file__).resolve().parent;I=Path(sys.argv[1]);m=json.loads((D/'INPUT_BINDINGS.json').read_text());n=0;direct=[]
for f in m['shards']:
 p=D/f['path'];b=p.read_bytes();assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256']
 for x in json.loads(b):
  r=(I/x['path']).read_bytes();assert len(r)==x['bytes'] and hashlib.sha256(r).hexdigest()==x['sha256'],x['path'];n+=1
  if 'via' not in x:direct.append(x)
assert n==m['direct']+m['expanded'];assert len(direct)==m['direct'];print(n,'bound SHA256 input rows verified')
if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(dict(number=m['number'],pin=m['base'],files=direct),indent=2)+'\n')
