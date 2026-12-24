"""Compute exact logical price of a finite raw packed checker run; n,k width envelope.

All equations below are for E4, not a host execution time or cap.
"""
import json
import sys
from pathlib import Path

CATS=("U","G","L","X","Y","S","H","D")
def bits(x): return max(1,x.bit_length()) if type(x) is int else 1


def counts(n,k):
    if not 0<=k<=n:
        raise ValueError("need 0<=k<=n")
    A=n*(n-1)//2
    B=k*(k-1)//2
    return dict(zip(CATS,(115+105*n+42*k+66*A+33*B, 5+5*n+k+5*A+3*B, 4,
                         31+21*n+9*k+9*A+5*B, n, 4*n+2*k+2*A+B, 2*n+3*A+B,n+3*A+B)))


def allowance(n,k):
    r,l=max(1,n),bits(max(n,5))
    p,q=bits(4*l+4),bits(4*r+4)
    tariffs=dict(zip(CATS,((1,0),(2+l,0),(1+l,l),(4*l+4+4*p,2),
                  (4*r+4+4*q,2),(5*l+4*p+2,l),(3*r+2*l+4*bits(2*(r+2)),r),
                  (r+4+4*bits(2*(r+3)),1))))
    c=counts(n,k)
    return [sum(c[i]*tariffs[i][axis] for i in CATS) for axis in (0,1)]


def domain(data):
    if not isinstance(data,list) or len(data)!=5:return False
    n,k,G,C,Q=data
    if type(n) is not int or type(k) is not int or not 0<=k<=n:return False
    if not all(isinstance(a,list) and len(a)==j for a,j in ((G,n),(C,n),(Q,k))):return False
    l=bits(max(5,n))
    return (all(type(a) is int and 0<=a<2**n for a in G)
            and all(type(a) is int and 0<=a<2**l for a in C+Q))


def run(t,data):
    defs=t["program"]["definitions"];pool=t["pool"];counts={k:0 for k in CATS};price=[0,0]
    def pay(kind,w,c):
        counts[kind]+=1;price[0]+=w;price[1]+=c
    def primitive(kind,x,y,siteclass):
        # All graph values are natural, tuple or computed order/none.
        a,b=bits(x),bits(y); p=bits(2*(a+b+2)); m=max(a,b)
        cat={"compare":"Y" if siteclass else "X","sub":"S","shr":"H","and":"D"}[kind]
        if type(x) is not int or type(y) is not int:
            pay(cat,a+b+1,0);return None
        if kind=="compare":
            pay(cat,a+b+4+4*p+(2*m if a==b else 0),2)
            return ("order",0 if x<y else 2 if x>y else 1)
        if kind=="sub":
            z=max(x-y,0);pay(cat,a+b+a+4*p+2*(m+1),bits(z));return z
        if kind=="and":
            z=x&y;r=min(a,b);pay(cat,a+b+2*r+4*p+1,bits(z));return z
        if kind=="shr":
            near=b<=bits(a);low=0 if b==1 else 1<<(b-1);r=max(1,a-low) if near else 1
            pay(cat,a+b+r+4*bits(2*(a+2))+(b+r if near else 1),max(1,a-y))
            return x>>y
        raise ValueError(kind)
    def fn(name,args):
        d=defs[name];env=dict(zip((name+"."+p for p in d["parameters"]),args,strict=True))
        if "rules" in d:
            for r in d["rules"]:
                p=r["patterns"][0]
                if p[0]=="var" or args[0]==(p[1],p[2]):return ev(name,r["body"],env)
            raise ValueError("unmatched rule")
        return ev(name,d["root"],env)
    def ev(name,site,env):
        sites=defs[name]["sites"]; op,*a=sites[site]
        def f(x):return ev(name,x,env)
        if op=="literal":pay("U",1,0);return pool[a[0]]
        if op=="local":pay("U",1,0);return env[a[0]]
        if op=="call":
            args=[f(s) for s in a[1]];pay("U",1,0);return fn(a[0],args)
        if op=="prim":
            x,y=map(f,a[1]);row_test=(a[0]=="compare" and name=="rows"
                                      and all(sites[s][0]=="get" for s in a[1]))
            return primitive(a[0],x,y,row_test)
        if op=="get":
            x,y=map(f,a)
            if isinstance(x,list) and type(y) is int and 0<=y<len(x):
                pay("G",2+bits(y),0);return x[y]
            pay("G",bits(x)+bits(y)+1,0);return None
        if op=="length":
            x=f(a[0])
            if isinstance(x,list):pay("L",1+bits(len(x)),bits(len(x)));return len(x)
            pay("L",bits(x)+1,0);return None
        if op=="let":return ev(name,a[1],{**env,name+"."+site:f(a[0])})
        if op=="case_of":
            x=f(a[0])
            if not isinstance(x,tuple) or x[0]!=a[1]:return None
            for i,(tag,b) in enumerate(a[2]):
                if x[1]==tag:return ev(name,b,{**env,name+"."+site+".b"+str(i):[]})
            return None if a[3] is None else f(a[3])
        raise ValueError(op)
    pay("U",1,0)
    answer=fn(t["program"]["entry"],[data])
    return answer,price,counts


def family(n,k):
    colors=[i%k for i in range(n)] if n else []
    G=[sum((1<<j) for j in range(n) if colors[i]!=colors[j]) for i in range(n)]
    return [n,k,G,colors,list(range(k))]


def main():
    D=Path(sys.argv[1]);packed=json.loads((D/"packed.json").read_bytes());sys.setrecursionlimit(100000)
    good=[]
    cases=0
    for name in ("PANEL","SUPPLEMENT","READER-PANEL"):
        for r in json.loads((D/(name+".json")).read_bytes())["records"]:
            if r["format"]!="packed":continue
            a,c,m=run(packed,r["data"]);cases+=1
            assert [a,c,sum(m.values())]==[r["expected"],r["price"],r["events"]],r["name"]
            if domain(r["data"]):
                n,k,*_=r["data"];up=allowance(n,k);assert all(m[x]<=counts(n,k)[x] for x in CATS),r["name"]
                assert all(x<=y for x,y in zip(c,up,strict=True))
                if a==1:
                    good.append(dict(name=name+":"+r["name"],n=n,k=k,paid=c,grant=up,ratio=[f"{x}/{y}" for x,y in zip(up,c)]))
    print("Prior packed controls",cases,"price, count and outcome match.")
    for n in range(0,13):
        data=family(n,n)
        a,c,m=run(packed,data);assert a==1
        print(f"K{n}: exact {c}, grant {allowance(n,n)}, event bounds hold: {all(m[x]<=counts(n,n)[x] for x in CATS)}")
        assert all(m[x]<=counts(n,n)[x] for x in CATS),(n,m,counts(n,n))
    print("Usual graphs (ratios exact):")
    for g in good:
        print(json.dumps(g))
    assert all(up<=10*paid for g in good for up,paid in zip(g["grant"],g["paid"],strict=True))


if __name__=="__main__":main()
