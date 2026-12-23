"""Graph counts by two methods the delivery does not use: growing graphs edge by edge with an explicit isomorphism test, and orbit counting
from conjugacy classes. Then the delivered data against own construction. usage: counts.py"""
import sys, collections, math; sys.path[:0] = ['.']; from common import *
def iso(n, a, b, da, db):
    """search for a renaming a -> b vertex by vertex; a, b adjacency bit rows; da, db vertex marks"""
    def go(i, used, im):
        if i == n: return True
        for v in range(n):
            if used >> v & 1 or da[i] != db[v] or any((a[i] >> j & 1) != (b[v] >> im[j] & 1) for j in range(i)): continue
            if go(i + 1, used | 1 << v, im + [v]): return True
        return False
    return go(0, 0, [])
def marks(n, a):
    d = [bin(r).count('1') for r in a]; return [(d[i], tuple(sorted(d[j] for j in range(n) if a[i] >> j & 1)), sum(bin(a[i] & a[j]).count('1') for j in range(n) if a[i] >> j & 1)) for i in range(n)]
def grow(n, test=True):
    level = [(0,) * n]; per = [1]; ed = pairs(n)
    for k in range(len(ed)):
        bucket = collections.defaultdict(list)
        for a in level:
            for i, j in ed:
                if a[i] >> j & 1: continue
                b = list(a); b[i] |= 1 << j; b[j] |= 1 << i; mb = marks(n, b); key = tuple(sorted(mb)) if test else tuple(sorted(x[0] for x in mb))
                if not any(not test or iso(n, b, c, mb, mc) for c, mc in bucket[key]): bucket[key].append((tuple(b), mb))
        level = [c for l in bucket.values() for c, _ in l]; per.append(len(level))
    return sum(per), per
def types(n):
    """cycle type found by walking each class once: every partition, class size n!/z, edge cycles by counting on a real permutation"""
    def part(k, hi):
        if k == 0: yield ()
        for a in range(min(k, hi), 0, -1): yield from ((a,) + t for t in part(k - a, a))
    tot = 0
    for t in part(n, n):
        z = math.prod(k ** c * math.factorial(c) for k, c in collections.Counter(t).items()); p = []; s = 0
        for a in t: p += [s + (i + 1) % a for i in range(a)]; s += a
        left = set(pairs(n)); cyc = 0
        while left:
            e = f = min(left); cyc += 1
            while f in left: left.discard(f); f = tuple(sorted((p[f[0]], p[f[1]])))
        tot += math.factorial(n) // z << cyc
    assert tot % math.factorial(n) == 0; return tot // math.factorial(n)
for n in range(8): g = grow(n); print(n, 'grown', g[0], '| classes', types(n), '| least members', len(reps(n)) if n < 7 else 'NOT RUN', '| by edges', g[1])
print('planted: no isomorphism test, degree lists only:', [grow(n, False)[0] for n in range(8)], ' (must fall short from n=5 on)')
for arm in ARMS:
    d = doc(arm); val = lambda l: d['pool'][l] if type(d['pool'][l]) == int else tuple(val(x) for x in d['pool'][l][1])
    print(arm, 'delivered offered value equals own n=4 input:', val(d['admissions']['offer']) == valid(arm, 4))
c = json.load(open(S + '/src/0278/CERTIFICATE.json')); t = lambda x: tuple(map(tuple, x))
print('CERTIFICATE.json equals own:', (c['n'], t(c['vertices']), t(c['routes']), t(c['representatives'])) == valid('certify', 4))
def shown(d, f):
    y = d['program']['definitions'][f]; s = y['sites']; name = {}
    def r(x):
        q = s[x]; k = q[0]
        if k == 'literal': return str(d['pool'][q[1]])
        if k == 'local': return name.get(q[1], q[1].split('.')[1])
        if k == 'let': a = r(q[1]); name[f + '.' + x] = '\0'; b = r(q[2]); return ('let', a, b)
        if k == 'call': return q[1] + str([r(c) for c in q[2]])
        if k == 'prim': return q[1] + str([r(c) for c in q[2]])
        if k == 'case_of': return str(('case', r(q[1]), [r(c) for _, c in sorted(q[3])]))
        return k + str([r(c) for c in q[1:]])
    return str(r(y['root']))
ds = {a: doc(a) for a in ARMS}; fs = sorted({f for d in ds.values() for f in d['program']['definitions']})
print(len(fs), 'definitions; shared ones identical in all documents:', all(len({shown(d, f) for d in ds.values() if f in d['program']['definitions']}) == 1 for f in fs), '| sites', {a: sum(len(f['sites']) for f in d['program']['definitions'].values()) for a, d in ds.items()})
