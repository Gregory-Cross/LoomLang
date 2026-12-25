"""Recompute only fixed mathematical test panel under the elementary height.
No evaluator, no runtime changes. Prior bound compare682.py supplies fixed-panel Hensel arithmetic.
"""
import sys,json,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
p=Path(sys.argv[1])
spec=importlib.util.spec_from_file_location("old",p/"compare682.py")
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def height(a,V,d):
    if d==0:return V
    return (a+1)*height(a+1,2*V,d-1)+V
def pack(xs,T):return sum(v*T**i for i,v in enumerate(xs))
def packed_bits(n,p,a,hs):
    M=p**a;T=(n+1)*M*M+1
    return sum(max(1,x.bit_length()) for x in [n,p,a]+[t for h in hs for t in [len(h)-1,pack(h,T)]])
out=[]
for row in json.loads((p/"CERTIFICATES.json").read_text()):
    f=row["f"];p0=row["p"];n=len(f)-1;A=max(map(abs,f));d=n//2
    a0=2*A+1;V=2*(a0+n)**n
    H=height(a0,V,d)
    a=1
    while p0**a<=2*H:a+=1
    lifts=old.lift(f,row["base_factors"],p0,a)
    M=p0**a
    assert old.mult(lifts,M)==old.mod(f,M)
    # exact mathematical group check with new bound
    import itertools
    passes=0;rows=[]
    for k in range(1,len(lifts)):
        for ss in itertools.combinations(range(len(lifts)),k):
            dg=sum(len(lifts[i])-1 for i in ss)
            if 2*dg>n:continue
            g=old.center(old.mult([lifts[i] for i in ss],M),M)
            reason="height" if any(abs(x)>H for x in g) else "remainder" if old.rem(f,g) else "factor"
            rows.append(dict(subset=ss,reason=reason))
            passes+=reason!="factor"
    assert passes==len(rows)
    out.append(dict(name=row["name"],n=n,A=A,oldH=row["H"],H=H,old_a=row["a"],a=a,old_M=row["M"],M=M,old_packed_bits=packed_bits(n,p0,row["a"],row["lifts"]),packed_bits=packed_bits(n,p0,a,lifts),group_checks=rows,lifts=lifts))
print(json.dumps(out,indent=2))
