"""Healthy value-only arithmetic transcription of candidate C, no native run."""
from collections import Counter
from itertools import product
from random import Random

B = 1 << 32
MASK = B-1

def value(a):
    return sum(v << (32*i) for i,v in enumerate(a))

def words(a):
    assert a >= 0
    out = []
    while a:
        out.append(a & MASK)
        a >>= 32
    return out or [0]

def trim(a):
    while len(a) > 1 and not a[-1]:
        a.pop()
    return a

def divmod_words(x,v,stats):
    nx,nv = len(x),len(v)
    k = 1 if nx < nv else nx-nv+1
    assert nx and nv and (nx == 1 or x[-1]) and v[-1]
    assert all(0 <= w < B for w in x+v)
    X,V = value(x),value(v)
    if nx < nv:
        stats['short'] += 1
        return [0],x[:]
    if nv == 1:
        stats['one_word'] += 1
        q = [0]*nx
        rem = 0
        for i in range(nx-1,-1,-1):
            h = (rem<<32)|x[i]
            assert 0 <= h < B*B
            q[i],rem = divmod(h,v[0])
            assert 0 <= q[i] < B and 0 <= rem < v[0]
        return trim(q),[rem]
    stats['multiword'] += 1
    s,top = 0,v[-1]
    while top < B//2:
        top <<= 1
        s += 1
    assert 0 <= s <= 31
    stats['shift_'+str(s)] += 1
    d,u,c = [0]*nv,[0]*(nx+1),0
    for i in range(nv):
        z = (v[i]<<s)|c
        assert 0 <= z < B*B
        d[i],c = z&MASK,z>>32
    assert c == 0
    D = value(d)
    assert D == V<<s and B//2 <= d[-1] < B
    c = 0
    for i in range(nx):
        z = (x[i]<<s)|c
        assert 0 <= z < B*B
        u[i],c = z&MASK,z>>32
    u[nx] = c
    assert value(u) == X<<s
    q = [0]*k
    for j in range(k-1,-1,-1):
        W = value(u[j:j+nv+1])
        assert 0 <= W < B*D
        expected = W//D
        h = (u[j+nv]<<32)|u[j+nv-1]
        assert h < B*B
        a = h//d[-1]
        if a >= B:
            stats['saturated'] += 1
            a = B-1
        rem = h-a*d[-1]
        assert expected <= a <= min(B-1,expected+2)
        assert 0 <= rem < 3*B
        corrections = 0
        while rem < B and a*d[-2] > ((rem<<32)|u[j+nv-2]):
            assert a > 0
            a -= 1
            rem += d[-1]
            corrections += 1
        assert corrections <= 2 and expected <= a <= expected+1
        stats['quotient_digits'] += 1
        stats['corrections_'+str(corrections)] += 1
        carry,borrow = 0,0
        for i in range(nv):
            p = a*d[i]+carry
            assert 0 <= p < B*B
            carry = p>>32
            sub = (p&MASK)+borrow
            old = u[j+i]
            borrow = int(old < sub)
            new = old+borrow*B-sub
            assert 0 <= new < B
            u[j+i] = new
        sub,old = carry+borrow,u[j+nv]
        neg = old<sub
        new = old+int(neg)*B-sub
        assert 0 <= new < B
        u[j+nv] = new
        assert neg == (W<a*D)
        if neg:
            stats['addback'] += 1
            assert a == expected+1 and a > 0
            a -= 1
            carry = 0
            for i in range(nv):
                z = u[j+i]+d[i]+carry
                assert 0 <= z < 2*B
                u[j+i],carry = z&MASK,z>>32
            u[j+nv] = (u[j+nv]+carry)&MASK
        assert a == expected
        assert u[j+nv] == 0
        assert value(u[j:j+nv+1]) == W-a*D
        q[j] = a
    r = []
    for i in range(nv):
        if s == 0:
            r.append(u[i])
        else:
            hi = u[i+1] if i+1<nv else 0
            r.append(((hi<<(32-s))|(u[i]>>s))&MASK)
    assert value(u)==value(r)<<s
    return trim(q),trim(r)

def run_pair(x,v,stats):
    prior = stats['addback']
    q,r = divmod_words(x,v,stats)
    X,V = value(x),value(v)
    assert (value(q),value(r)) == divmod(X,V)
    assert q == words(value(q)) and r == words(value(r))
    assert len(q) <= max(1,len(x)-len(v)+1)
    assert len(r) <= min(len(x),len(v))
    assert X == V*value(q)+value(r) and 0 <= value(r)<V
    stats['pairs'] += 1
    return stats['addback']-prior

def report(name,stats):
    print(name, dict(sorted(stats.items())), flush=True)

rng=Random(24720261222)
regular=Counter()
for nx in range(1,9):
    for nv in range(1,9):
        for _ in range(100):
            x=[rng.randrange(B) for _ in range(nx-1)]+[rng.randrange(1 if nx>1 else 0,B)]
            v=[rng.randrange(B) for _ in range(nv-1)]+[rng.randrange(1,B)]
            run_pair(x,v,regular)
report('regular',regular)

extreme=Counter()
choices=(0,1,B//2-1,B//2,B-1)
candidates=[]
for n in range(1,4):
    candidates.extend(list(a) for a in product(choices,repeat=n) if n==1 or a[-1])
for x in candidates:
    for v in candidates:
        if v[-1]: run_pair(x,v,extreme)
report('extreme',extreme)

deliberate=Counter()
hit_cases=0
for i in range(1,1001):
    V=(B//2+i)*B*B+(B-1-i)*B+i
    X=B*V+V-1
    if run_pair(words(X),words(V),deliberate)==1:
        hit_cases+=1
report('deliberate',deliberate)
print('deliberate exactly-one-addback cases:',hit_cases,flush=True)
print('prediction matches:',hit_cases==1000,flush=True)
print('TOTAL',dict(sorted((regular+extreme+deliberate).items())),flush=True)
