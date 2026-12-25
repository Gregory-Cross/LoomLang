"""emit.py OUT TRIAL TEXTS TREE : prints program.c and digests of all bundle units for the 18 documents and edition 4's own rule programs.
TRIAL: folder with lab.py whose parent has links e3 and e4 to a tree. Same program with patched and unpatched tree, then diff the outputs."""
import sys, os, json, hashlib, collections
from pathlib import Path
os.environ["TREE"]="e4"; out=Path(sys.argv[1]); sys.path.insert(0,sys.argv[2]); texts=Path(sys.argv[3]); tree=Path(sys.argv[4]); out.mkdir(parents=True,exist_ok=True)
import lab
log=open(out/"digests.txt","w"); H=lambda b:hashlib.sha256(b).hexdigest()[:16]; count=collections.Counter()
def one(n,d,ref=None):
    for depth in (64,):
        try: u=lab.bundle(d,depth); text=lab.a1_emit.emit(d if type(d) is bytes else lab.raw(d),"production")[0]
        except Exception as e:
            print(n,"NOT EMITTED",str(e)[:90],file=log); count["not emitted: "+str(e)[:60]]+=1; return
        print(n,"program.c",H(u["program.c"]),"" if ref is None else "same as the kept text" if ref==text else "OTHER THAN KEPT",file=log)
        count["emitted"]+=1
        if ref is not None: count["same as kept" if ref==text else "other than kept"]+=1
        (out/(n+".c")).write_bytes(u["program.c"]); 
        if n=="walk":
            for k in sorted(u): print("  unit",k,H(u[k]),file=log)
for f in sorted(texts.glob("*.json")): one(f.stem,f.read_bytes(),(texts/(f.stem+".c.txt")).read_bytes())
E=tree/"compiler/m2/editions/E4/tests"
names={l.split("\t")[-1]:l.split("\t")[0] for l in (E/"SET.tsv").read_text(encoding="utf-8").strip("\n").split("\n")[1:]}
for l in (E/"starts.jsonl").read_bytes().split(b"\n")[:-1]:
    n=names[hashlib.sha256(l+b"\n").hexdigest()]
    if b'"rules"' in l: one("set-"+n.replace("/","_"),l+b"\n")
import two
one("own-two",two.two); one("own-jump",two.jump)
print(dict(count),file=log); print(dict(count))
