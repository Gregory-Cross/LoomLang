import json,glob,sys; from e3 import *
d=json.load(open(glob.glob(sys.argv[1]+'/raw/cycle-draw.start.json')[0])); P,v,W,C=from_doc(d); print('cycle-draw',show(v),P.run(v)[:3])
print('endProof example',P.run((((1,1,()),),((2,0,1),),0,2))[:3])
L=[(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
def end(b):
    for a,c,e in L:
        if b[a] and b[a]==b[c]==b[e]: return b[a]
    return 3 if 0 not in b else 0
s0=(0,)*9; idx={s0:0}; q=[s0]; mv=[]
for b in q:
    m=[]
    if not end(b):
        p=1 if b.count(1)==b.count(2) else 2
        for i in range(9):
            if not b[i]:
                c=b[:i]+(p,)+b[i+1:]
                if c not in idx: idx[c]=len(q); q.append(c)
                m.append(idx[c])
    mv.append(sorted(m))
n=len(q); lab=[0]*n; rk=[0]*n; ch=[n]*n; rows=[]
for i in range(n-1,-1,-1):
    b=q[i]; e=end(b); p=1 if b.count(1)==b.count(2) else 2
    if e: lab[i]=e; continue
    win=[j for j in mv[i] if lab[j]==p]; dr=[j for j in mv[i] if lab[j]==3]
    if win: k=min(win,key=lambda j:rk[j]); lab[i]=p; rk[i]=rk[k]+1; ch[i]=mv[i].index(k)
    elif dr: lab[i]=3; ch[i]=mv[i].index(dr[0])
    else: lab[i]=3-p; rk[i]=1+max(rk[j] for j in mv[i])
for i,b in enumerate(q): rows.append((1 if b.count(1)==b.count(2) else 2,end(b),tuple(mv[i])))
print(n,sum(map(len,mv)),'label',lab[0])
for c in (1,2,3):
    r=P.run((tuple(rows),tuple(zip(lab,rk,ch)),0,c)); print('claim',c,r)
