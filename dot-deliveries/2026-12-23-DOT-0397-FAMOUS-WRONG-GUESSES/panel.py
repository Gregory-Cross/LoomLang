"""Independent arithmetic and finite near-miss inputs; no evaluator-derived expected labels."""
import json,math,itertools,random,sys
from pathlib import Path
from functools import lru_cache
def factor(n):
    if n==1:return (0,0)
    for k in range(2,math.isqrt(n)+1):
        if n%k==0:return (k,n//k)
    return (1,n)
def candidates(k,n):
    if k=='goldbach':
        return [n-2*i*i for i in range(math.isqrt((n-1)//2)+1)] if n>0 else []
    return [n-2**i for i in range(1,n.bit_length()) if n>2**i]
def cert(k,n):return [n]+[v for p in candidates(k,n) for v in factor(p)]
def latin():
    # Parker theorem q=7, r=3, X_i=6+i. Use cyclic quadruples and 3-square completion.
    rows=[]
    for i in range(1,4):
        z=pow(3,2*i,7)
        for a in range(7):
            v=(6+i,a,(z+a)%7,(z*4+a)%7)
            rows += [v[j:]+v[:j] for j in range(4)]
    rows +=[(a,)*4 for a in range(7)]
    rows +=[(7+i,7+j,7+(i+j)%3,7+(i+2*j)%3)for i in range(3)for j in range(3)]
    assert len(rows)==100 and len({(a,b)for a,b,c,d in rows})==100
    return [10]+[x for a,b,c,d in sorted(rows)for x in (c,d)]
def egs(ds,D=132):return [2,D]+[v for a in ds for v in (a,D//a if a>0 else 0)]
@lru_cache(None)
def liouville_summatory(n):
    if n<=1:return n
    # Sum_{k>=1} L(floor(n/k)) = isqrt(n). Group equal quotients.
    total=math.isqrt(n);i=2
    while i<=n:
        q=n//i;j=n//q;total-=(j-i+1)*liouville_summatory(q);i=j+1
    return total
def oracle(k,p):
    if type(p)is not list or any(type(x)is not int or x<0 for x in p):return 0
    if k=='fermat':
        if len(p)!=3:return 0
        m,a,b=p;return 2 if a>1 and b>1 and a*b==2**(2**m)+1 else 1
    if k=='mersenne':
        if len(p)!=3 or p[0] not in (2,3,5,7,13,17,19,31,67,127,257):return 0
        m,a,b=p;return 2 if a>1 and b>1 and a*b==2**m-1 else 1
    if k=='euler5':
        if len(p)!=5 or min(p)<=0:return 0
        return 2 if sum(x**5 for x in p[:4])==p[4]**5 else 1
    if k in ('goldbach','polignac'):
        if not p or p[0]%2!=1 or p[0]<=(0 if k=='goldbach' else 3):return 0
        vals=candidates(k,p[0]);pairs=list(zip(p[1::2],p[2::2]))
        if len(p)!=1+2*len(vals):return 1
        return 2 if all((a,b)==(0,0) and k=='polignac' if v==1 else a>1 and b>1 and a*b==v for v,(a,b) in zip(vals,pairs)) else 1
    if k=='egs':
        if len(p)!=22 or p[0]!=2 or p[1]<=0:return 0
        D=p[1];ds=p[2::2];qs=p[3::2];tot=sum(qs)
        if any(a<=0 or q<=0 or a*q!=D for a,q in zip(ds,qs)) or sorted(ds)!=ds or 30*tot>=59*D:return 0
        return 1 if any(max(0,tot-D)<=sum(q for i,q in enumerate(qs)if mask&(1<<i))<=D for mask in range(1<<10)) else 2
    if k=='latin':
        if len(p)!=201 or p[0]!=10:return 0
        A=p[1::2];B=p[2::2];target=set(range(10))
        good=all(set(xs[i*10:i*10+10])==target and set(xs[i::10])==target for xs in (A,B)for i in range(10))
        return 2 if good and len(set(zip(A,B)))==100 else 1
    if k=='polya':
        if len(p)!=1 or p[0]<2:return 0
        return 2 if liouville_summatory(p[0])>0 else 1
    raise ValueError(k)
def make():
    examples={'fermat':[5,641,6700417],'mersenne':[67,193707721,761838257287],'euler5':[27,84,110,133,144],
      'goldbach':cert('goldbach',5777),'polignac':cert('polignac',127),'egs':egs([2,3,3,4]+[11]*6),
      'latin':latin(),'polya':[906180359]}
    P=[]
    for k,p in examples.items():
        P.append({'kind':k,'name':'historic','input':p,'expected':2})
        controls=[]
        if k=='polya':controls=[([n],f'n{n}') for n in range(22)]+[([], 'empty'),([2,2],'extra'),([[]],'wrong-kind')]
        elif k=='egs':
            # reader controls denominator change 11→12 (common132); 11→10 needs D660 for valid arithmetic.
            controls=[(egs([2,3,3,4]+[11]*5+[12]),'reader-partition'),(egs([2,3,3,4,10]+[11]*5,660),'reader-threshold')]
        elif k=='fermat':
            controls=[([5,641,6700416],'reader-near'),([5,1,4294967297],'trivial'),([5,641,641],'equal')]
        for i in range(20):
            if k=='polya':break
            x=list(p)
            if k=='latin':x[1+i%len(x[1:])]= (x[1+i%len(x[1:])]+1)%10
            elif k=='egs':
                x[3+(i%10)*2]+=1+i//10
            elif k in ('goldbach','polignac'):
                x[1+i%(len(x)-1)]+=1+i//max(1,len(x)-1)
            else:
                j=1+i%(len(x)-1);x[j]=(x[j]+1+i//(len(x)-1))
            controls.append((x,'perturb'+str(i)))
        if k!='polya':controls +=[([0]*len(p),'all-zero'),([1]*len(p),'all-one'),(p[:-1],'missing'),(p+[0],'extra'),([[]]+p[1:],'wrong-kind')]
        for x,name in controls:P.append({'kind':k,'name':name,'input':x,'expected':oracle(k,x)})
    return P
if __name__=='__main__':
    p=make();assert all(x['expected']==2 for x in p if x['name']=='historic')
    Path(sys.argv[1]).write_text(json.dumps(p,indent=1)+'\n')
    print('panel',len(p))
