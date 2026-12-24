from pathlib import Path
import shutil,subprocess,re
q=Path(__file__).resolve().parent;s=q/'inputs';t=q/'stage-narrow';t.mkdir(exist_ok=False)
for n in ['reference/lean/E3','reference/ocaml','compiler/m2/editions','examples']:
 if (s/n).exists():shutil.copytree(s/n,t/n)
p=s/'cloud-deliveries/2026-12-24-three-proofs-read'
ps=[next((p/'clean').glob(f'{n:02d}-*.patch')) for n in range(1,7)]+[next((p/'series').glob(f'{n:02d}-*.patch')) for n in range(2,5)]+[next((p/'clean').glob(f'{n:02d}-*.patch')) for n in [10,11]]
ps+=sorted((s/'cloud-deliveries/2026-12-24-last-lines-four/series').glob('*.patch'))
for p in ps:
 parts=re.split(r'(?m)(?=^diff --git )',p.read_text())
 selected=[]
 for c in parts:
  if not c.startswith('diff --git '):continue
  path=c.splitlines()[0].split()[2][2:]
  if path.startswith(('reference/lean/','reference/ocaml/','compiler/m2/editions/E4/descriptor.json')):selected.append(c)
 if selected:
  r=subprocess.run(['patch','--fuzz=0','-p1','--batch','--forward'],cwd=t,input=''.join(selected),text=True,capture_output=True)
  print(p.name,len(selected),r.returncode,flush=True)
  if r.returncode:print(r.stdout,r.stderr);raise SystemExit(1)
folder=next((s/'dot-deliveries').glob('*0585*'))/'folder'
shutil.copytree(folder,t/'reference/lean/E4-shelf')
