"""Reconstruct only named Lean source/README and bound example source subset.
No Git writes; patch is applied to independent copies only. Full unrelated patch
installation intentionally outside this reconstruction.
"""
from pathlib import Path
import shutil,subprocess,re
q=Path(__file__).resolve().parent
stage=q/'stage'; assert not stage.exists()
# only exact bound E3 files and 09,10,12 examples
for path in ('reference/lean/E3','examples'):
    shutil.copytree(q/'inputs'/path,stage/path)
paths=[]
p=q/'inputs/cloud-deliveries/2026-12-23-three-installs/p'
for n in ('01','02','03','05','06','07','08','09','10','11','12'):
    paths += sorted(p.glob(n+'-*.patch'))
p=q/'inputs/cloud-deliveries/2026-12-24-two-last-readings/a/package'
for n in ('09','10','11','12','13','14'):
    paths += sorted(p.glob(n+'-*.patch'))
for f in paths:
    chunks=re.split(r'(?m)(?=^diff --git )',f.read_text())
    selected=[]
    for c in chunks:
        if not c.startswith('diff --git'):continue
        a=c.splitlines()[0].split()[2][2:]
        if a.startswith('reference/lean/E3/') or a.startswith('reference/lean/E3-shelf/') or a.startswith('examples/12-irreducible-polynomial/'):
            selected.append(c)
    if selected:
        cp=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0'],cwd=stage,input=''.join(selected),text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        print(f.name,cp.returncode, len(selected))
        if cp.returncode:print(cp.stdout);raise SystemExit(1)
# bound Meaning/Reading source identity
for n in ('Meaning','Reading'):
    assert (stage/'reference/lean/E3-shelf/Shelf'/f'{n}.lean').read_bytes()==(q/'work/Shelf'/f'{n}.lean').read_bytes()
