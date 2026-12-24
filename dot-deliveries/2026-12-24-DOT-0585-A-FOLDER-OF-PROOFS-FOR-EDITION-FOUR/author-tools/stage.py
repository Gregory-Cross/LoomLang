from pathlib import Path
import shutil,subprocess,re
q=Path('q0585');root=q/'stage';src=q/'inputs';lean=root/'reference/lean'
shutil.copytree(src/'reference/lean/E3',lean/'E3',dirs_exist_ok=True)
# Narrowly apply all bound Lean paths; other proposed repo changes are not needed by this proof build.
patchdir=src/'cloud-deliveries/2026-12-23-three-installs/p'
p2=src/'cloud-deliveries/2026-12-24-two-last-readings/a/package'
final=src/'cloud-deliveries/2026-12-24-edition-four-final/series'
patches=[next(patchdir.glob(n+'-*.patch')) for n in ['07','08']]+[next(p2.glob(n+'-*.patch')) for n in ['09','10','11','12','13','14']]+sorted(final.glob('*.patch'))
for p in patches:
 s=p.read_bytes();chunks=re.split(b'(?=^diff --git )',s,flags=re.M);keep=[c for c in chunks if c.startswith(b'diff --git a/reference/lean/')]
 if not keep:continue
 print(p.name,len(keep),flush=True)
 subprocess.run(['patch','-d',str(root),'-p1','--batch','--forward'],input=b''.join(keep),check=True)
