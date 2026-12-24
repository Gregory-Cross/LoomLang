"""build_series.py REPO BASE OLD-SERIES-TIP REPAIRS-TIP OUT : the series again, each repair in the patch where its file belongs.
REPAIRS-TIP is a branch on top of the old series. For each old commit i its tree is taken, all repairs of files that belong to 1..i are merged into it file by file (git merge-file),
the digests are sealed anew, and the difference to the step before is patch i. The last tree must be REPAIRS-TIP's, byte for byte, but for sealed digests."""
import re, subprocess, sys, os, tempfile
from pathlib import Path
repo, base, old, tip, out = sys.argv[1:]; out=Path(out); out.mkdir(parents=True, exist_ok=True); wt=out.with_name(out.name+".wt")
SEAL=os.environ["LAST"]+"/tools/seal.py"
def git(*a, at=wt, raw=False, ok=True):
    r=subprocess.run(["git","-C",str(at),*a],capture_output=True)
    if ok and r.returncode: sys.exit(f"git {a}: {r.stderr.decode()[-500:]}")
    return r.stdout if raw else r.stdout.decode()
NAMES=["1-evaluator","2-edition","3-compiler","4-judges","5-last-place","6-design","7-lean","8-old-gaps"]
MSG=["Teach the reference evaluator the seven operations of a4-pair, at the prices of edition 4","Add edition 4: its page, members, division, descriptor and test set","Let compiled programs of a4-pair do the seven operations","Teach the comparers, the long rows and the gate to judge edition 4 as its page does","Let a compiled program of a4-pair hand over a call of another definition in last place","Enter the decisions on edition 4 in the design and the register","Add the Lean text of edition 4","Add a kept test of edition 3 for what its frozen set can't see"]
def where(f):
    if re.search(r"development/e3_gaps", f): return 8
    if f.startswith("reference/lean"): return 7
    if f.startswith("docs/"): return 6
    if f in (".gitattributes",) or f.startswith("reference/ocaml"): return 1
    if f.startswith("compiler/m2/editions/E4"): return 2
    if f.endswith("integration/child.c"): return 3
    if re.search(r"check_image\.py|a1_hand|a1_frames|a1_jumps|^examples/",f): return 5
    if re.search(r"check_pins|a4_ends|a4_storage|a1_compare\.py|broken_off|long_rows|stream_compare|/integration/",f): return 4
    return 3
old_commits=git("rev-list","--reverse",f"{base}..{old}",at=repo).split(); assert len(old_commits)==7
if wt.exists(): git("worktree","remove","--force",str(wt),at=repo)
git("worktree","add","-q","--detach",str(wt),base,at=repo)
changed=[l.split("\t") for l in git("diff","--name-status","--no-renames",old,tip,at=repo).splitlines()]
show=lambda c,f: subprocess.run(["git","-C",str(repo),"show",f"{c}:{f}"],capture_output=True)
SEALED=re.compile(r"E4/tests/SHA256SUMS$|E4/checks\.json$|E4/checks/(pins\.json|later\.py)$")
for i in range(1,9):
    tree=old_commits[min(i,7)-1]; git("read-tree","-u","--reset",tree)
    for st,f in changed:
        w=where(f)
        if w>i: continue
        p=wt/f; here=show(tree,f); mine=show(tip,f); was=show(old,f)
        if st=="D": p.unlink(missing_ok=True); continue
        if here.returncode or here.stdout==was.stdout or (was.returncode and st=="A"):
            if here.returncode and st!="A" and not was.returncode:      # the file comes with a later patch
                continue
            data=mine.stdout
        else:
            with tempfile.TemporaryDirectory() as t:
                a,b,c=(Path(t)/x for x in "abc"); a.write_bytes(here.stdout); b.write_bytes(was.stdout); c.write_bytes(mine.stdout)
                r=subprocess.run(["git","merge-file","-p",*(["--theirs"] if SEALED.search(f) else []),str(a),str(b),str(c)],capture_output=True)
                if r.returncode: print("CONFLICT",i,f,r.returncode)
                data=r.stdout
        p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data)
    if (wt/"compiler/m2/editions/E4/EDITION.md").exists(): subprocess.run([sys.executable,SEAL,str(wt)],check=True)
    hook=os.environ.get("HOOK")
    if hook: subprocess.run([sys.executable,hook,str(wt),str(i)],check=True)
    git("add","-A"); 
    if not git("status","--porcelain"): print(NAMES[i-1],"is empty"); continue
    git("commit","-q","-m",MSG[i-1]); git("tag","-f",f"N{i}")
    (out/(NAMES[i-1]+".patch")).write_bytes(git("diff","--binary","--full-index","HEAD~1","HEAD",raw=True))
    names=[git("rev-parse","--short=7","HEAD:"+x).strip() for x in ("compiler/m2/editions","compiler/m2/machine","compiler/m2/runtime","compiler/m2/integration","reference/ocaml/src")]
    print("| `%s` | %s |%s"%(NAMES[i-1]," | ".join("`%s`"%x for x in names),git("diff","--shortstat","HEAD~1","HEAD").rstrip()))
rest=git("diff","--stat",tip,"HEAD"); print("the end is the tree of",tip if not rest else "NOT\n"+rest)
