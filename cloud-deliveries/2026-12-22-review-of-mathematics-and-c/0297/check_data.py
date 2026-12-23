"""Certificates, table and block formula against my own box enumeration.
usage: python3 -I check_data.py DELIVERY_FOLDER DUMP   (DUMP = output of ./boxes 9 0 dump)
Also free counts by perimeter, tree marginal, and planted faults."""
import json,sys,glob,collections
D,dump=sys.argv[1:3]
mine=collections.defaultdict(dict)
for l in open(dump):
    if l[0]=='S':
        n,p,c,*s=map(int,l.split()[1:]);mine[n][tuple(sorted(s))]=(p,c)
def load(n):return [r for f in sorted(glob.glob(f'{D}/CERT-{n}-*.json')) for r in json.load(open(f))]
def same(rows,n):
    if len(rows)!=len({tuple(r[2]) for r in rows}):return 'repeated shape'
    d={tuple(r[2]):(r[0],r[1]) for r in rows}
    if d.keys()!=mine[n].keys():return 'shape sets differ'
    return 'equal' if d==mine[n] else 'statistic differs'
T=json.load(open(f'{D}/TABLES.json'))
tot=0
for n in range(1,10):
    R=load(n);tot+=len(R);t=collections.Counter(mine[n].values())
    assert [[p,c,k] for (p,c),k in sorted(t.items())]==T[str(n)]
    print(n,len(R),same(R,n),'table equal; trees',sum(k for (p,c),k in t.items() if p==2*n+2))
print('rows in all',tot)
R=load(5)
a=[list(r) for r in R];a[3][1]+=1;print('plant wrong cut count:',same(a,5))
print('plant omitted row:',same(R[1:],5));print('plant repeated row for another:',same(R[1:]+[R[1]],5))
a=[list(r) for r in R];a[0][2]=[0,1,2,3,14];print('plant disconnected shape:',same(a,5))
# blocks: own check of p(G)=sum p(B)-4(b-1) and sum|B|=n+b-1; blocks by the relation "two edges in a common simple cycle",
# found by removing one cell at a time (edges uv, uw are together iff v,w stay connected without u).
def nb(v):return (v+1,v-1,v+10,v-10) 
def blocks(s):
    s=set(s);E=[(u,v) for u in s for v in ((u+1) if u%10<9 else -9,u+10) if v in s]
    assert E
    g={e:e for e in E}
    def f(e):
        while g[e]!=e:e=g[e]
        return e
    for u in s:
        lab={}
        for v in s-{u}:
            if v in lab:continue
            st=[v];lab[v]=v
            while st:
                x=st.pop()
                for y in ([x+1] if x%10<9 else [])+([x-1] if x%10 else [])+[x+10,x-10]:
                    if y in s and y!=u and y not in lab:lab[y]=v;st.append(y)
        at=[(e,lab[e[0]+e[1]-u]) for e in E if u in e]
        for i,(e,x) in enumerate(at):
            for h,y in at[:i]:
                if x==y:g[f(e)]=f(h)
    B=collections.defaultdict(set)
    for e in E:B[f(e)]|=set(e)
    return list(B.values()),E,g,f
bad=k=0
for n in range(2,10):
    for s,(p,c) in mine[n].items():
        B,E,g,f=blocks(s);b=len(B);k+=1
        m=collections.Counter(f(e) for e in E)
        sp=sum(4*len(V)-2*m[r] for r,V in zip(dict.fromkeys(f(e) for e in E),B))
        cut=sum(v>1 for v in collections.Counter(x for V in B for x in V).values())
        bad+=(sum(map(len,B))!=n+b-1)or(sp-4*(b-1)!=p)or(cut!=c)
print('block identities and cut cells = cells in two blocks:',k,'shapes, bad',bad)
for n in range(1,10):
    seen=set();fr=collections.Counter();fc=0
    for s,(p,c) in mine[n].items():
        if s in seen:continue
        P=[(x%10,x//10) for x in s];orb=set()
        for q in range(8):
            Q=[(a if q&1 else -a,b if q&2 else -b) for a,b in P];Q=[(b,a) for a,b in Q] if q&4 else Q
            mx=min(a for a,b in Q);my=min(b for a,b in Q);orb.add(tuple(sorted(10*(b-my)+a-mx for a,b in Q)))
        assert all(mine[n][o]==(p,c) for o in orb) and 8%len(orb)==0
        seen|=orb;fr[p]+=1
    print('free',n,sum(fr.values()),'by perimeter',sorted(fr.items()))
for n in range(1,10):
    f=collections.Counter()
    for p,c in mine[n].values():f[p]+=1
    print('fixed',n,'by perimeter',sorted(f.items()))
