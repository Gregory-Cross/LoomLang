from pathlib import Path
import shutil,subprocess,re
q=Path(__file__).resolve().parent;t=q/'stage';t.mkdir(exist_ok=False)
for n in ['reference/lean/E3','examples']:
 shutil.copytree(q/'inputs'/n,t/n)
p=q/'inputs/cloud-deliveries/2026-12-24-three-proofs-read'
patches=[next((p/'clean').glob(f'{n:02d}-*.patch')) for n in range(1,7)]+[next((p/'series').glob(f'{n:02d}-*.patch')) for n in range(2,5)]+[next((p/'clean').glob(f'{n:02d}-*.patch')) for n in [10,11]]
for f in patches:
 chunks=re.split(r'(?m)(?=^diff --git )',f.read_text())
 hits=[c for c in chunks if c.startswith('diff --git ') and c.splitlines()[0].split()[2][2:].startswith('reference/lean/')]
 if hits:
  r=subprocess.run(['patch','--fuzz=0','-p1','--batch','--forward'],cwd=t,input=''.join(hits),text=True,capture_output=True)
  print(f.name,len(hits),r.returncode)
  if r.returncode:print(r.stdout,r.stderr);raise SystemExit(1)
