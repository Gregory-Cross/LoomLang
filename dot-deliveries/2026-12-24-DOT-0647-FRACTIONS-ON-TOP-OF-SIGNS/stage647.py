import sys
from pathlib import Path
import shutil,subprocess,hashlib,json
root=Path(sys.argv[2]) if len(sys.argv)>2 else Path('q0647');i=root/'inputs';stage=Path(sys.argv[1])
shutil.copytree(i/'reference/lean',stage/'reference/lean',dirs_exist_ok=True)
pp=i/'cloud-deliveries/2026-12-24-three-proofs-read'
names=[next((pp/'clean').glob(f'{n:02d}-*.patch')) for n in range(1,7)]+[next((pp/'series').glob(f'{n:02d}-*.patch')) for n in (2,3,4)]+[next((pp/'clean').glob(f'{n:02d}-*.patch')) for n in (10,11)]
pp2=i/'cloud-deliveries/2026-12-24-last-lines-four/series'
names+=list(sorted(pp2.glob('*.patch')))
for f in names:
 text=f.read_text();parts=['diff --git '+x for x in text.split('diff --git ')[1:] if x.startswith('a/reference/lean/')]
 if not parts:
  print(f.name,'no Lean-file sections (not applying non-Lean patches in proof stage)');continue
 patch=''.join(parts)
 # Patch application uses immutable exact copy, no repository metadata.
 r=subprocess.run(['patch','-p1','--batch','--forward'],cwd=stage,input=patch,text=True,capture_output=True)
 print(f.name,r.returncode,len(parts),r.stdout[-350:],r.stderr[-300:])
 if r.returncode:raise SystemExit('patch refused')
# Derive a fresh E4 version of the exact way-A E3 value/reading helper.
for name in ['Meaning.lean','Reading.lean']:
 src=stage/'reference/lean/E3-shelf/Shelf'/name
 dest=stage/'reference/lean/E4-shelf/Shelf4'/name
 dest.parent.mkdir(parents=True,exist_ok=True)
 text=src.read_text().replace('LoomE3','LoomE4').replace('Shelf.Meaning','Shelf4.Meaning')
 dest.write_text(text)
print('done',len(list(stage.rglob('*.lean'))))
