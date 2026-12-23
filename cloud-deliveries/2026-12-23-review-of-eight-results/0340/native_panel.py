"""Real evaluator against judge() and against my price interpreter. One TSV line per run on stdout, counts on stderr."""
import sys,itertools,collections,random
from own import *
ck=load('CHECKER.json');co=load('CONSTRUCTOR.json');random.seed(3400);R=random
from native_word import word
B=2**64;big=10**100
goods=[(p,word(p)) for n in range(1,7) for p in partitions(n)]
T=[]
for p,w in goods: T.append(('right',(p,w)))
for p,w in goods:
    if len(set(p))>1: q=list(p);R.shuffle(q);T.append(('right, parts shuffled',(tuple(q),w)))
for n in range(1,4):
    for w in itertools.permutations(range(1,n+1)):
        for p in partitions(n): T.append(('all perms n<=3',(p,w)))
for w in itertools.product(range(4),repeat=2):
    for p in((2,),(1,1)): T.append(('all words n=2',(p,w)))
for w in itertools.permutations(range(1,5)):
    for p in partitions(4): T.append(('all perms n=4',(p,w)))
for _ in range(120):
    p,w=R.choice([g for g in goods if len(g[1])>3]);p=list(p);w=list(w);n=len(w);a,b=R.sample(range(n),2);k=R.randrange(8)
    if k==0: w[a],w[b]=w[b],w[a]
    if k==1: w[a]=w[b]
    if k==2: w[a]=R.choice([0,n+1,B+w[a],2**63+w[a],big])
    if k==3: w.append(n+1)
    if k==4: w.pop(a)
    if k==5: p.append(R.choice([0,1]))
    if k==6: p[0]+=R.choice([1,B])
    if k==7: w=w[1:]+w[:1]
    T.append(('mutation %d'%k,(tuple(p),tuple(w))))
g=((1,2),(1,3,2));p,w=g;x=(w,p)
for v in [5,0,big,(),(p,),(w,),(p,w,()),(p,w,w),(p,w,YES),x,YES,NO,NONE,Cs(('option',1,g)),Cs(('truth',1,g)),Cs(('order',1,())),(YES,YES),(NONE,NONE),(5,w),(p,5),(5,5),(p,()),((),w),((),()),
   (((1,2),),w),(p,((1,3,2),)),((1,(2,)),w),((1,NONE),w),((1,YES),w),(p,(1,3,(2,))),(p,(1,3,NONE)),(p,(YES,3,2)),(p,(1,3,())),(p,((),(),())),((3,0),w),((0,3),w),((0,0,0),w),((0,),()),((0,),(0,)),
   ((1,(2,())),w),(p,(1,(3,(2,())))),((1,1,1,0),(1,2,3)),((B+1,2),w),((1,B+2),w),((B+3,),(3,2,1)),(p,(B+1,3,2)),(p,(1,B+3,2)),((big,),(1,)),((1,),(big,)),((1,),(0,)),((1,),(2,)),((1,),((1,),)),(((1,),),(1,)),((1,),(1,1)),((1,1),(1,)),
   (Cs(('option',1,p)),w),(p,Cs(('option',1,w)))]: T.append(('shape',v))
for n in(15,18,22):
    q=[];
    while sum(q)<n:q.append(R.randint(1,n-sum(q)))
    w=word(q);T.append(('right n>=15',(tuple(q),w)));T.append(('n>=15 reversed word',(tuple(q),w[::-1])))
bad=0;cnt=collections.Counter()
def row(prog,name,kind,v,exp):
    global bad
    a=native(prog,v);b=run(prog,v);same=(a[0]=='result' and a[1]==text(b[1]) and a[2:5]==b[2:5]);ok=exp(a)
    if not(same and ok):bad+=1
    cnt[name,kind.split(' ')[0]if kind[:3]=='mut'else kind,a[1] if name=='checker' else 'expected word' if ok else 'WRONG']+=1
    t=str(text(v));print(name,kind,t if len(t)<90 else t[:87]+'...',a[1] if len(str(a[1]))<60 else str(a[1])[:57]+'...',*a[2:5],'same' if same else 'DIFFERENT','ok' if ok else 'BAD',sep='\t')
for k,v in T: row(ck,'checker',k,v,lambda a,v=v:a[0]=='result' and (a[1]=='truth.1(⟨⟩)')==judge(v))
def link(w):
    r=()
    for q in w[::-1]:r=(q,r)
    return text(r)
C=[(p,word(p)) for n in range(1,8) for p in partitions(n)];C+=[(tuple(sorted(p)),w) for p,w in C if len(set(p))>1]
for n in(15,17,20):
    q=[]
    while sum(q)<n:q.append(R.randint(1,n-sum(q)))
    C.append((tuple(q),word(q)))
for p,w in C:
    assert judge((p,w)); row(co,'constructor','partition n<=7' if sum(p)<8 else 'partition n>=15',p,lambda a,w=w:a[0]=='result' and a[1]==link(w))
for k,c in sorted(cnt.items()): print(*k,c,sep='\t',file=sys.stderr)
print('runs',sum(cnt.values()),'bad',bad,file=sys.stderr)
