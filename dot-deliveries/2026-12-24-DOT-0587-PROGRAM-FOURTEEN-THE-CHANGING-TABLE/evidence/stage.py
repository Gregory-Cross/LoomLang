from pathlib import Path
import shutil,subprocess,re
q=Path(__file__).resolve().parent;t=q/'stage';t.mkdir(exist_ok=False)
for n in ['reference/lean/E3','examples']:
 shutil.copytree(q/'inputs'/n,t/n,copy_function=shutil.copyfile)
p=q/'inputs/cloud-deliveries/2026-12-24-three-proofs-read'
paths=[next((p/'clean').glob(f'{n:02d}-*.patch')) for n in range(1,7)]+[next((p/'series').glob(f'{n:02d}-*.patch')) for n in range(2,5)]+[next((p/'clean').glob(f'{n:02d}-*.patch')) for n in [10,11]]
for f in paths:
 parts=re.split(r'(?m)(?=^diff --git )',f.read_text())
 selected=[c for c in parts if c.startswith('diff --git ') and c.splitlines()[0].split()[2][2:].startswith('reference/lean/')]
 if selected:
  r=subprocess.run(['patch','--fuzz=0','-p1','--batch','--forward'],cwd=t,input=''.join(selected),text=True,capture_output=True)
  print(f.name,len(selected),r.returncode,flush=True)
  if r.returncode:print(r.stdout,r.stderr);raise SystemExit(1)
