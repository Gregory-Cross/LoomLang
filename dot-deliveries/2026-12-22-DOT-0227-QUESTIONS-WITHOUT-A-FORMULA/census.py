"""Bounded independent desk enumerations. Only standard Python; no project imports."""
import itertools as I
import collections as C
import json, time, sys

LIMIT = 2_000_000

def add(result, key):
    result[tuple(key)] += 1

def tree_edges(n):
    """All n-1-edge selections; reach distances from each root."""
    r=C.Counter(); candidates=0
    for es in I.combinations(I.combinations(range(n),2), n-1):
        candidates+=1
        a=[set() for _ in range(n)]
        for u,v in es: a[u].add(v); a[v].add(u)
        dist=[]
        for u in range(n):
            d={u:0}; q=[u]
            for v in q:
                for w in a[v]:
                    if w not in d: d[w]=d[v]+1; q.append(w)
            if len(d)!=n: break
            dist.extend(d[v] for v in range(u+1,n))
        else: add(r,(sum(len(ns)==1 for ns in a),max(dist),sum(dist)))
    return candidates,r

def tree_words(n):
    """Prüfer decoder; Floyd distance closure on the decoded tree."""
    r=C.Counter(); candidates=0
    for word in I.product(range(n), repeat=n-2):
        candidates+=1
        deg=[1+word.count(v) for v in range(n)]
        leaf=sum(v==1 for v in deg)
        d=[[0 if u==v else n for v in range(n)] for u in range(n)]
        for v in word:
            u=next(i for i,x in enumerate(deg) if x==1)
            d[u][v]=d[v][u]=1
            deg[u]=0; deg[v]-=1
        u,v=(i for i,x in enumerate(deg) if x==1)
        d[u][v]=d[v][u]=1
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    d[i][j]=min(d[i][j], d[i][k]+d[k][j])
        pairs=[d[i][j] for i in range(n) for j in range(i+1,n)]
        add(r,(leaf,max(pairs),sum(pairs)))
    return candidates,r

OFF=((0,1),(1,0),(0,-1),(-1,0))
def adj(p):
    return [(p[0]+a,p[1]+b) for a,b in OFF]

def poly_boxes(n):
    """Enumerate true bounding rectangles and exact occupancy masks."""
    r=C.Counter(); candidates=0
    def connected(s):
        seed=next(iter(s)); seen={seed}; work=[seed]
        while work:
            p=work.pop()
            for a in adj(p):
                if a in s and a not in seen:
                    seen.add(a); work.append(a)
        return len(seen)==len(s)
    for w in range(1,n+1):
        for h in range(1,n+2-w):
            for cells in I.combinations(I.product(range(w),range(h)),n):
                candidates+=1
                s=set(cells)
                xs,ys=zip(*s)
                if min(xs)!=0 or min(ys)!=0 or max(xs)!=w-1 or max(ys)!=h-1: continue
                if not connected(s): continue
                add(r,(sum(v not in s for p in s for v in adj(p)),
                       sum(not connected(s-{p}) for p in s)))
    return candidates,r

def poly_growth(n):
    """All connected normalized growth; perimeter by pairs; cut by component merging."""
    shapes={frozenset({(0,0)})}; generated=1
    for _ in range(1,n):
        nxt=set()
        for shape in shapes:
            for p in shape:
                for q in adj(p):
                    if q in shape: continue
                    union=shape|{q}; generated+=1
                    x0=min(x for x,y in union); y0=min(y for x,y in union)
                    nxt.add(frozenset((x-x0,y-y0) for x,y in union))
        shapes=nxt
    r=C.Counter()
    for shape in shapes:
        pairs=[(p,q) for p,q in I.combinations(shape,2)
               if abs(p[0]-q[0])+abs(p[1]-q[1])==1]
        cut=0
        for p in shape:
            sets=[{q} for q in shape if p!=q]
            for u,v in pairs:
                if p in (u,v): continue
                a=next(i for i,s in enumerate(sets) if u in s)
                b=next(i for i,s in enumerate(sets) if v in s)
                if a!=b:
                    merged=sets[a]|sets[b]
                    sets=[s for i,s in enumerate(sets) if i not in (a,b)]+[merged]
            cut+=len(sets)>1
        add(r,(4*n-2*len(pairs),cut))
    return generated,r

def partitions_blocks(seq):
    if not seq: yield (); return
    x,*rest=seq
    for k in range(len(rest)+1):
        for b in I.combinations(rest,k):
            for p in partitions_blocks(tuple(y for y in rest if y not in b)):
                yield ((x,*b),)+p

def partition_arcs(n):
    r=C.Counter(); candidates=0
    for p in partitions_blocks(tuple(range(n))):
        candidates+=1
        arcs=[(a,b) for block in p for a,b in zip(block,block[1:])]
        crosses=sum(a<c<b<d or c<a<d<b for (a,b),(c,d) in I.combinations(arcs,2))
        add(r,(*sorted(map(len,p)),crosses))
    return candidates,r

def rgs(n, seq=(0,)):
    if len(seq)==n: yield seq; return
    for j in range(max(seq)+2): yield from rgs(n,(*seq,j))

def partition_scan(n):
    r=C.Counter(); candidates=0
    for seq in rgs(n):
        candidates+=1
        last={}; crossing=0
        # At each new arc (a,b), count arcs already closed strictly between a and b
        # that started earlier than a, equivalently with c<a<d<b.
        closed=[]
        for b,label in enumerate(seq):
            if label in last:
                a=last[label]
                crossing+=sum(c<a<d for c,d in closed)
                closed.append((a,b))
            last[label]=b
        add(r,(*sorted(C.Counter(seq).values()),crossing))
    return candidates,r

def affine_triples(q,k):
    r=C.Counter(); candidates=0
    for pts in I.combinations(I.product(range(q),repeat=2),k):
        candidates+=1
        triples=sum(((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))%q==0
                    for a,b,c in I.combinations(pts,3))
        # Equal direction iff cross product zero. No modular inverse.
        dirs=[]
        for (x,y),(u,v) in I.combinations(pts,2):
            dx=u-x; dy=v-y
            if all((dx*b-dy*a)%q!=0 for a,b in dirs): dirs.append((dx,dy))
        add(r,(triples,len(dirs)))
    return candidates,r

def row_sets(q,x,left):
    if x==q:
        if left==0: yield ()
        return
    for m in range(max(0,left-(q-x-1)*q),min(q,left)+1):
        for row in I.combinations(range(q),m):
            for rest in row_sets(q,x+1,left-m):
                yield tuple((x,y) for y in row)+rest

def affine_lines(q,k):
    r=C.Counter(); candidates=0
    # Explicit points on vertical or slope-m lines for all q+1 directions.
    groups=[[{(b,y) for y in range(q)} for b in range(q)]]
    groups += [[{(x,(m*x+b)%q) for x in range(q)} for b in range(q)] for m in range(q)]
    for pts0 in row_sets(q,0,k):
        pts=set(pts0); candidates+=1; triples=dirs=0
        for lines in groups:
            hits=[len(line & pts) for line in lines]
            dirs+=max(hits)>=2
            triples+=sum(h*(h-1)*(h-2)//6 for h in hits)
        add(r,(triples,dirs))
    return candidates,r

def perm_words(n):
    r=C.Counter(); candidates=0
    for word in I.permutations(range(n)):
        candidates+=1
        inv=sum(word[i]>word[j] for i in range(n) for j in range(i+1,n))
        maj=sum(i+1 for i in range(n-1) if word[i]>word[i+1])
        if inv!=maj: continue
        rest=set(range(n)); lengths=[]
        while rest:
            u=min(rest); length=0
            while u in rest:
                rest.remove(u); length+=1; u=word[u]
            lengths.append(length)
        add(r,sorted(lengths))
    return candidates,r

def cycles(seq):
    if not seq: yield (); return
    x,*rest=seq
    for k in range(len(rest)+1):
        for picked in I.combinations(rest,k):
            for order in I.permutations(picked):
                for tail in cycles(tuple(v for v in rest if v not in picked)):
                    yield ((x,*order),)+tail

def perm_cycles(n):
    r=C.Counter(); candidates=0
    for cs in cycles(tuple(range(n))):
        candidates+=1
        word=[None]*n
        for c in cs:
            for a,b in zip(c,c[1:]+c[:1]): word[a]=b
        # Count inversions when inserting value into sorted prefix.
        prefix=[]; inv=0; desc=set()
        for pos,x in enumerate(word):
            inv+=sum(v>x for v in prefix); prefix.append(x)
            if pos and word[pos-1]>x: desc.add(pos)
        if inv==sum(desc): add(r,sorted(map(len,cs)))
    return candidates,r

def magma_tables(n):
    r=C.Counter(); candidates=0
    es=list(I.combinations(range(n),2))
    for vs in I.product(range(n),repeat=len(es)):
        candidates+=1
        t=[[i if i==j else -1 for j in range(n)] for i in range(n)]
        for (u,v),x in zip(es,vs): t[u][v]=t[v][u]=x
        if not all(t[x][t[y][z]]==t[t[x][y]][t[x][z]] for x,y,z in I.product(range(n),repeat=3)): continue
        if all(t[t[x][y]][z]==t[x][t[y][z]] for x,y,z in I.product(range(n),repeat=3)): continue
        add(r,sorted(len(set(row)) for row in t))
    return candidates,r

def fibers(seq,labels):
    if labels==1: yield (seq,); return
    for k in range(len(seq)+1):
        for picked in I.combinations(seq,k):
            for tail in fibers(tuple(x for x in seq if x not in picked),labels-1):
                yield (picked,)+tail

def magma_fibers(n):
    r=C.Counter(); candidates=0
    for fs in fibers(tuple(I.combinations(range(n),2)),n):
        candidates+=1
        # Build left translations from pair memberships (with forced diagonal).
        maps=[tuple(x if x==y else next(k for k,f in enumerate(fs) if tuple(sorted((x,y))) in f)
                    for y in range(n)) for x in range(n)]
        # Every left translation must preserve each labeled unordered pair and its image;
        # diagonal follows from idempotence. 
        if any(maps[x][v]!=maps[maps[x][a]][maps[x][b]]
               for v,f in enumerate(fs) for a,b in f for x in range(n)): continue
        # Associativity is composition L_x L_y = L_{x*y} as functions.
        if all(tuple(maps[x][z] for z in maps[y])==maps[maps[x][y]]
               for x in range(n) for y in range(n)): continue
        add(r,sorted(len(set(m)) for m in maps))
    return candidates,r

CASES={
'T':[(n,) for n in (4,5,6)],
'Y':[(n,) for n in (3,4,5,6)],
'S':[(n,) for n in (4,5,6,7)],
'A':[(2,3),(3,5),(5,5)],
'P':[(n,) for n in (3,5,6,7)],
'M':[(n,) for n in (2,3,4)],
}
METHODS={'T':(tree_edges,tree_words),'Y':(poly_boxes,poly_growth),
         'S':(partition_arcs,partition_scan),'A':(affine_triples,affine_lines),
         'P':(perm_words,perm_cycles),'M':(magma_tables,magma_fibers)}

def main():
    rows=[]
    for name,cases in CASES.items():
        for args in cases:
            res=[]
            for fun in METHODS[name]:
                start=time.perf_counter()
                n,r=fun(*args)
                assert n<=LIMIT, (name,args,n)
                elapsed=time.perf_counter()-start
                res.append((n,r,elapsed))
            (n1,r1,t1),(n2,r2,t2)=res
            assert r1==r2, (name,args,r1,r2)
            out={'id':name,'args':args,'generated':[n1,n2],
                 'kept':sum(r1.values()),'strata':len(r1),
                 'methods':[fun.__name__ for fun in METHODS[name]],
                 'seconds':[round(t,6) for t in (t1,t2)],
                 'table':[{'key':k,'count':v} for k,v in sorted(r1.items())]}
            rows.append(out)
            print(name,args,n1,n2,out['kept'],out['strata'],out['seconds'],flush=True)
    # Independent hand controls specified in SELECTION.md before run.
    by={(r['id'],tuple(r['args'])):{tuple(t['key']):t['count'] for t in r['table']} for r in rows}
    assert by['T',(4,)]=={(3,2,9):4,(2,3,10):12}
    assert by['Y',(3,)]=={(8,1):6}
    assert sum(v for k,v in by['S',(4,)].items() if k[-1]==1)==1
    assert sum(by['S',(4,)].values())==15
    assert by['A',(2,3)]=={(0,3):4}
    assert by['P',(3,)]=={(1,1,1):1,(1,2):2,(3,):1}
    assert by['M',(2,)]=={}
    with open(sys.argv[1],'w',encoding='utf-8') as f: json.dump(rows,f,sort_keys=True,indent=2); f.write('\n')
    print('All 21 tables matched; all 6 hand controls matched.')

if __name__=='__main__': main()
