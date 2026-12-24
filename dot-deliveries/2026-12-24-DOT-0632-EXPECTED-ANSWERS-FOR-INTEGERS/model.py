#!/usr/bin/env python3
"""Paper integer rules: test-only mathematical answers, not an evaluator."""
import csv
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
WIDTH = lambda x: max(1, abs(x).bit_length())
I = lambda x: f"I({x})"
N = lambda x: f"N({x})"

def parse(token, plant):
    if token == "-": return None
    if token == "T()": return ("T", 0)
    if token == "none": return ("case", 0)
    mat = re.fullmatch(r"([IN])\((0|[1-9][0-9]*|-[1-9][0-9]*)\)", token)
    if not mat:
        if plant == "negative-zero" and token == "I(-0)": return ("I", 0)
        raise ValueError("noncanonical")
    kind, z = mat.groups()
    if kind == "N" and z.startswith("-"): raise ValueError("negative Nat")
    return kind, int(z)

def h(v):
    kind, z = v
    return WIDTH(z)+(kind=="I") if kind in ("N","I") else (z if kind=="T" else 1)

def calculate(op, args, choice, plant):
    """Returns result, exact counterfactual pair, bound endpoints or None for exact."""
    arity = 1 if op in ("ineg", "int", "nat") else 2
    if op not in ("iadd","isub","imul","icmp","idiv","iand","ior","ixor","ishl","ishr","ineg","int","nat") or len(args)!=arity:
        raise ValueError("arity or name")
    expected = ("N",) if op=="int" else (("I",) if arity==1 else (("I","N") if op in ("ishl","ishr") else ("I","I")))
    if plant=="promote-mixed" and op=="iadd":
        args = [("I",z) if k=="N" else (k,z) for k,z in args]
    if tuple(v[0] for v in args)!=expected:
        return "none",1+sum(map(h,args)),0,None
    x=args[0][1]; y=args[1][1] if arity==2 else 0
    a=WIDTH(x); b=WIDTH(y) if arity==2 else 0
    m=max(a,b); p=WIDTH(4*(a+b+2))
    result=""; bound=None
    if op in ("iadd","isub"):
        z=x+y if op=="iadd" else x-y
        if plant=="truncate-sub" and op=="isub": z=max(0,z)
        R=m+2; T=8*p; G=4*(m+1)+2
        result=I(z); C=WIDTH(z)+1; bound=(2,R)
    elif op=="imul":
        z=x*y; R=a+b+1; T=a+b+8*p; G=a*b+2*(a+b)+2
        result=I(z); C=WIDTH(z)+1; bound=(2,R)
    elif op=="icmp":
        if plant=="magnitude-order": order=int(abs(x)>abs(y))-int(abs(x)<abs(y))
        else: order=int(x>y)-int(x<y)
        result=f"order.{order+1}(T())"; R=2; T=4*p
        G=2*m+1 if ((x<0)==(y<0) and a==b) else 1; C=2
    elif op=="idiv":
        if y==0:
            if choice=="B":
                result=f"T(I(0),{I(x)})"; R=3; C=3
                if plant=="copies-zero-dividend": C+=WIDTH(x)+3
            elif choice=="A": result="none"; R=C=0
            else: raise ValueError("zero choice")
            T=0; G=1
        else:
            # Modular definition rather than magnitude-division correction.
            r=x % abs(y); q=(x-r)//y
            if plant=="truncate-div":
                q=(abs(x)//abs(y))*(-1 if (x<0)!=(y<0) else 1); r=x-q*y
            if plant=="divisor-signed-rem": q,r=divmod(x,y)
            result=f"T({I(q)},{I(r)})"
            if plant=="swap-div-children": result=f"T({I(r)},{I(q)})"
            R=a+b+5; T=R+2*(b+1)+8*p; G=4*a*(b+1)+6*(a+b+1)
            C=WIDTH(q)+WIDTH(r)+5; bound=(7,R)
    elif op in ("iand","ior","ixor"):
        mod=1<<(m+1); u=x%mod; v=y%mod
        if plant=="magnitude-bits": u=abs(x); v=abs(y)
        z=(u&v) if op=="iand" else ((u|v) if op=="ior" else (u^v))
        if z>=mod//2: z-=mod
        result=I(z); R=m+2; T=3*(m+1)+8*p; G=8*(m+1)+4
        C=WIDTH(z)+1; bound=(2,R)
    elif op=="ishl":
        if x==0: R=2; T=4*p; G=1; z=0
        else:
            R=a+(1<<b); T=4*WIDTH(4*(R+2)); G=b+R+1
            # This finite test model is deliberately capped; not a runtime quote.
            if y>4096: raise OverflowError("model cap")
            z=x<<y; bound=(2,R)
        result=I(z); C=WIDTH(z)+1
    elif op=="ishr":
        z=x//(1<<y) if y<a else (-1 if x<0 else 0)
        if plant=="truncate-shr":
            z=(abs(x)>>y)*(-1 if x<0 else 1)
        result=I(z); R=a+1; T=a+4*p; G=4*a+2*b+2; C=WIDTH(z)+1; bound=(2,R)
    elif op in ("ineg","int"):
        result=I(-x if op=="ineg" else x)
        R=a+1; T=4*p; G=a+1; C=a+1
    elif op=="nat":
        if x<0: result="none"; R=T=C=0; G=2
        else: result=N(x); R=a; T=4*p; G=a; C=a
    if plant=="omit-sign-cell" and result.startswith("I("): C-=1
    if plant=="reserve-as-construction" and bound is not None: C=R
    return result,a+b+R+T+G,C,bound

def run_case(row, choice, plant=None):
    try:
        args=[parse(row[k],plant) for k in ("x","y") if row[k]!="-"]
        result,w,c,bound=calculate(row["op"],args,choice,plant)
    except ValueError:
        return "-", "-", "-", "pre-entry"
    g=row["grant"]
    if g=="-": disposition="return"
    else:
        W,C=map(int,g[1:-1].split(","))
        if W<w:
            if bound is None: dc=str(max(0,c-C))
            else: dc="..".join(str(max(0,cap-C)) for cap in bound)
            disposition=f"work deficit {w-W}; C deficit {dc}; unchanged"
            if plant=="partial-debit" and C>=c: disposition=f"work deficit {w-W}; C deficit {dc}; partial"
        elif C<c:
            disposition=f"construction deficit {c-C}; unchanged"
            if plant=="partial-debit": disposition=f"construction deficit {c-C}; work debited"
        else: disposition=f"return; remaining {W-w},{C-c}"
    return result,str(w),str(c),disposition

def rows(path):
    with path.open() as f: return list(csv.DictReader(f,delimiter="\t"))

def collect():
    cases={r["id"]:r for r in rows(HERE/"CASES.tsv")}
    answers=rows(HERE/"ANSWERS.tsv")
    assert len(cases)==120 and len(answers)==124
    return cases,answers

def compare(plant=None):
    cases,answers=collect()
    failures=[]
    for want in answers:
        k=want["id"]; got=run_case(cases[k],want["choice"],plant)
        expected=tuple(want[x] for x in ("result","W","C","disposition"))
        if expected!=got: failures.append((k,want["choice"],expected,got))
    return failures

if __name__=="__main__":
    faults=compare()
    for f in faults: print("MISMATCH",f)
    assert not faults
    print("HEALTHY 124/124 alternative-specific rows matched; 120 distinct start IDs")
    mutants=("truncate-sub","truncate-div","divisor-signed-rem","truncate-shr",
             "magnitude-bits","promote-mixed","omit-sign-cell","swap-div-children",
             "partial-debit","negative-zero","copies-zero-dividend","reserve-as-construction",
             "magnitude-order")
    for name in mutants:
        violations=compare(name)
        assert violations, name
        print(name, "detected",len(violations), "first", violations[0][0:2])
    print(f"PLANTS {len(mutants)}/{len(mutants)} detected; isolated one at a time")
