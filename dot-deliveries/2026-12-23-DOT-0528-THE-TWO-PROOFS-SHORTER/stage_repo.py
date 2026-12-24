from pathlib import Path
import shutil,hashlib,json,subprocess
q=Path('q0528');t=q/'work/stage';t.mkdir(exist_ok=True)
# source exact staged files only
for p in (q/'inputs').rglob('*'):
 if not p.is_file() or 'dot-deliveries' in p.parts:continue
 dest=t/p.relative_to(q/'inputs');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dest)
r=next((q/'inputs/dot-deliveries').glob('*0522*'))
m=json.loads((r/'PATCH-MANIFEST.json').read_text())
first=r/'0504-PELL.patch';assert hashlib.sha256(first.read_bytes()).hexdigest()==m['first']['sha256']
subprocess.run(['patch','-p1','--batch','-i',str(first.resolve())],cwd=t,check=True)
# A single working repo mutated between stages, snapshots only changed files.
