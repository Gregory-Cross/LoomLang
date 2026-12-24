"""c_holes.py: the 25 known holes of the edition 3 checker, carried over to edition 4 as text only. Nothing changed is compiled."""
import difflib, json, sys
from pathlib import Path
S=Path(__file__).resolve().parent; CK=Path(sys.argv[1]) if len(sys.argv)>1 else S/"x/dot/checker"
sys.path[:0]=[str(CK),str(S/"ed4/compiler/m2/machine")]; sys.dont_write_bytecode=True
import checker, a1_emit
H=S/"x/2026-12-24-checker-and-limits/a/holes"
def emit(d): return a1_emit.emit(a1_emit.written(d),"production")[0].decode()
for c in sorted(H.glob("*.c")):
    d=json.loads(c.with_suffix(".json").read_text()); bad=c.read_bytes().decode()
    base=emit(d); d4=json.loads(json.dumps(d)); d4["context"]["descriptors"]["profile"]="a4-pair"; t=emit(d4)
    ok0,_=checker.examine(t.encode(),d4)
    prefix=""
    if bad.startswith("#define") and not base.startswith("#define"): prefix=bad[:bad.index("#include")]; 
    a,b=base.split("\n"),bad[len(prefix):].split("\n"); out=t.split("\n"); note=""; k4=0
    sm=difflib.SequenceMatcher(None,a,b,False)
    if len(a)!=len(out): note="LINES DIFFER"
    else:
        for tag,i,j,k,l in reversed(sm.get_opcodes()):
            if tag=="equal": continue
            new=b[k:l]
            for n,line in enumerate(new):
                if i+n<j and a[i+n]!=out[i+n]:   # the image line: carry the change over by characters
                    note+=" image line"; m=difflib.SequenceMatcher(None,a[i+n],line,False)
                    if line.startswith("static const image"): 
                        x=a[i+n].split(","); y=line.split(","); z=out[i+n].split(",")
                        new[n]=",".join(y[q] if q<len(x) and x[q]!=y[q] else z[q] for q in range(len(y)) if q<len(z))
            out[i:j]=new
    text=prefix+"\n".join(out)
    if text==t: note+=" SAME TEXT"
    ok,r=checker.examine(text.encode(),d4)
    print(c.stem.ljust(34),"right:",ok0,"changed:","YES" if ok else "no "+r.decode()[:90],note)
