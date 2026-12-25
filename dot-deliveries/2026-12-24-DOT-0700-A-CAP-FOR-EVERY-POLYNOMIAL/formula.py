"""Static source-loop envelope; not evaluator or solver. See FORMULA.md.
Usage: python -B formula.py <exact inventory.json> <bound plan.json>
"""
import json,sys
from pathlib import Path
NAMES=('power','digits','max2','maxDig','subMod','norm','prime','candidate','remainder','trial','irreduc','distinct','valid','evaluate','center','group','subsets','heightNat','main')
def bits(v):return max(1,v.bit_length())
def height(u,V,d):
    # iterative implementation of recurrence using reverse reconstruction
    v=V<<d
    for j in range(d-1,-1,-1):
        v=(u+j+1)*v+(V<<j)
    return v
def params(x):
    n,p,a,fp,fm,fs=x
    assert all(type(t)==int and t>=0 for t in [n,p,a,fp,fm])
    assert all(len(t)==2 and all(type(v)==int and v>=0 for v in t) for t in fs)
    N=max(2,n);P=max(2,p);e=max(1,a);m=len(fs)
    R=max([1,n,p,a,fp,fm,m]+[v for t in fs for v in t])
    M=P**e;T=(N+1)*M*M+1
    A=1
    f,g=fp,fm
    for _ in range(N+1):
        f,b=divmod(f,T);g,c=divmod(g,T);A=max(A,b,c)
    u=2*A+1;V=2*(u+N)**N;d0=N//2;H=height(u,V,d0);D=A*(H+1)**N;B=2*D+2*H+3
    K=max(R+N+m+2,T**(N+2),P**d0+1,(P+2)**2,2*M+2,N+3)
    L=max(K+1,H+1,V+1,u+N+1,(H+1)**N+1,B+1,(M+T+1)*(B+1)**(N+1))
    return N,P,e,m,R,M,T,A,H,B,bits(K),bits(L)
def counts(x,N,P,e,m):
    n,p,a,fp,fm,fs=x
    ds=[];t=0
    for d,_ in fs:
        if n<2 or not 0<d or t+d>n:break
        t+=d;ds.append((d,t))
    s=len(ds);E=int(n>=2 and s==m and t==n)
    f={k:0 for k in NAMES}
    f.update(main=1,prime=P+1,heightNat=N//2+1,power=e+1+2*(N+1),
             digits=2*(N+1),maxDig=N+2,max2=2*(N+1),
             valid=s+1,evaluate=2*(N+2),subMod=N+2)
    for i,(d,t) in enumerate(ds):
        f['digits']+=d+1
        f['irreduc']+=1
        f['distinct']+=i+1
        f['norm']+=3+i # irreduc, distinct argument, prior factors, accumulated product
        f['subMod']+=2*(d+2)+sum(k+2 for k,_ in ds[:i])+t+2
        f['trial']+=1
        for j in range(1,d//2+1):
            z=P**j
            f['trial']+=z+1
            f['candidate']+=z*(j+1)
            f['remainder']+=z*(d-j+2)
            f['subMod']+=z*sum(l+2 for l in range(j,d+1))
            f['power']+=z*sum((l+1)+(l-j+1) for l in range(j,d+1))
    f['subsets']=E*(2**(s+1)-1);inc=E*(2**s-1);leaf=E*2**s
    f['norm']+=inc;f['subMod']+=inc*(N+2);f['group']=leaf
    f['center']=leaf*(N//2+2)
    return f
def tariff(op,w):
    k=bits(4*w+4)
    if op in ('local','literal','call'):return 1,0
    if op=='compare':return 4*w+4+4*k,2
    if op=='add':return 5*w+3+4*k,w
    if op=='sub':return 5*w+2+4*k,w
    if op=='mul':return w*w+10*w+8*k,w
    if op=='divmod':return w*w+10*w+10+8*k,2*w+3
    if op=='get':return w+2,0
    if op=='length':return w+1,w
    if op=='tuple':return 3*w+4,4
    if op in ('case_of','let'):return 0,0
    raise ValueError(op)
def allowance(x,inventory):
    N,P,e,m,R,M,T,A,H,B,b,c=params(x)
    fs=counts(x,N,P,e,m)
    wider={'main','power','heightNat','evaluate','center','group'}
    contribution={}
    for name,num in fs.items():
        w=c if name in wider else b
        W=C=0
        for op,n in inventory[name].items():
            w1,c1=tariff(op,w);W+=n*w1;C+=n*c1
        contribution[name]=[num*W,num*C]
    W=1+sum(v[0]for v in contribution.values());C=sum(v[1]for v in contribution.values())
    return dict(N=N,p=P,a=e,m=m,A=A,H=H,M=M,T=T,B=B,raw_width=bits(R),b=b,c=c,
                visits=fs,contributions=contribution,grant=[W,C])
if __name__=='__main__':
    inventory=json.loads(Path(sys.argv[1]).read_text())
    for x in json.loads(Path(sys.argv[2]).read_text()):
        print(json.dumps(dict(name=x['name'],**allowance(x['packed_arguments'],inventory))))
