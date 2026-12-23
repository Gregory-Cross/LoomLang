"""Programs 08, 09 and 10 of the shelf with larger inputs, right and wrong, against a second way of computing the answer.
usage: python3 t0810.py CLONE [--fault]     (the evaluator is expected in ../loom-linux beside the clone, as on page 1)
--fault makes the second way wrong on purpose: then cases must come out as NOT."""
import json,subprocess,sys,random,tempfile,pathlib,itertools,collections
from concurrent.futures import ThreadPoolExecutor
from math import isqrt
C=pathlib.Path(sys.argv[1]);FAULT='--fault' in sys.argv;R=random.Random(20261223);tmp=pathlib.Path(tempfile.mkdtemp())
def go(j):
    i,(n,q,e)=j;f=tmp/f'{i}.json';f.write_text(json.dumps({'data':{'question':q,'evidence':e},'grant':{'W':10**7,'C':10**7}}))
    o=json.loads(subprocess.run([sys.executable,'-B',str(C/'examples/run.py'),n,'--input',str(f),'--json','--lock',str(tmp/f'l{i%3}')],capture_output=True,text=True).stdout)
    o=o[0] if isinstance(o,list) else o;return o.get('meaning'),o.get('paid'),o.get('caps'),o.get('stdout_bytes')
# --- second ways: no certificate is looked at
def isprime(n):return n>1 and all(n%d for d in range(2,isqrt(n)+1))
def distance(n,s,t,E):     # Bellman-Ford over walks of up to n-1 edges; None: no walk, -inf: no least cost
    inf=float('inf');D=[inf]*(n+1);D[s]=0
    for _ in range(n-1):
        for u,v,w in E:D[v]=min(D[v],D[u]+w)
    neg={v for u,v,w in E if D[u]+w<D[v]}
    for _ in range(n):neg|={v for u,v,w in E if u in neg}
    return -inf if t in neg else None if D[t]==inf else D[t]
def pell(d):               # try every y
    y=1
    while isqrt(d*y*y+1)**2!=d*y*y+1:y+=1
    return isqrt(d*y*y+1),y
# --- certificates, made from the words of the pages
def factor(n):
    r=[];p=2
    while n>1:
        k=0
        while n%p==0:n//=p;k+=1
        if k:r.append((p,k))
        p+=1
    return r
def tree(n,g=None):
    if n==2:return {'leaf':True}
    F=factor(n-1);g=g or next(g for g in range(2,n) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,_ in F))
    return {'g':g,'factors':[{'q':q,'k':k,'t':(n-1)//q,'proof':tree(q)} for q,k in F]}
def P(n,c):return '08-prime-proof-tree',{'n':n,'claim':'prime'},{'proof':c}
def reach(n,E,s):
    S={s}
    while True:
        T=S|{v for u,v,_ in E if u in S}
        if T==S:return S
        S=T
def walk(n,s,t,E,d=None,**ch):
    A=reach(n,E,s);B=reach(n,[(v,u,w) for u,v,w in E],t);M=A&B;D={s:0};pred={}
    for _ in range(n+1):
        for i,(u,v,w) in enumerate(E,1):
            if u in M and v in M and u in D and D[u]+w<D.get(v,10**9):D[v]=D[u]+w;pred[v]=i
    p=[];x=t
    while x!=s and x in pred and len(p)<=n:p.insert(0,pred[x]);x=E[pred[x]-1][0]
    e={'S':[int(v in A) for v in range(1,n+1)],'T':[int(v in B) for v in range(1,n+1)],'P':[D.get(v,0) for v in range(1,n+1)],'path':p};e.update(ch)
    return '09-shortest-walk',{'n':n,'s':s,'t':t,'edges':[list(x) for x in E],'claim':'distance','distance':D.get(t,0) if d is None else d},e
def rows(d):
    a0=isqrt(d);m,q,a,r=0,1,a0,[]
    while not r or r[-1][1]!=1:m=a*q-m;q=(d-m*m)//q;a=(a0+m)//q;r.append([m,q,a])
    return a0,r
def L(d,x,y,r=None):a0,p=rows(d);return '10-pell-least-solution',{'d':d,'claim':'plus','x':x,'y':y},{'a0':a0,'period':r or p}
# --- cases: (name, input, is the claim true, is the certificate good)
T=[]
def add(name,j,true,good):T.append((name,j,true,good))
for n in (13,97,163,257,65537):add(f'08 {n}',P(n,tree(n)),isprime(n),True)
add('08 1009, record too long',P(1009,tree(1009)),True,'long')
c=tree(1009);c['factors'][0]['proof']={'g':2,'factors':[]};add('08 1009, a wrong tree for 2',P(1009,c),True,False)
c=tree(1009);c['g']+=1009;add('08 1009, g+n in place of g',P(1009,c),True,False)
c=tree(1009);c['factors'][1]['k']+=1;add('08 1009, k one more',P(1009,c),True,False)
for n in (91,341,561,1105,2047,1729):   # composite, with a tree as if it were prime; 341,561,1105,1729,2047 are Fermat pseudoprimes to base 2
    for g in (2,n-1):add(f'08 {n} g={g}',P(n,tree(n,g)),isprime(n),False)
c=tree(1013);c['factors'][1]={'q':253,'k':1,'t':4,'proof':tree(253,2)};c['factors']=c['factors'][:2];add('08 1013 with 253=11*23 as a prime',P(1013,c),True,False)
G1=[(1,2,4),(1,3,2),(3,2,-1),(2,4,5),(3,4,8),(4,5,-3),(5,6,2),(2,6,9),(6,4,1),(7,1,-5),(5,8,-7)]
G2=[(1,2,3),(2,3,-2),(3,2,2),(3,4,1),(2,4,6),(4,5,0),(5,3,1),(1,5,7)]           # 2->3->2 costs 0
G3=[(i,i+1,(-1)**i*i) for i in range(1,12)]+[(i,i+3,5-i) for i in range(1,10)]
add('09 G1 1-6',walk(8,1,6,G1),True,True);add('09 G1 7-4',walk(8,7,4,G1),True,True);add('09 G2 1-5',walk(5,1,5,G2),True,True);add('09 G3 1-12',walk(12,1,12,G3),True,True);add('09 G1 s=t',walk(8,4,4,G1),True,True)
add('09 G2 a walk round the zero cycle, 5 edges',walk(5,1,5,G2,path=[1,2,3,2,4,6]),True,False)
add('09 G2 one round, 6 edges > n-1',walk(5,1,5,G2,path=[1,2,3,2,3,2,4,6]),True,False)
add('09 G1 S marks 7 too, P there 5',walk(8,1,6,G1,S=[1]*8,P=walk(8,1,6,G1)[2]['P'][:6]+[5]+walk(8,1,6,G1)[2]['P'][7:]),True,True)
add('09 G1 S marks 7, P there 0',walk(8,1,6,G1,S=[1]*8),True,False)
add('09 G1 from 5, S marks 2 but not 4',walk(8,5,6,G1,S=[0,1,0,0,1,1,0,1]),True,False)
for d in (-1,1):q=walk(8,1,6,G1);q[1]['distance']+=d;add(f'09 G1 distance {d:+} in the question only',q,False,'other')
G4=G1+[(4,2,-9)];add('09 G4 has a cycle of negative cost',walk(8,1,6,G4),distance(8,1,6,G4)==walk(8,1,6,G4)[1]['distance'],False)
for d in (7,13,19,29,46,53):x,y=pell(d);add(f'10 d={d} ({x},{y})',L(d,x,y),True,True)
for d in (7,19,29):
    x,y=pell(d);X,Y=x*x+d*y*y,2*x*y;add(f'10 d={d} second solution',L(d,X,Y),False,False);add(f'10 d={d} y+1',L(d,x,y+1),False,False)
a0,r=rows(13);p,q=18,5;add('10 d=13 the solution of -1',L(13,p,q),False,False)
x,y=pell(7);add('10 d=7 period twice, 2nd solution',L(7,x*x+7*y*y,2*x*y,rows(7)[1]*2),False,False)
r=[list(z) for z in rows(46)[1]];r[3][2]+=1;add('10 d=46 a changed',L(46,*pell(46),r),True,False)
# --- random: every certificate below is for a claim that the second way decides
def jig(o):               # change one number somewhere
    o=json.loads(json.dumps(o));W=[]
    def w(x):
        for k in (x if isinstance(x,dict) else range(len(x))):
            if type(x[k]) is int:W.append((x,k))
            elif isinstance(x[k],(dict,list)):w(x[k])
    w(o)
    if W:x,k=R.choice(W);x[k]=max(0,x[k]+R.choice((-1,1)))
    return o
for i in range(50):
    n=R.randrange(3,150);c=tree(n,None if isprime(n) else R.randrange(2,n));c=c if i%2 else jig(c);add(f'r08 {n}',P(n,c),isprime(n),None)
for i in range(70):
    n=R.randrange(3,7);E=[(R.randint(1,n),R.randint(1,n),R.randint(-2,6)) for _ in range(R.randint(n,2*n+2))];z,q,e=walk(n,1,n,E);
    if i%3==0:q['distance']+=R.choice((-1,1))
    if i%3==1:e=jig(e)
    add('r09',(z,q,e),distance(n,1,n,E)==q['distance'],None)
for i in range(40):
    d=R.choice([k for k in range(2,60) if isqrt(k)**2!=k and pell(k)[1]<4000]);x,y=pell(d);z,q,e=L(d,x,y)
    if i%2:q=jig(dict(q))
    else:e=jig(e)
    if isqrt(q['d'])**2==q['d'] or q['d']<2 or not q['x'] or not q['y']:continue
    add('r10',(z,q,e),pell(q['d'])==(q['x'],q['y']),None)
if FAULT:T=[(a,b,not c if i%7==0 else c,d) for i,(a,b,c,d) in enumerate(T)]
bad=0;H=collections.Counter()
with ThreadPoolExecutor(3) as ex:
    for (name,j,true,good),(m,paid,caps,size) in zip(T,ex.map(go,enumerate(t[1] for t in T))):
        shown=m=='SHOWN';ok=not(shown and not true) and (m=={True:'SHOWN',False:'NOT_SHOWN','other':'UNKNOWN','long':'NO_COMPLETE_RUN'}[good] if good is not None else m in('SHOWN','NOT_SHOWN') or m=='UNKNOWN' and name=='r09' and not true)
        H[name[:3].strip() if name[0]=='r' else name[:2],'true' if true else 'false',m]+=1
        if not ok:bad+=1
        if name[0]!='r' or not ok:print('ok ' if ok else 'NOT',f'{name:48} claim {"true " if true else "false"} certificate { {True:"good",False:"bad "}.get(good,str(good or "?"))} -> {m} {paid} {size}',caps or '')
for k in sorted(H):print(*k,H[k])
print(len(T),'cases,',bad,'not as expected');sys.exit(bad>0)
