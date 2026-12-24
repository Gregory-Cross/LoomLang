import sys,shutil,subprocess
from pathlib import Path
i=Path(sys.argv[1]);stage=Path(sys.argv[2]);shutil.copytree(i/'reference/lean',stage/'reference/lean',dirs_exist_ok=True)
p=i/'cloud-deliveries/2026-12-24-three-proofs-read'
names=[next((p/'clean').glob(f'{n:02}-*.patch')) for n in range(1,7)]+[next((p/'series').glob(f'{n:02}-*.patch')) for n in (2,3,4)]+[next((p/'clean').glob(f'{n:02}-*.patch')) for n in (10,11)]
names+=sorted((i/'cloud-deliveries/2026-12-24-last-lines-four/series').glob('*.patch'))
for f in names:
 parts=['diff --git '+x for x in f.read_text().split('diff --git ')[1:] if x.startswith('a/reference/lean/')]
 if not parts:print(f.name,'no Lean sections');continue
 r=subprocess.run(['patch','-p1','--batch','--forward'],cwd=stage,input=''.join(parts),text=True,capture_output=True)
 print(f.name,r.returncode,len(parts))
 if r.returncode:print(r.stdout[-500:],r.stderr[-500:]);raise SystemExit(1)
