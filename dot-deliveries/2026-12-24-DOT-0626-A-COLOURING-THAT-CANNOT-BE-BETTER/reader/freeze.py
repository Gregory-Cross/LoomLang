"""Make case data and expected classifications from independent construction.
No checker is imported or executed here."""
import random, json, pathlib, copy, hashlib
D=pathlib.Path(__file__).parent
SEED=62620261224
rng=random.Random(SEED)
cases=[]
def emit(name,n,k,rows,colours,clique,expected):
    cases.append(dict(name=name, data=[n,k,copy.deepcopy(rows),list(colours),list(clique)], expected=expected))
def edge(a,i,j):
    a[i][j]=a[j][i]=1
for i in range(120):
    n=rng.randrange(4,17)
    k=rng.randrange(2,n)
    cols=list(range(k))+[rng.randrange(k) for _ in range(n-k)]
    a=[[0]*n for _ in range(n)]
    for u in range(n):
        for v in range(u+1,n):
            if cols[u]!=cols[v] and ((u<k and v<k) or rng.randrange(2)):
                edge(a,u,v)
    C=list(range(k))
    emit(f'constructive-{i}-valid',n,k,a,cols,C,1)
    # Single category defects, chosen cyclically before any checker runs.
    b=copy.deepcopy(a); cc=cols[:]; cl=C[:]
    mode=i%8
    if mode==0:
        cc.pop(); exp=2
    elif mode==1:
        b[0][0]=1; exp=3
    elif mode==2:
        b[0][1]=0; exp=3
    elif mode==3:
        cc[0]=k; exp=4
    elif mode==4:
        cc[0]=cc[1]; exp=4
    elif mode==5:
        cl[-1]=n; exp=5
    elif mode==6:
        cl[-1]=cl[-2]; exp=5
    else:
        b[0][1]=b[1][0]=0; exp=5
    emit(f'constructive-{i}-wrong-{mode}',n,k,b,cc,cl,exp)
for i in range(80):
    n=rng.randrange(4,17)
    a=[[0]*n for _ in range(n)]
    for u in range(n):
        for v in range(u+1,n):
            if rng.randrange(2): edge(a,u,v)
    # One randomly selected absent edge guarantees that the full clique claim fails.
    u,v=rng.sample(range(n),2); a[u][v]=a[v][u]=0
    emit(f'arbitrary-{i}-false-full-clique',n,n,a,range(n),range(n),5)
# Independent control: triangle + vertex attached only at 0. Exact value 3.
a=[[0]*4 for _ in range(4)]
for u,v in [(0,1),(1,2),(0,2),(0,3)]: edge(a,u,v)
emit('own-triangle-leaf-valid',4,3,a,[0,1,2,1],[0,1,2],1)
emit('own-triangle-leaf-wrong-clique',4,3,a,[0,1,2,1],[0,1,3],5)
emit('own-triangle-leaf-wrong-colour',4,3,a,[0,0,2,1],[0,1,2],4)
# C5: a demonstrated proper three-colouring and a wrong clique witness.
a=[[0]*5 for _ in range(5)]
for u in range(5): edge(a,u,(u+1)%5)
emit('own-c5-three-colours-but-no-triangle',5,3,a,[0,1,0,1,2],[0,1,2],5)
emit('own-empty',0,0,[],[],[],1)
# Encode both formats at freeze time. Malformed mutations remain malformed.
records=[]
for case in cases:
    n,k,a,cols,cl=case['data']
    for fmt in ('plain','packed'):
        rows=a if fmt=='plain' else [sum(bit<<j for j,bit in enumerate(row)) for row in a]
        records.append(dict(name=case['name'],format=fmt,expected=case['expected'],data=[n,k,rows,cols,cl]))
out=dict(seed=SEED,draws=200,constructive=120,arbitrary=80,case_pairs=len(cases),records=records)
p=D/'FROZEN.json'; p.write_text(json.dumps(out,sort_keys=True,indent=1)+'\n')
(D/'FROZEN.sha256').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  FROZEN.json\n')
print('frozen',len(cases),'paired cases',len(records),'records')
