"""Planar claims with every rotation system tried at random: SHOWN only if each component has genus 0 (own count).
usage: planar71.py AUTHOR_FOLDER_0371 COUNT [--plant]"""
import sys,random,json,itertools; sys.path.insert(0,sys.argv[1]); from e3 import *; import gallery
from collections import Counter
R=random.Random(71)
def evidence(n,E,rot,cheat=None):
    m=len(E); tail=[E[d//2][d%2] for d in range(2*m)]; pos={d:i for r in rot for i,d in enumerate(r)}
    nxt=lambda d:(lambda t:rot[tail[t]][(pos[t]+1)%len(rot[tail[t]])])(d^1)
    faces=[];seen={}
    for d in range(2*m):
        if d in seen: continue
        f=[];x=d
        while x not in seen: seen[x]=(len(faces),len(f)); f.append(x); x=nxt(x)
        faces.append(f)
    forest=[None]*n; comp=[None]*n
    for r in range(n):
        if forest[r]: continue
        forest[r]=[r,0,m]; q=[r]
        for v in q:
            for i,e in enumerate(E):
                if v in e:
                    w=e[0]+e[1]-v
                    if not forest[w]: forest[w]=[r,forest[v][1]+1,i]; q.append(w)
    ok=True
    for r in {f[0] for f in forest}:
        V=sum(f[0]==r for f in forest); e=sum(forest[a][0]==r for a,b in E); F=sum(forest[tail[f[0]]][0]==r for f in faces) if e else 1
        ok&= V-e+F==2
    if cheat=='root' : # claim one more component: a leaf becomes its own root
        v=R.randrange(n); forest[v]=[v,0,m]
    if cheat=='split' and faces:
        f=R.choice(faces)
        if len(f)>1:
            k=R.randrange(1,len(f)); faces.remove(f); faces+= [f[:k],f[k:]]
            for i,g in enumerate(faces):
                for j,d in enumerate(g): seen[d]=(i,j)
    darts=[[tail[d],pos[d],*seen[d],d^1] for d in range(2*m)]
    return dict(rotations=rot,darts=darts,faces=faces,forest=forest),ok
K5=list(itertools.combinations(range(5),2)); K33=[(a,b) for a in range(3) for b in range(3,6)]; T=[(0,1),(1,2),(2,0)]
sh=lambda E,k:[(a+k,b+k) for a,b in E]
graphs={'K5':(5,K5),'K33':(6,K33),'K5+3 points':(8,K5),'K5 beside triangle':(8,K5+sh(T,5)),'K33 beside 2 edges':(10,K33+[(6,7),(8,9)]),
 'K4':(4,list(itertools.combinations(range(4),2))),'K5 less an edge':(5,K5[1:]),'triangle, double edge, point':(4,T+[(0,1)]),'two triangles':(6,T+sh(T,3)),'theta':(2,[(0,1)]*3)}
P={}; 
for name,(n,E) in graphs.items():
    c=Counter()
    for i in range(int(sys.argv[2])):
        rot=[[] for _ in range(n)]
        for d in range(2*len(E)): rot[E[d//2][d%2]].append(d)
        for r in rot: R.shuffle(r)
        ch=R.choice([None,None,'root','split']); ev,ok=evidence(n,E,rot,ch)
        doc,exp=gallery.make_start('planarity',{'question':{'n':n,'edges':[list(e) for e in E],'claim':'planar'},'evidence':ev},10**9,10**9)
        if not P: P['p'],v,_,_=from_doc(doc)
        else: v=decode(doc['pool'],doc['admissions'][doc['offered'][0]])
        r=P['p'].run(v); shown=r[0]=='result' and show(r[1])==exp
        if '--plant' in sys.argv: ok=not ok
        kind=('own' if not ch else ch,'genus 0' if ok else 'not','SHOWN' if shown else 'no'); c[kind]+=1
        if shown and not ok: c['FALSE SHOWN']+=1
        if not ch and ok and not shown: c['TRUE NOT SHOWN']+=1
    print(name,dict(c))
