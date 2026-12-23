"""Independent direct recursion with event-sum formula, compared to E3 AST evaluator."""
from library import *
import random,time,sys
R=random.Random(266)
def plus(*pairs):return tuple(map(sum,zip(*pairs)))
def price(op,k,h):return arith(op,k,h)[1:]
def tag(t):return t[2]
def children(t):return (EMPTY,EMPTY) if t==EMPTY else t[3]
def lookup(t,w,k):
    if t==EMPTY:return NONE,(3,0)
    if w==0:return C("option",1,t[3]),(bits(t[3])+5,2)
    s=1<<(w-1);q=price("compare",k,s);i=int(k>=s)
    v,p=lookup(children(t)[i],w-1,k-i*s)
    return v,plus(p,q,(21+i,0),price("sub",k,s) if i else (0,0))
def set_(t,w,k,v):
    if not w:
        return (EMPTY,(4,0)) if v==NONE else (C("tree",1,v[3]),(bits(v[3])+6,2))
    l,r=children(t);s=1<<(w-1);q=price("compare",k,s);i=int(k>=s)
    gc=8 if t!=EMPTY else 4
    if i:r,p=set_(r,w-1,k-s,v)
    else:l,p=set_(l,w-1,k,v)
    j=(4,0) if l==r==EMPTY else (13 if l==EMPTY else 12,5)
    return node(l,r),plus(p,q,(16+i+2*gc,0),price("sub",k,s) if i else (0,0),j)
def modify(t,w,k,x,op):
    if op=="remove":
        z,p=set_(t,w,k,NONE);return z,plus(p,(5,0))
    old,p=lookup(t,w,k)
    if (old==NONE)!=(op=="insert"):return t,plus(p,(5,0))
    z,q=set_(t,w,k,C("option",1,x));return z,plus(p,q,(bits(x)+10,2))
def walk_(t,w,base,acc):
    if t==EMPTY:return acc,(3,0)
    if w==0:return C("walk",1,(base,t[3],acc)),(13+bits(base)+bits(t[3]),6)
    l,r=children(t);s=1<<(w-1)
    a,p=walk_(r,w-1,base+s,acc);z,q=walk_(l,w-1,base,a)
    return z,plus(p,q,(32,0),price("add",base,s))
def walk(t,w):
    z,p=walk_(t,w,0,NIL);return z,plus(p,(5,0))
def decode(z):
    out=[]
    while z!=NIL:
        k,v,z=z[3];out.append((k,v))
    return out
def fold(z,count):
    acc=0;p=(3,0)
    for _,v in decode(z):
        x=1 if count else v
        p=plus(p,(10 if count else 14,0),price("add",acc,x));acc+=x
    return acc,p
def run(t,w,k,x,op):
    if op=="lookup":return lookup(t,w,k)
    if op in ("insert","change","remove"):return modify(t,w,k,x,op)
    z,p=walk(t,w)
    if op=="walk":return z,p
    v,q=fold(z,op=="count");return v,plus(p,q,(4,0))

def main():
    doc=document(); e=Eval(doc)
    ops=("lookup","insert","change","remove","count","walk")
    mx={x:[0,0] for x in ops}
    count=0;max_len=0
    for j in range(2000):
        w=R.randint(1,6); n=R.randint(1,300);max_len=max(max_len,n);t=EMPTY;oracle={}
        for _ in range(n):
            op=R.choice(ops);k=R.randrange(1<<w);x=R.randrange(256)
            got,p=run(t,w,k,x,op)
            if j<6:
                e.w=e.c=0
                args=[t,levels(w)]+([] if op in ("count","walk") else [k]+([x] if op in ("insert","change") else []))
                g=e.invoke(op,args)
                assert got==g and p==(e.w,e.c),(j,op,p,(e.w,e.c),got,g)
            if op=="lookup":assert got==(C("option",1,oracle[k]) if k in oracle else NONE)
            elif op=="insert":oracle.setdefault(k,x);t=got
            elif op=="change":
                if k in oracle:oracle[k]=x
                t=got
            elif op=="remove":oracle.pop(k,None);t=got
            elif op=="count":assert got==len(oracle)
            else:assert decode(got)==sorted(oracle.items())
            assert decode(walk(t,w)[0])==sorted(oracle.items())
            mx[op]=[max(a,b) for a,b in zip(mx[op],p)];count+=1
    a=b=EMPTY
    for k in range(64):a=modify(a,6,k,k,"insert")[0]
    for k in reversed(range(64)):b=modify(b,6,k,k,"insert")[0]
    assert a==b
    order=list(range(64));R.shuffle(order);c=EMPTY
    for k in order:c=modify(c,6,k,k,"insert")[0]
    assert a==c
    print("sequences 2000 operations",count,"max_len",max_len,"canonical 64 asc/desc/random pass")
    print("axis maxima (not simultaneous)",json.dumps(mx,sort_keys=True))
    print("first six sequences AST result and price identical")
if __name__=="__main__": main()
