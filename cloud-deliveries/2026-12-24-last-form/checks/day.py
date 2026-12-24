"""day2.py TREE PLAN-FOLDER REPO [older text ...]: the day after the freeze on TREE. For each patch: in, already there, or stops and why."""
import json,subprocess,sys,tempfile
from pathlib import Path
tree,plan,repo=map(Path,sys.argv[1:4]); T=Path(tempfile.mkdtemp())/"t"; run=lambda *a,**k:subprocess.run(a,capture_output=True,**k)
run("git","clone","-q",str(tree),str(T)); g=lambda *a,**k:run("git","-C",str(T),*a,**k); d=json.load(open(plan/"plan.json"))
def commit(n): g("commit","-qm",n)
def put(n,b,quiet=False):
    r=g("apply","--index","-",input=b)
    if not r.returncode: commit(n); w="in"
    elif not g("apply","-R","--check","-",input=b).returncode: w="already there"
    else: w="STOPS: "+" | ".join(x for x in r.stderr.decode().splitlines() if x.startswith("error") and "does not apply" not in x)[:300]
    if w!="in" or not quiet: print("  ",n,"-",w)
    return w
show=lambda c,p: run("git","-C",str(repo),"show",c+":"+p).stdout
print("before the freeze, without the series of edition 4:")
for b in d["before"][1:]:
    for p in b[2:]: put(p.split("/",1)[1],show(b[1],p))
(T/"compiler/m2/editions/E4/FREEZE.md").write_bytes(b"stand-in\n"); g("add","-A"); commit("freeze"); print("after the freeze:")
S=d["series"]; O=d["owner"]
if isinstance(S[0],str): S=[(x,plan/"series"/(x+".patch")) for x in S]; O=[(x,plan/"owner"/(x+".patch")) for x in O]
else: S=[(x["patch"],plan/"series"/(x["patch"]+".patch")) for x in S]; O=[]
for n,p in S+O: put(n,p.read_bytes())
print("tree",g("rev-parse","HEAD^{tree}").stdout.decode().strip())
