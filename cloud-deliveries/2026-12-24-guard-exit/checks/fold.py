"""fold.py REPO FINAL MENDED SEAL.py OUT : the series again with each mend in the patch where its file belongs. REPO has FINAL, eight commits, and MENDED, one commit on top.
Writes OUT/mend/N-name.patch (against FINAL) and OUT/series/N-name.patch with SHA256SUMS, and prints the names of the five folders after each patch. The last tree must be MENDED's."""
import subprocess,sys,tempfile,hashlib,shutil
from pathlib import Path
R,F,M,SEAL,out=sys.argv[1:]; out=Path(out); shutil.rmtree(out/"series",ignore_errors=True); shutil.rmtree(out/"mend",ignore_errors=True); (out/"series").mkdir(parents=True); (out/"mend").mkdir()
N="1-evaluator 2-edition 3-compiler 4-judges 5-last-place 6-design 7-lean 8-old-gaps".split()
def git(*a,at=R):
    r=subprocess.run(["git","-C",str(at),*a],capture_output=True); assert not r.returncode,(a,r.stderr.decode()[-400:]); return r.stdout
def where(f): return 7 if f.startswith("reference/lean") else 2 if "/editions/E4/" in f else 3 if "/runtime/" in f else 5 if "a1_hand" in f else 4 if any(x in f for x in ("broken_off","a1_compare","a4_ends")) else None
changed=git("diff","--name-only",F,M).decode().split(); assert all(where(f) for f in changed),changed
for i in range(1,9):
    own=[f for f in changed if where(f)==i]
    if own: (out/"mend"/f"{N[i-1]}.patch").write_bytes(git("diff","--binary","--full-index",F,M,"--",*own))
with tempfile.TemporaryDirectory() as t:
    W=Path(t)/"w"; git("worktree","add","-q","--detach",str(W),F+"~8")
    for i in range(1,9):
        c=f"{F}~{8-i}"; git("read-tree","-u","--reset",c,at=W)
        for f in changed:
            if where(f)>i or f.endswith(("SHA256SUMS","pins.json")): continue
            p=[Path(t)/x for x in "abc"]
            for q,x in zip(p,(c,F,M)): q.write_bytes(git("show",f"{x}:{f}"))
            r=subprocess.run(["git","merge-file","-p",*map(str,p)],capture_output=True); assert r.returncode==0,(i,f,r.returncode); (W/f).write_bytes(r.stdout)
        if i>1: subprocess.run([sys.executable,"-B",SEAL,str(W)],check=True)
        git("add","-A",at=W); git("commit","-q","--allow-empty","-m",N[i-1],at=W); (out/"series"/f"{N[i-1]}.patch").write_bytes(git("diff","--binary","--full-index","HEAD~1","HEAD",at=W))
        print(f"| `{N[i-1]}` | "+" | ".join("`%s`"%git("rev-parse","--short=7","HEAD:"+x,at=W).decode().strip() for x in ("compiler/m2/editions","compiler/m2/machine","compiler/m2/runtime","compiler/m2/integration","reference/ocaml/src"))+" |")
    same=git("rev-parse","HEAD^{tree}",at=W)==git("rev-parse",M+"^{tree}"); git("tag","-f","folded",git("rev-parse","HEAD",at=W).decode().strip()); git("worktree","remove","--force",str(W))
(out/"series/SHA256SUMS").write_bytes("".join(hashlib.sha256((out/"series"/f"{n}.patch").read_bytes()).hexdigest()+f"  {n}.patch\n" for n in N).encode())
print("the end is the mended tree:",same); sys.exit(not same)
