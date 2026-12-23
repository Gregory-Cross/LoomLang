"""Two independent fixed-polyomino censuses. No third-party modules."""
import collections, json
from pathlib import Path
DIR=((0,1),(0,-1),(1,0),(-1,0))
def nb(p):
    return [(p[0]+dx,p[1]+dy) for dx,dy in DIR]
def allowed(p):
    return p[1]>0 or p[1]==0 and p[0]>=0
def norm(S):
    a=min(x for x,y in S);b=min(y for x,y in S)
    return tuple(sorted((x-a,y-b) for x,y in S))
def keyA(s):
    S=set(s);m=sum(v in S for p in S for v in nb(p))//2
    c=0
    for r in S:
        rest=S-{r}
        if not rest:continue
        seen={next(iter(rest))}; todo=list(seen)
        while todo:
            for v in nb(todo.pop()):
                if v in rest-seen:seen.add(v);todo.append(v)
        c+=seen!=rest
    return (4*len(S)-2*m,c)
def keyB(s):
    p=sum((x+dx,y+dy) not in s for x,y in s for dx,dy in DIR)
    c=0
    for r in s:
        groups=[{v} for v in s if v!=r]
        # Pairwise edge inspection and merging, not reachability.
        for i,u in enumerate(s):
            if u==r:continue
            for v in s[i+1:]:
                if v==r or abs(u[0]-v[0])+abs(u[1]-v[1])!=1:continue
                a=next(g for g in groups if u in g); b=next(g for g in groups if v in g)
                if a is not b:a.update(b);groups.remove(b)
        c+=len(groups)>1
    return p,c
def census():
    a=[set() for _ in range(10)]; b=[set() for _ in range(10)]
    nodes=0
    def visit(s,u,f):
        nonlocal nodes
        nodes+=1
        assert nodes<=20000,'A CAPPED'
        shape=norm(s); assert shape not in a[len(s)]
        a[len(s)].add(shape)
        if len(s)==9:return
        u=list(u); f=set(f)
        while u:
            x=u.pop(); ss=s|{x}
            new=[v for v in nb(x) if allowed(v) and v not in ss and v not in u and v not in f]
            visit(ss,u+new,f)
            f.add(x)
    visit({(0,0)},[(1,0),(0,1)],set())
    b[1].add(((0,0),)); attempts=0
    for n in range(1,9):
        for s in b[n]:
            for p in s:
                for v in nb(p):
                    attempts+=1;assert attempts<=300000,'B CAPPED'
                    if v not in s:b[n+1].add(norm(s+(v,)))
    totals=[0,1,2,6,19,63,216,760,2725,9910]
    tables={}
    for n in range(1,10):
        assert a[n]==b[n] and len(a[n])==totals[n]
        t1=collections.Counter(map(keyA,a[n]));t2=collections.Counter(map(keyB,b[n]))
        assert t1==t2
        assert all(keyA(s)==keyB(s) for s in a[n])
        tables[n]=[[p,c,k] for (p,c),k in sorted(t1.items())]
        shapes=sorted(a[n]);rows=[]
        for s in shapes:
            p,c=keyA(s);rows.append([p,c,sorted(10*y+x for x,y in s)])
        for start in range(0,len(rows),3000):
            Path(f'CERT-{n}-{start//3000}.json').write_text(json.dumps(rows[start:start+3000],separators=(',',':'))+'\n')
        print(n,len(a[n]),len(t1),tables[n],flush=True)
    assert tables[6]==[[10,0,2],[12,1,4],[12,2,36],[14,2,8],[14,3,84],[14,4,82]]
    print('A visited',nodes,'B contacts',attempts)
    Path('TABLES.json').write_text(json.dumps(tables,indent=1)+'\n')
if __name__=='__main__':census()
