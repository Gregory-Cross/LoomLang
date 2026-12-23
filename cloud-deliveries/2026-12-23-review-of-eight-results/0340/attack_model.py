"""Exhaustive small inputs of the checker against judge(), on my price interpreter. arg: part number 0/1.
Also counts, for the same inputs, how many one-site mutants of CHECKER.json are seen to fail (arg 'mutants')."""
import sys,itertools,collections,random,copy
from own import *
ck=load('CHECKER.json')
def ins(which):
    P=itertools.product
    if which==0:
        # every part tuple of length 0..n+1 over 0..n+1 with every word over 0..n+1, n=0..2; n=3 with parts to length 3
        for n in range(0,4):
            ps=[p for l in range(0,min(n,2)+2) for p in P(range(n+2),repeat=l)]
            for w in P(range(n+2),repeat=n):
                for p in ps: yield 'all n<=3',(p,w)
        # every permutation of n<=6 with every partition of n
        for n in range(1,7):
            for w in itertools.permutations(range(1,n+1)):
                for p in partitions(n): yield 'perm x partition',(p,w)
    else:
        # n=4: every word over 0..5 with every composition of 4; n=5: every word over 0..6 with partitions 5 and 2+2+1
        comp=lambda n:[()] if n==0 else [(k,)+r for k in range(1,n+1) for r in comp(n-k)]
        for w in P(range(6),repeat=4):
            for p in comp(4): yield 'n=4 all words',(p,w)
        for w in P(range(7),repeat=5):
            for p in ((5,),(1,2,2)): yield 'n=5 all words',(p,w)
if sys.argv[1] in '01':
    cnt=collections.Counter()
    for kind,v in ins(int(sys.argv[1])):
        k,r,*_=run(ck,v);j=judge(v);cnt[kind,j,text(r)]+=1
        if k!='result' or (r==YES)!=j: print('DISAGREE',text(v),j,r)
    for k,c in sorted(cnt.items(),key=str): print(*k,c,sep='\t')
else:
    good=[];bad=[]
    for n in range(1,6):
        for w in itertools.permutations(range(1,n+1)):
            for p in partitions(n): (good if judge((p,w)) else bad).append((p,w))
    random.seed(340);bad=random.sample(bad,250)
    for n in range(1,4):
        for w in itertools.product(range(n+2),repeat=n):
            for p in partitions(n):
                if not judge((p,w)):bad.append((p,w))
    bad+=[((0,1),(1,)),((1,0),(1,)),((),()),((1,),(1,()))]
    good+=[(p[::-1],w) for p,w in good if len(p)>1]
    wrong=[(v,False) for v in bad]+[(v,True) for v in good]
    print('panel',len(good),'right',len(bad),'wrong')
    alive=[];n=0
    for d,x in ck['definitions'].items():
        for s,nd in x['sites'].items():
            ms=[]
            if nd[0]=='literal' and nd[1][0]=='n': ms=[['literal',q] for q in('n0','n1','n2') if q!=nd[1]]
            if nd[0]=='prim' and nd[1]!='compare': ms=[['prim','sub' if nd[1]=='add' else 'add',nd[2]]]
            if nd[0]=='case_of' and nd[3]: ms=[nd[:3]+[[[t,nd[3][0][1]]]+nd[3][1:]]+nd[4:] for t in range(3) if t not in [a[0] for a in nd[3]]]
            for m in ms:
                n+=1;c2=copy.deepcopy(ck);c2['definitions'][d]['sites'][s]=m;hit=None
                for v,j in wrong:
                    try:r=run(c2,v,W=60000)[1]
                    except Exception as e:r='crash'
                    if (r==YES)!=j: hit=v;break
                if hit is None: alive.append((d,s,nd,m))
    print('mutants',n,'caught',n-len(alive));[print('ALIVE',*a) for a in alive]
