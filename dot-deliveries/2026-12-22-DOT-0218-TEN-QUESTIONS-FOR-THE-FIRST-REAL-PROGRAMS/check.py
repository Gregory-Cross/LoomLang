"""Independent, finite arithmetic controls; no repository imports/runs."""
from itertools import product, combinations
from collections import Counter
from math import comb

def forest_finder(n):
    # Roots 0 and 1; each other vertex chooses a different parent.
    domains = [[u for u in range(n) if u != v] for v in range(2,n)]
    hist = Counter()
    tries = 0
    for parents in product(*domains):
        tries += 1
        roots = [0,1]
        ok = True
        for u in range(2,n):
            v = u
            seen = set()
            while v >= 2:
                if v in seen:
                    ok = False
                    break
                seen.add(v)
                v = parents[v-2]
            if not ok:
                break
            roots.append(v)
        if ok:
            hist[roots.count(0)] += 1
    return tries, tuple(hist[k] for k in range(1,n))

def forest_certificate(n):
    # Allocate n-2 labelled nonroots between the root sets, then two trees.
    def trees(s):
        return 1 if s <= 2 else s**(s-2)
    return tuple(comb(n-2,k-1)*trees(k)*trees(n-k) for k in range(1,n))

def forest_paper():
    h = [0,0,0]
    tries = 0
    for a in range(4):
        for b in range(4):
            tries += 1
            if a == 2 or b == 3 or (a,b)==(3,2):
                continue
            r2 = b if a == 3 else a
            r3 = a if b == 2 else b
            k = 1 + (r2==0) + (r3==0)
            h[k-1] += 1
    return tries,tuple(h)

def necklace_finder(n):
    h = Counter()
    for w in product((0,1),repeat=n):
        rotations = [w[d:]+w[:d] for d in range(n)]
        if w != min(rotations):
            continue
        d = len(set(rotations))  # orbit size equals least period
        h[sum(w),d] += 1
    return h

def necklace_certificate(maxn):
    # Compute primitive labelled-word counts in ascending length, not orbit reps.
    p = {}
    table = {}
    for n in range(1,maxn+1):
        for k in range(n+1):
            terms = [(d,k*d//n) for d in range(1,n)
                     if n%d==0 and (k*d)%n==0]
            p[n,k] = comb(n,k)-sum(p[t] for t in terms)
            assert p[n,k]>=0 and p[n,k]%n==0
            for d in range(1,n+1):
                if n%d==0 and (k*d)%n==0:
                    count = p[d,k*d//n]//d
                    if count:
                        table.setdefault(n,Counter())[k,d] = count
    return table

def necklace_paper():
    h = [0,0]
    def enc(a,b,c,d):
        return 2*(2*(2*a+b)+c)+d
    for a,b,c,d in product((0,1),repeat=4):
        if a+b+c+d != 2:
            continue
        w=enc(a,b,c,d)
        rs=(enc(b,c,d,a),enc(c,d,a,b),enc(d,a,b,c))
        if w>min(rs):
            continue
        h[0 if w==rs[1] else 1]+=1
    return tuple(h)

def affine_finder(q):
    # Literal point-set census. For q=3 use paper sum criterion; for q=5
    # check all remaining points relative to the first two by determinant.
    points=[(x,y) for x in range(q) for y in range(q)]
    lines=[]
    tries=0
    for ids in combinations(range(q*q),q):
        tries += 1
        p=[points[i] for i in ids]
        if q==3:
            ok=all(sum(u[k] for u in p)%q==0 for k in (0,1))
        else:
            (x0,y0),(x1,y1)=p[:2]
            ok=all(((x-x0)*(y1-y0)-(y-y0)*(x1-x0))%q==0
                   for x,y in p[2:])
        if ok:
            lines.append(ids)
    return tries,set(lines)

def affine_certificate(q):
    # Different representation: vertical intercepts and nonvertical slope/intercept.
    lines={tuple(q*x+y for y in range(q)) for x in range(q)}
    for a in range(q):
        for b in range(q):
            lines.add(tuple(q*x+(a*x+b)%q for x in range(q)))
    return lines

def pair_check(lines,q):
    h=Counter(pair for line in lines for pair in combinations(line,2))
    assert len(h)==comb(q*q,2)
    assert set(h.values())=={1}
    return len(h)

def affine_paper():
    points=[(x,y) for x in range(3) for y in range(3)]
    out=[]
    for i,j,k in product(range(9),repeat=3):
        if i<j<k:
            u,v,w=[points[z] for z in (i,j,k)]
            def rem3(s): return s-6 if s>=6 else s-3 if s>=3 else s
            if rem3(u[0]+v[0]+w[0])==rem3(u[1]+v[1]+w[1])==0:
                out.insert(0,(i,j,k))
    return len(out),set(out)

if __name__=="__main__":
    ftries = 0
    hand_forest=(3,2,3)
    assert forest_paper()==(16,hand_forest)
    for n in range(4,8):
        tries,f=forest_finder(n)
        ftries+=tries
        c=forest_certificate(n)
        assert f==c,(n,f,c)
        assert sum(f)==2*n**(n-3)
        print("forest",n,"tries",tries,"hist",f,"total",sum(f))
    # Same mathematical answer as paper; no claim that trace equals model.
    assert forest_finder(4)[1]==hand_forest
    cert=necklace_certificate(12)
    assert necklace_paper()==(1,1)
    ntries=0
    ncells=0
    for n in range(1,13):
        h=necklace_finder(n)
        assert h==cert[n],(n,h,cert[n])
        ntries+=2**n
        ncells+=len(h)
        print("necklace",n,"words",2**n,"nonzero_cells",len(h),"classes",sum(h.values()))
    assert (cert[4][2,2],cert[4][2,4])==(1,1)
    assert (cert[6][2,3],cert[6][2,6])==(1,2)
    atrys=0
    pair_total=0
    pcount,plines=affine_paper()
    assert pcount==12
    for q in (3,5):
        tries,actual=affine_finder(q)
        expected=affine_certificate(q)
        assert actual==expected
        assert len(actual)==q*(q+1)
        checked_pairs=pair_check(actual,q)
        atrys+=tries
        pair_total+=checked_pairs
        print("affine",q,"subsets",tries,"lines",len(actual),"pair inc",checked_pairs)
        if q==3:
            assert actual==plines
            print("affine paper triples",sorted(actual))
    print("three families checked:",ftries,"parent maps,",ntries,"binary words,",ncells,
          "nonzero period cells,",atrys,"point subsets,",pair_total,"pair keys")
    print("paper candidate visits 16+16+729 separate from optimized enumerations")
    print("PASS; mathematical outputs only; no Loom/native execution")
