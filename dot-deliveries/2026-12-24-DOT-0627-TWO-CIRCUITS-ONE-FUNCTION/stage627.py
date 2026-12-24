from pathlib import Path
import sys,shutil,subprocess
i=Path(sys.argv[1]); stage=Path(sys.argv[2]); shutil.copytree(i/'reference/lean',stage/'reference/lean',dirs_exist_ok=True)
p=i/'cloud-deliveries/2026-12-24-three-proofs-read'
names=[next((p/'clean').glob(f'{n:02}-*.patch')) for n in range(1,7)]+[next((p/'series').glob(f'{n:02}-*.patch')) for n in (2,3,4)]+[next((p/'clean').glob(f'{n:02}-*.patch')) for n in (10,11)]
names+=sorted((i/'cloud-deliveries/2026-12-24-last-lines-four/series').glob('*.patch'))
def apply(f,parts):
 if not parts:print(f.name,'no selected sections');return
 r=subprocess.run(['patch','-p1','--batch','--forward'],cwd=stage,input=''.join(parts),text=True,capture_output=True)
 print(f.name,r.returncode,len(parts))
 if r.returncode:print(r.stdout[-600:],r.stderr[-600:]);raise SystemExit(1)
for f in names:apply(f,['diff --git '+x for x in f.read_text().split('diff --git ')[1:] if x.startswith('a/reference/lean/')])
f=i/'cloud-deliveries/2026-12-24-one-shelf/series/05-proofs-18.patch'
apply(f,['diff --git '+x for x in f.read_text().split('diff --git ')[1:] if x.startswith('a/reference/lean/E4-shelf/Shelf4/Network/') and 'new file mode'in x[:400]])
for name in ['Meaning.lean','Reading.lean']:
 src=stage/'reference/lean/E3-shelf/Shelf'/name;dst=stage/'reference/lean/E4-shelf/Shelf4'/name;dst.parent.mkdir(parents=True,exist_ok=True)
 dst.write_text(src.read_text().replace('LoomE3','LoomE4').replace('Shelf.Meaning','Shelf4.Meaning'))
