from pathlib import Path
import subprocess,tempfile,hashlib,json
d=Path(__file__).resolve().parent
parts=(d/'R1-PEER-CORRECTIONS.patch').read_text().split('--- ')[1:]
results=[]
with tempfile.TemporaryDirectory(dir='/tmp') as t:
 for part in parts:
  name=part.splitlines()[0].rsplit('/',1)[1]
  f=Path(t)/name
  f.write_bytes((d/'prior-text'/name).read_bytes())
  r=subprocess.run(['patch',str(f)],input=('--- '+part).encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  assert r.returncode==0,r.stderr
  same=f.read_bytes()==(d/name).read_bytes()
  assert same,name
  results.append({'file':name,'peer_patch_exact_postimage':True,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
print(json.dumps(results,indent=2))
