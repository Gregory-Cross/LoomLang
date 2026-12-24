from pathlib import Path
import shutil,subprocess,sys
i=Path('q0626/inputs');t=Path(sys.argv[1])
shutil.copytree(i/'reference/ocaml',t/'reference/ocaml',dirs_exist_ok=False)
f=i/'cloud-deliveries/2026-12-24-last-lines-four/series/1-evaluator.patch'
patch=''.join('diff --git '+x for x in f.read_text().split('diff --git ')[1:] if x.startswith('a/reference/ocaml/'))
r=subprocess.run(['patch','-p1','--batch','--fuzz=0'],cwd=t,input=patch,text=True,capture_output=True)
print(r.stdout+r.stderr);assert r.returncode==0
