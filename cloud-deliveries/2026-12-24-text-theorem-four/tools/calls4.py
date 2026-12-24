"""Texts with calls for Lean: writes OUT/name.c.txt and .json, prints the Lean terms. usage: calls4.py TREE EVALUATOR OUT NAME=PATH.."""
import sys; sys.argv[4:],REST=[],sys.argv[4:]
from image import *
from real import example, frozen
q=lambda s:json.dumps(s,ensure_ascii=False)
def term(s):
    p=s["program"]; e=p["entry"]; ds=p["definitions"]; names=[e]+sorted(set(ds)-{e}); decl=s["declarations"]; decl=list(decl.items()) if isinstance(decl,dict) else decl
    ch={"option":2,"order":3,"truth":2,**{a:b for a,b in decl}}
    def one(d):
        f=ds[d]
        def args(l,sc): return "("+" ".join(f"(.cons {go(o,sc)}" for o in l)+" .nil"+")"*len(l)+")" if l else ".nil"
        def paths(o,arms,other,sc):
            end=f".els {go(other,sc)}" if other else ".nil"
            for i,(j,b) in reversed(list(enumerate(arms))): end=f".arm {j} {go(b,[f'{d}.{o}.b{i}']+sc)} "+(end if end==".nil" else f"({end})")
            return end if end==".nil" else f"({end})"
        def go(o,sc):
            k,*l=f["sites"][o]
            if k=="local": return f"(.loc {q(o)} {sc.index(l[0])})"
            if k=="literal": return f"(.lit {q(o)} {q(l[0])})"
            if k=="let": return f"(.letIn {q(o)} {go(l[0],sc)} {go(l[1],[d+'.'+o]+sc)})"
            if k=="prim": return f"(.op {q(o)} (.prim .{l[0]}) {args(l[1],sc)})"
            if k=="call": return f"(.op {q(o)} (.call {names.index(l[0])}) {args(l[1],sc)})"
            if k=="tuple": return f"(.op {q(o)} .tup {args(l[0],sc)})"
            if k=="case_of": return f"(.caseOf {q(o)} {go(l[0],sc)} ⟨{q(l[1])}, {ch[l[1]]}⟩ {paths(o,l[2],l[3],sc)})"
            if k=="case": return f"(.op {q(o)} (.cas ⟨{q(l[0])}, {ch[l[0]]}⟩ {l[1]}) {args(l[2:],sc)})"
            return f"(.op {q(o)} .{dict(get='get',length='len')[k]} {args(l,sc)})"
        xs=f["parameters"]
        return f"⟨{q(d)}, [{', '.join(map(q,xs))}], {go(f['root'],[d+'.'+x for x in xs])}⟩"
    return f"⟨[{', '.join(f'({q(a)}, {b})' for a,b in decl)}], [{', '.join(map(one,names))}]⟩"
if __name__=="__main__":
    import textwrap; O=Path(sys.argv[3])
    for x in REST:
        n,p=x.split("=",1); s=example(p) if (TREE/"examples"/p).is_dir() else json.loads((TREE/p).read_bytes()); t=text(s)
        (O/f"{n}.c.txt").write_bytes(t.encode()); (O/f"{n}.json").write_bytes(raw(s)); print(n,p,len(t)); s["pool"]["input"]=5 if n=="sum" else s["pool"]["input"]; (O/f"{n}.json").write_bytes(raw(s)); print("  "+"\n    ".join(textwrap.wrap(term(s),140,break_long_words=False,break_on_hyphens=False)))
