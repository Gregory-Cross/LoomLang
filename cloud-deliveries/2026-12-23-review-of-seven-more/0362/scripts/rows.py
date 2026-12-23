"""Usage: rows.py PRICE_DIR. Every priced row and every monotonicity statement, against brute force from the edition's table.
Part 1: ALL interval pairs inside 0..N; part 2: random wide intervals, true extremes found from all width pairs.
For each pair: kernel box must contain the true box (sound); count how often it equals it (tight)."""
import sys,random,collections,json,itertools
sys.path.insert(0,sys.argv[1]); N=int(sys.argv[2]) if len(sys.argv)>2 else 17
import kernel_a as A,kernel_b as B
def bits(n): return max(1,len(bin(n))-2)
def price(op,x,y):
    a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
    if op=='add': return a+b+(m+1)+4*p+2*(m+1),bits(x+y),x+y
    if op=='sub': return a+b+a+4*p+2*(m+1),bits(max(0,x-y)),max(0,x-y)
    return a+b+3+4*p+1+(2*m if a==b else 0),2,(x>y)*2+(x==y)
OUT=collections.Counter(); bad=[]
def judge(op,i,j,W0,W1,C0,C1,R0,R1,tags,exact=True):
    A.reset();B.reset()
    r=A.prim(op,(i,),(j,)); q=B.arith(op,i,j); q=(q[0],q[1],None)
    for n,(R,S,F) in (('A',r),('B',q)):
        S0,S1=S; ok=S0[0]<=W0 and S1[0]>=W1 and S0[1]<=C0 and S1[1]>=C1 and S0[2]==S1[2]==1 and F is None
        if op=='compare': ok&=tags<={s[2] for s in R}; tight=tags=={s[2] for s in R}
        else: s=list(R)[0]; ok&=len(R)==1 and s[1]<=R0 and s[2]>=R1; tight=s[1]==R0 and s[2]==R1
        OUT[op,n,'sound' if ok else 'UNSOUND']+=1
        OUT[op,n,'W upper exact' if S1[0]==W1 else 'W upper loose']+=1; OUT[op,n,'W lower exact' if S0[0]==W0 else 'W lower loose']+=1; OUT[op,n,'C exact' if (S0[1],S1[1])==(C0,C1) else 'C loose']+=1; OUT[op,n,'result exact' if tight else 'result loose']+=1
        if not ok: bad.append((op,n,i,j,(W0,W1,C0,C1),S))
for op in('add','sub','compare'):
    T=[[price(op,x,y) for y in range(N+1)] for x in range(N+1)]
    iv=[(l,u) for l in range(N+1) for u in range(l,N+1)]
    for l,u in iv:
        # running extremes along y for this x-interval
        for s in range(N+1):
            c=[[f(T[x][s][k] for x in range(l,u+1)) for f in(min,max)] for k in range(3)]; tags={T[x][s][2] for x in range(l,u+1)}
            for t in range(s,N+1):
                if t>s:
                    tags=tags|{T[x][t][2] for x in range(l,u+1)}
                    for k in range(3):
                        z=[T[x][t][k] for x in range(l,u+1)]; c[k]=[min(c[k][0],*z),max(c[k][1],*z)]
                judge(op,('n',l,u),('n',s,t),*c[0],*c[1],*c[2],tags)
# part 2
r=random.Random(5)
def cells(i):
    for w in range(bits(i[1]),bits(i[2])+1): yield max(i[1],0 if w==1 else 1<<w-1),min(i[2],(1<<w)-1)
for _ in range(6000):
    def iv2():
        a=r.randrange(1<<r.randrange(1,40)); b=a+r.randrange(1<<r.randrange(1,40)); k=1<<r.randrange(1,40); return ('n',a,b) if r.random()<.5 else ('n',max(0,k-r.randrange(3)),k+r.randrange(3))
    i,j=iv2(),iv2()
    for op in('add','sub','compare'):
        P=[price(op,x,y) for a in cells(i) for b in cells(j) for x in {*a} for y in {*b}]
        tags={t for t,c in ((0,i[1]<j[2]),(1,max(i[1],j[1])<=min(i[2],j[2])),(2,i[2]>j[1])) if c}
        judge(op,i,j,min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P),min(p[2] for p in P),max(p[2] for p in P),tags)
# wrong kinds, get, length: every interval and shape against the row
E=('t',());cs=('c','c',1,(E,)); Hs=lambda s:[bits(v) for v in range(s[1],s[2]+1)] if s[0]=='n' else [1]
sh=[('n',a,b) for a in range(12) for b in range(a,12)]+[('n',0,0),('n',1000,3000),E,cs,('t',((('n',1,9),),))]
for x in sh:
    for y in sh:
        if x[0]=='n'==y[0]: pass
        else:
            w=[a+b+1 for a in Hs(x) for b in Hs(y)]
            for op in('add','sub','compare'):
                for n,z in(('A',A.prim(op,(x,),(y,))),('B',B.arith(op,x,y))): OUT[op+'.wrong-kind',n,'exact' if tuple(z[1])==((min(w),0,1),(max(w),0,1)) and len(z[0])==1 and list(z[0])[0][:3]==('c','option',0) else 'WRONG']+=1; A.reset();B.reset()
for j in range(0,10):
    T=('t',tuple((('n',100+k,100+k),) for k in range(j)))
    TB=('t',tuple(frozenset(f) for f in T[1]))
    for n,z in(('A',A.lengthop((T,))),('B',B.size(TB))): OUT['length.tuple',n,'exact' if tuple(z[1])==((1+bits(j),bits(j),1),)*2 and list(z[0])==[('n',j,j)] else 'WRONG']+=1
    for a in range(0,20):
        for b in range(a,20):
            i=('n',a,b); w=[2+bits(v) for v in range(a,b+1)]; res={100+v if v<j else None for v in range(a,b+1)}
            for n,z in(('A',A.getop((T,),(i,))),('B',B.fetch(TB,i))):
                got={s[1] if s[0]=='n' else None for s in z[0]}; OUT['get tuple/natural',n,'exact' if tuple(z[1])==((min(w),0,1),(max(w),0,1)) and got==res else 'WRONG']+=1
            A.reset();B.reset()
for x in sh:
    if x[0]!='t':
        for n,z in(('A',A.lengthop((x,))),('B',B.size(x))): OUT['length.wrong-kind',n,'exact' if tuple(z[1])==((1+min(Hs(x)),0,1),(1+max(Hs(x)),0,1)) else 'WRONG']+=1
    for y in sh:
        if not(x[0]=='t' and y[0]=='n'):
            w=[a+b+1 for a in Hs(x) for b in Hs(y)]
            for n,z in(('A',A.getop((x,),(y,))),('B',B.fetch(x,y))): OUT['get.wrong-kind',n,'exact' if tuple(z[1])==((min(w),0,1),(max(w),0,1)) else 'WRONG']+=1
    A.reset();B.reset()
for k,v in sorted(OUT.items()): print(*k,v,sep=' | ')
print('bad',len(bad),bad[:5])
