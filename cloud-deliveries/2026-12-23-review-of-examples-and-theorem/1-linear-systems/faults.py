"""Planted faults: one change of the program at a time; the search must find a wrong answer. usage: faults.py DELIVERY KIND"""
import sys,json,copy,random,collections,time
from pathlib import Path
from loomlite import *; from oracle import *
D=Path(sys.argv[1]); kind=sys.argv[2]; P=json.load(open(D/f"PROGRAM-{kind.upper()}.json")); judge=judge_full if kind=="full" else judge_scalar
def variants():
    for dn,d in P["definitions"].items():
        for s,n in d["sites"].items():
            def new(x):
                q=copy.deepcopy(P); q["definitions"][dn]["sites"][s]=x; return q
            at=dn+"."+s
            if n[0]=="case_of" and n[2]=="truth": yield "drop-guard "+at, new(["let",n[1],n[3][1][1]])
            if n[0]=="case_of" and n[2] in("order","signed"):
                for i in range(len(n[3])):
                    for j in range(i): 
                        a=copy.deepcopy(n); a[3][i][1],a[3][j][1]=a[3][j][1],a[3][i][1]; yield f"swap-arms-{j}{i} "+at,new(a)
            if n[0]=="literal":
                t={"false":["true"],"true":["false"],"zero":["one"],"one":["zero","two"],"two":["one","three"],"three":["two"],"four":["three"],"five":["four"],"solution":["contradiction"],"contradiction":["solution"]}
                for x in t.get(n[1],[]): yield f"literal {n[1]}->{x} "+at,new(["literal",x])
            if n[0]=="prim" and n[1] in("add","sub"): yield f"{n[1]}->other "+at,new(["prim","sub" if n[1]=="add" else "add",n[2]])
if kind=="full":
    R=random.Random(99); cases=[]
    while len(cases)<9000:
        v=rnd_case(R,2,3); cases.append((v,judge(v)))
    # directed: a valid certificate plus one defect in the last place only
    for A,b,c in [([[1,0],[0,1]],[1,2],sol(1,[1,2])),([[1],[1]],[0,1],con([1,-1])),([[2]],[1],sol(2,[1])),([[],[]],[0,1],con([0,1])),([],[],sol(1,[1,2]))]:
        n=len(A[0]) if A else 2; v=full(A,b,c,n=n)
        for p in paths(v):
            for f in [lambda x:NEGZERO,lambda x:0,lambda x:x[:-1] if type(x) is tuple else x,lambda x:x+(sg(0),) if type(x) is tuple else x]+[lambda x,j=j:j for j in JUNK]:
                w=put(v,p,f); cases.append((w,judge(w)))
    # zero denominator, and lengths declared wrongly but consistently
    for d,x in((0,[0]),(0,[1])): 
        for b in ([1],[0]): w=full([[0]],b,sol(d,x),n=1); cases.append((w,judge(w)))
    for m,n in((0,0),(1,1),(2,2),(3,3)):
        for A in ([],[[0]],[[1]],[[1,0]],[[1],[1]],[[0,0],[0,0]]):
            for b in([],[0],[1],[0,1]):
                for c in(sol(1,[]),sol(1,[0]),sol(1,[1]),con([]),con([1]),con([0,1])): w=full(A,b,c,m,n); cases.append((w,judge(w)))
else:
    w=[0,1,2,3,sg(1),EMPTY,TRUE]; cases=[(a,b,Case(n,t,p)) for a in w for b in w for n,t in(("certificate",0),("certificate",1),("truth",0)) for p in w]
    cases+=[c+(9,) for c in cases[::9]]+[c[:2] for c in cases[::50]]; cases=[(v,judge(v)) for v in cases]
base=Machine(P,CONST.get); assert all(verdict(base.run(v)[0])==o for v,o in cases); print(kind,len(cases),"cases, unchanged program: no difference",flush=True)
T=collections.Counter(); left=[]   # a variant whose runs reach the 6,000-event cap 40 times is abandoned (counted as lost acceptance)
for name,q in variants():
    try: M=Machine(q,CONST.get,cap=6000)
    except KeyError: T["not built"]+=1; continue
    acc=lost=None; caps=0
    for v,o in cases:
        try: r=verdict(M.run(v)[0])
        except (RecursionError,KeyError) as e: r="crash"
        caps+=r=='stop:cap'
        if caps>40: break
        if r!=o:
            if r in("solution","contradiction"): acc=v; break
            lost=lost or (v,r)
    k="wrong acceptance" if acc is not None else "only lost acceptance" if lost else "NO DIFFERENCE"; T[name.split()[0],k]+=1
    if k=="NO DIFFERENCE" or (name.startswith("drop") and not acc): left.append((name,k))
    if name.startswith("drop"): print(name,"|",k,"|",show(acc)[:150] if acc is not None else "",flush=True)
for k,c in sorted(T.items(),key=str): print(k,c)
print("survivors",left)
