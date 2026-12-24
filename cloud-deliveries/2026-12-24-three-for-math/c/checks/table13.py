"""table13.py 0646 0650/program13: the three bounds and the new short form for 13 against the dearest price found (dear.txt, from try.py), and their ratios over a grid."""
import sys; sys.path[:0]=sys.argv[1:3]
import allow_code646 as A, allow_code650 as C
bits=lambda n:max(1,n.bit_length())
def f(n,m,d,a,b,c):
    B=bits(max(6,n,m,1<<m,d)); k=(n+a)*(2**m+b*m+4); return k*(25*B+20*bits(4*B+4)+62),k*(2*B+c)
new=lambda n,m,d:f(n,m,d,2,2,7); old=lambda n,m,d:f(n,m,d,3,3,6)
print("| rows m | places n | dearest found | 0646 | short formula of patch v | 0650 | new short formula |\n|---:|---:|---|---|---|---|---|")
for l in open(sys.argv[3]):
    m,n,_,w,c,*_=l.split(); n,m,w,c=map(int,(n,m,w,c)); d=max(1,min(n,2**m)); g=lambda t:f"{t[0]/w:.2f} · {t[1]/c:.2f}"
    print(f"| {m} | {n} | {w:,} · {c:,} | {g(A.grant(n,m,d))} | {g(old(n,m,d))} | {g(C.grant(n,m,d))} | {g(new(n,m,d))} |")
rs=[[],[],[]]
for m in range(0,41):
    for n in [*range(0,33),50,100,1000,10**6]:
        for d in (1,2**50):
            s,a,x,y=C.grant(n,m,d),A.grant(n,m,d),new(n,m,d),old(n,m,d); assert s[0]<=x[0]<=y[0] and s[1]<=x[1],(n,m,d,s,x,y)
            for i,(u,v) in enumerate(((x,s),(x,y),(x,a))): rs[i]+=[u[0]/v[0],u[1]/v[1]]
print("over %d sizes, new short formula / 0650: %.2f to %.2f; / short of patch v: %.2f to %.2f; / 0646: %.2f to %.2f"%tuple([len(rs[0])//2]+[z for r in rs for z in (min(r),max(r))]))
