#!/usr/bin/env python3
"""Mathematical allowance calculator (not a runner). Explicit edition and program."""
import json
import sys

def need(ok, message):
    if not ok:
        raise ValueError(message)

def natural(x):
    need(type(x) is int and x >= 0, "expected a natural number")
    return x

def integer(x):
    need(type(x) is int, "expected an integer")
    return x

def fields(x, names):
    need(type(x) is dict and set(x) == set(names.split()), "unexpected question/evidence fields")
    return x

def vector(x, convert=natural):
    need(type(x) is list, "expected a list")
    return [convert(v) for v in x]

def binary(x, length):
    x = vector(x)
    need(len(x) == length and all(v <= 1 for v in x), "expected a binary row of the stated length")
    return x

def bits(x):
    return max(1, natural(x).bit_length())

def pw(a, b):
    return bits(2*(a+b+2))

def result(edition, program, W, C, theorem, standing, counts):
    return dict(edition=edition, program=program, W=W, C=C, theorem=theorem,
                evidence_standing=standing, counts=counts,
                scope="ordinary formal source computation on the stated typed domain; no physical or file-reader guarantee")

def prime_size(c):
    if type(c) is dict and set(c)=={"leaf"}:
        need(c["leaf"] is True,"leaf must be true")
        return (1,1,0,0)
    fields(c,"g factors")
    B=max(2,bits(natural(c["g"])))
    fs=c["factors"];need(type(fs) is list,"factor rows expected")
    B=max(B,bits(len(fs)))
    L,I,R=0,1,0
    for row in fs:
        fields(row,"q k t proof")
        d,l,i,r=prime_size(row["proof"])
        B=max(B,3,d,*[bits(natural(row[x])) for x in ("q","k","t")])
        L,I,R=L+l,I+i,R+1+r
    return B,L,I,R

def pair_add(*pairs):
    return sum(p[0] for p in pairs),sum(p[1] for p in pairs)

def times(k,p):
    return k*p[0],k*p[1]

def prime_grant(B,L,I,R):
    # Exact bound named in proof-joined Cost.Size; route0 only.
    d=B;p=bits(4*d+4); pp=bits(6*d+4)
    r=(1,0);g=(d+2,0);l=(d+1,d); c=(4*d+4+4*p,2)
    e=(max(c[0],3*d+4+4*pp)-c[0],0)
    sub=(5*d+2+4*p,d);add=(5*d+3+4*p,d)
    mul=(d*d+10*d+8*p,2*d);div=(d*d+14*d+13+8*pp,2*d+4)
    shr=(3*d+2+4*bits(2*(d+2)),d);band=(d+4+4*bits(2*(d+3)),1)
    m=pair_add(times(2,r),mul)
    mm=pair_add(times(4,r),mul,div,g)
    pb=pair_add(times(20,r),times(3,c),band,shr)
    pe=pair_add(times(3,r),c)
    power=pair_add(times(5,r),times(d,pair_add(pb,times(2,mm))),pe)
    tb=pair_add(times(15,r),times(2,c),e,sub)
    te=pair_add(times(4,r),c)
    prod=pair_add(times(d,pair_add(tb,m)),te)
    rb=pair_add(times(74,r),times(14,c),e,times(5,g),add,l)
    re=pair_add(times(5,r),times(2,c))
    leaf=pair_add(times(13,r),times(4,c),l)
    internal=pair_add(times(50,r),times(10,c),times(2,g),sub,times(2,l),re,power)
    row=pair_add(rb,m,power,prod)
    check=pair_add(times(16,r),l,times(2,g),times(2,c))
    return pair_add(check,times(L,leaf),times(I,internal),times(R,row))

def calculate(edition, program, document):
    need(type(document) is dict and set(document) in ({"data"},{"data","grant"}), "expected a shelf document")
    data=document["data"]
    if edition=="E3" and program in ("06","07"):
        a=vector(data)
        need(len(a)==2, "exactly two naturals in this calculator")
        m,n=a
        if program=="06":
            A,B,C=bits(n),bits(n+n),bits(m)
            return result(edition,program,15+5*A+3+4*pw(A,A)+B+C+4+4*pw(B,C)+(2*max(B,C) if B==C else 0),B+2,
                          "LoomE3.ShelfDouble.whole","bound E3-shelf theorem freshly replayed in 0694",dict(a=A,b=B,c=C))
        A,B=bits(m),bits(n); p=pw(A,B)
        W=20+A+B+4*p+(2*max(A,B) if A==B else 0)+(4+2*A+B+4*p+2*max(A,B) if n<m else (1 if m==n else 0))
        C=2+(bits(m-n) if n<m else 0)
        return result(edition,program,W,C,"LoomE3.ShelfDifference.whole (price_numbers)","bound E3-shelf theorem freshly replayed in 0694; may end in program failure",dict(a=A,b=B,p=p))
    if edition=="E4" and program=="08":
        fields(data,"question evidence");q,e=data["question"],data["evidence"]
        fields(q,"n claim");fields(e,"proof")
        n=natural(q["n"]);need(n>=2 and q["claim"]=="prime","prime question expected")
        d,L,I,R=prime_size(e["proof"]);B=max(3,bits(n),d)
        W,C=prime_grant(B,L,I,R)
        return result(edition,program,W,C,"LoomE4.Cost.enough (Cost.Size.bound)",
                      "named proofs-joined E4 source theorem, original size formula, not simplified A08",dict(B=B,L=L,I=I,R=R))
    if (edition,program) not in (("E3","09"),("E3","13"),("E4","17")):
        raise ValueError("no calculator for this exact edition/program; no allowance claimed")
    fields(data,"question evidence");q,e=data["question"],data["evidence"]
    if program=="13":
        fields(q,"n G d claim");fields(e,"witness lower")
        n,d=natural(q["n"]),natural(q["d"]);need(q["claim"]=="plain" and d>0,"plain positive-distance question required")
        G=q["G"];need(type(G) is list,"expected matrix rows")
        m=len(G)
        for row in G:binary(row,n)
        witness=e["witness"];need(type(witness) is list and len(witness)==2,"witness must have two rows")
        binary(witness[0],m);binary(witness[1],n)
        rows=e["lower"];need(type(rows) is list and len(rows)==2**m,"lower list must have 2^m rows")
        for row in rows:binary(row,n)
        B=bits(max(6,n,m,2**m,d));p=bits(4*B+4);K=(n+2)*(2**m+2*m+4)
        return result(edition,program,K*(25*B+20*p+62),K*(2*B+7),"LoomE3.CodeAllowance.enough",
                      "exact three-for-math E3 proof freshly replayed in 0694, plain formed domain only; not rewritten E4",dict(n=n,m=m,d=d,B=B,p=p,K=K))
    if program=="09":
        fields(q,"n s t edges claim distance");fields(e,"S T P path")
        n,s,t=map(natural,(q["n"],q["s"],q["t"]))
        need(q["claim"]=="distance" and 1<=s<=n and 1<=t<=n,"only the shelf distance adapter")
        edges=q["edges"];need(type(edges) is list,"expected edge list")
        M=max(n,s,t,abs(integer(q["distance"])))
        for row in edges:
            row=vector(row,integer)
            need(len(row)==3 and 1<=row[0]<=n and 1<=row[1]<=n,"edge endpoints must be within 1..n")
            M=max(M,*map(abs,row))
        S,T,P,path=vector(e["S"]),vector(e["T"]),vector(e["P"],integer),vector(e["path"])
        need(len(S)==len(T)==len(P)==n,"S,T,P must each have n entries")
        M=max([M]+S+T+[abs(v) for v in P]+path)
        m=len(edges); L=len(path);B=bits(max(6,m,(L+3)*M));p=bits(4*B+4);K=9*m+3*n+2*L+10
        return result(edition,program,K*(25*B+18*p+55),K*(2*B+6),"LoomE3.WalkAllowance.enough",
                      "exact three-for-math E3 proof freshly replayed in 0694; distance shelf adapter only",dict(n=n,m=m,L=L,M=M,B=B,p=p,K=K))
    fields(q,"unknowns equations claim");fields(e,"digits")
    n=natural(q["unknowns"]);rows=q["equations"];need(type(rows) is list,"expected equation list")
    m=len(rows)
    for row in rows:
        need(type(row) is str and len(row)==n+2 and row[n]=="=" and all(b in "01" for b in row[:n]+row[n+1:]),
             "each equation is n binary digits, =, one binary digit")
    claim=q["claim"];need(claim in ("solution","no solution"),"unknown claim")
    digits=e["digits"];length=n if claim=="solution" else m
    need(type(digits) is str and len(digits)==length and all(c in "01" for c in digits),"witness length and bits required")
    b=max(0,(max(1,n)-1).bit_length()) if claim=="solution" else 0
    K=128*(n+m+10)*(4+(m+1)*(b+6))
    return result(edition,program,K,K,"LoomE4.ShelfRows.Price.enough_sat" if claim=="solution" else "LoomE4.ShelfRows.Price.enough_unsat",
                  "named one-shelf E4 proof, not freshly replayed in this calculator",dict(n=n,m=m,b=b))

def main():
    if len(sys.argv)!=4:
        print("Usage: python -B allowance.py E3|E4 PROGRAM shelf-input.json",file=sys.stderr)
        return 2
    try:
        with open(sys.argv[3],encoding="utf-8") as f: doc=json.load(f)
        print(json.dumps(calculate(sys.argv[1],sys.argv[2],doc),indent=2))
        return 0
    except (ValueError,KeyError,TypeError,OSError) as e:
        print("No allowance claimed: "+str(e),file=sys.stderr)
        return 2

if __name__=="__main__":
    sys.exit(main())
