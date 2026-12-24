from pathlib import Path
import re,subprocess
p=Path('q0572'); root=p/'stage/reference/lean/E4'; done=set()
def visit(m):
 if m in done:return
 f=root/(m.replace('.','/')+'.lean')
 for row in f.read_text().splitlines():
  if row.startswith('import '):
   for n in row.split()[1:]:
    if (root/(n.replace('.','/')+'.lean')).exists():visit(n)
 out=p/'olean'/(m.replace('.','/')+'.olean');out.parent.mkdir(parents=True,exist_ok=True)
 print(m,flush=True)
 subprocess.run(['bash',str(p/'work/lean.sh'),'-o',str(out),str(f)],check=True)
 done.add(m)
visit('LoomE4.Rules')
