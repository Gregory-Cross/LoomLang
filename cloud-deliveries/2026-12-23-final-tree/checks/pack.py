"""pack.py TREE BASE OUT: one patch and one list of digests for each commit from BASE to HEAD, and the digests of the whole tree at the end."""
import hashlib,subprocess,sys
from pathlib import Path
T,B,O=sys.argv[1],sys.argv[2],Path(sys.argv[3])
g=lambda *a:subprocess.run(["git","-C",T,*a],capture_output=True,check=True).stdout
names=["1-evaluator","2-compiler","3-tests","4-gate","5-depth"]; cs=g("rev-list","--reverse",B+"..HEAD").decode().split(); assert len(cs)==5
prev=B; sums=[]
for n,c in zip(names,cs):
    p=g("diff","--binary","--full-index",prev,c); (O/"patches"/(n+".patch")).write_bytes(p); sums.append(hashlib.sha256(p).hexdigest()+"  "+n+".patch")
    rows=["sha256 before\tsha256 after\tpath"]
    for f in g("diff","--name-only","--no-renames",prev,c).decode().split("\n")[:-1]:
        def h(r):
            q=subprocess.run(["git","-C",T,"show",r+":"+f],capture_output=True); return hashlib.sha256(q.stdout).hexdigest() if q.returncode==0 else "-"
        rows.append(h(prev)+"\t"+h(c)+"\t"+f)
    (O/"digests"/(n+".tsv")).write_text("\n".join(rows)+"\n"); print(n,len(rows)-1,"files",len(p),"bytes"); prev=c
(O/"patches/SHA256SUMS").write_text("\n".join(sums)+"\n")
print("tree",g("rev-parse","HEAD^{tree}").decode().strip()); (O/"digests/TREE.txt").write_text("The Git name of the whole tree after the five patches on "+B+": "+g("rev-parse","HEAD^{tree}").decode())
