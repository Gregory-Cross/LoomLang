from pathlib import Path
import shutil,subprocess,sys,json,difflib
root=Path(sys.argv[1]);i=root/'inputs';stage=Path(sys.argv[2]);stage.mkdir(exist_ok=True,parents=True)
shutil.copytree(i/'reference/lean',stage/'reference/lean',dirs_exist_ok=True)
pp=i/'cloud-deliveries/2026-12-24-three-proofs-read'
names=[next((pp/'clean').glob(f'{n:02d}-*.patch')) for n in range(1,7)]+[next((pp/'series').glob(f'{n:02d}-*.patch')) for n in (2,3,4)]+[next((pp/'clean').glob(f'{n:02d}-*.patch')) for n in (10,11)]
pp2=i/'cloud-deliveries/2026-12-24-last-lines-four/series'
names+=list(sorted(pp2.glob('*.patch')))
pp3=i/'cloud-deliveries/2026-12-24-proofs-joined'
names+=list(sorted((pp3/'e3').glob('*.patch')))+list(sorted((pp3/'e4').glob('*.patch')))
def sections(f):
 return ['diff --git '+x for x in f.read_text().split('diff --git ')[1:] if x.startswith('a/reference/lean/')]
for f in names:
 parts=sections(f)
 if f.parent.name=="e3":
  skip=[x for x in parts if x.startswith("diff --git a/reference/lean/E3-shelf/checks/check.py ")]
  if skip: print(f.name,"E3 check.py unbound words preimage mismatch: section NOT APPLIED");parts=[x for x in parts if x not in skip]
 if not parts: continue
 r=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0'],cwd=stage,input=''.join(parts),text=True,capture_output=True)
 print(f.name,r.returncode, len(parts),r.stdout,r.stderr)
 if r.returncode:raise SystemExit('base patch refused')
