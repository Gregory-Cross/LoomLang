"""Attack on 'the programs validate their input completely'. Claim tested: a positive answer comes back only for the one right input of each n.
Oracle: equality with the input built in common.py. Wrong inputs: every single change at every place (n<=3), sampled at n=4; pairs of changes; aimed ones.
A planted fault then removes one check from the program at a time: the attack must find a wrong positive. usage: attack.py"""
import sys, random, collections, copy; sys.path[:0] = ['.', '../shared']; from common import *
random.seed(278)
ATOMS = (0, 1, 2, 3, 4, 5, 6, 7, 1 << 40, NONE, (), (0,), (0, 1), ((),))
def edits(v, top=False):
    """all values one change away: replace a node, drop, double, insert, swap neighbours, reverse"""
    if top is False:
        for a in ATOMS:
            if a != v or type(a) != type(v): yield a
    if type(v) == tuple and v != NONE:
        for i in range(len(v)):
            for w in edits(v[i]): yield v[:i] + (w,) + v[i+1:]
            yield v[:i] + v[i+1:]; yield v[:i+1] + v[i:]
            if i: yield v[:i-1] + (v[i], v[i-1]) + v[i+1:]
        for a in ATOMS[:3] + ATOMS[9:12]: yield v + (a,); yield (a,) + v
        yield v[::-1]
def edit1(v):
    """one random change, cheap on large values"""
    if type(v) == tuple and v and v != NONE and random.random() < .85:
        i = random.randrange(len(v)); c = random.randrange(12)
        if c < 7: return v[:i] + (edit1(v[i]),) + v[i+1:]
        if c == 7: return v[:i] + v[i+1:]
        if c == 8: return v[:i+1] + v[i:]
        j = random.randrange(len(v)); w = list(v); w[i], w[j] = w[j], w[i]; return tuple(w)
    return random.choice(ATOMS)
def safe(x): return type(x) != tuple or not x or type(x[0]) != int or x[0] <= 8     # a huge n only recurses until the grant ends; tried on the evaluator
def aimed(arm, n):
    v = valid(arm, n); P, R = v[1:3]; A = v[3:]; inv = lambda r: tuple(r.index(k) for k in range(len(r))); p = len(P); m = n*(n-1)//2
    yield 'R of the inverse', (n, P, tuple(map(inv, R))) + A
    yield 'P of the inverse', (n, tuple(map(inv, P)), R) + A
    if p > 1:
        for i in range(p - 1):
            Q, T = list(P), list(R); Q[i], Q[i+1] = Q[i+1], Q[i]; T[i], T[i+1] = T[i+1], T[i]; yield 'rows swapped in P and R', (n, tuple(Q), tuple(T)) + A
            yield 'row doubled, length kept', (n, P[:i+1] + P[i:-1] , R[:i+1] + R[i:-1]) + A
            yield 'row missing', (n, P[:i] + P[i+1:], R[:i] + R[i+1:]) + A
        s = [i for i in range(p) if P[i][0] == 0]; yield 'a subgroup only', (n, tuple(P[i] for i in s), tuple(R[i] for i in s)) + A
    for k in range(6):
        if k != n: yield 'wrong n, consistent catalogue', (k,) + v[1:]
    for a in ATOMS: yield 'extra field', v + (a,)
    yield 'field missing', v[:-1]; yield 'four fields for three' if arm == 'burnside' else 'three for four', v + (A or (0,)) if arm == 'burnside' else v[:3]
    if A:
        orbit = lambda g: sorted({tuple(g[k] for k in r) for r in R}); B = A[0]
        for i, g in enumerate(B):
            yield 'one graph left out', (n, P, R, B[:i] + B[i+1:])
            if n <= 4:
                for h in orbit(g):
                    if h != g: yield 'representative not least, order kept', (n, P, R, tuple(sorted(B[:i] + (h,) + B[i+1:]))); yield 'orbit twice', (n, P, R, tuple(sorted(B + (h,))))
def cases(arm):
    for n in range(4):
        v = valid(arm, n)
        if n < 3 or arm != 'canonical': yield from (('one change, all places', x) for x in edits(v, True))
        else: yield from (('one change, sampled', edit1(v)) for _ in range(20000))
        yield from (('two or three changes', edit1(edit1(edit1(v) if random.random() < .5 else v))) for _ in range(15000))
    yield from (('one change, sampled', edit1(valid(arm, 4))) for _ in range(4000))
    for n in range(5): yield from aimed(arm, n)
def attack(arm, exe, names, stop=False):
    good = {n: valid(arm, n) for n in range(6)}; t = lambda x: text(x); key = {t(v): n for n, v in good.items()}
    todo = [(k, x) for k, x in cases(arm) if safe(x)] + [('right input', v) for v in good.values()]; count = collections.Counter(); bad = []
    for (k, x), r in zip(todo, meter(exe, [x for _, x in todo], names)):
        right = t(x) in key; res = r['result']; positive = type(res) == int and res > 0
        want = {0: 1, 1: 1, 2: 2, 3: 4, 4: 11, 5: 34}[key[t(x)]] if right else None
        count[k if not right else 'right input', 'right count' if right and res == want else 'POSITIVE' if positive else 'zero' if res == 0 else res] += 1
        if positive != right or right and res != want: bad.append((k, t(x)[:160], res))
    return count, bad, len(todo)
# planted faults: one case_of loses its check: the failing arm is sent where the good arm goes
def weaken(arm, f, k):
    d = doc(arm); s = d['program']['definitions'][f]['sites']; lit0 = [q for q in s if s[q][0] == 'literal' and d['pool'][s[q][1]] == 0]
    cs = [q for q in s if s[q][0] == 'case_of']; q = cs[k]; arms = dict(s[q][3]); good = next(c for t, c in arms.items() if c not in lit0)
    # copy the good arm into each rejecting arm, with fresh names
    def clone(x):
        new = 'z%d' % len(s); s[new] = None; e = copy.deepcopy(s[x]); s[new] = e
        if e[0] == 'case_of': e[1] = clone(e[1]); e[3] = [[t, clone(c)] for t, c in e[3]]
        elif e[0] in ('prim', 'call'): e[2] = [clone(c) for c in e[2]]
        elif e[0] in ('get', 'length'): e[1:] = [clone(c) for c in e[1:]]
        return new
    s[q][3] = [[t, clone(good) if c in lit0 else c] for t, c in s[q][3]]; return d
if __name__ == '__main__':
    for arm in ARMS:
        names = list(doc(arm)['program']['definitions']); c, bad, tot = attack(arm, build(arm), names)
        print(arm, tot, 'inputs; wrong positives or wrong counts:', len(bad), bad[:3])
        for (k, o), z in sorted(c.items(), key=str): print('   ', k, '->', o, z)
        sys.stdout.flush()
    print('PLANTED: one check taken out of the program')
    for arm, f, k, why in [('certify', 'distinctBefore', 1, 'values of a row distinct'), ('certify', 'permOK', 0, 'row length'), ('burnside', 'routeOK', 0, 'length of an R row'),
      ('certify', 'cover', 2, 'orbit sizes add up to 2^E'), ('certify', 'routeWalk', 2, 'R agrees with P'), ('certify', 'graphRows', 1, 'graph row length'), ('certify', 'bitsOK', 1, 'bits below 2')]:
        try: d = weaken(arm, f, k)
        except StopIteration: print('  ', arm, f, k, 'no such arm'); continue
        # let-binders named by site cannot be cloned: those sites hold no let in the chosen arms
        try: exe = build(arm, d, 'weak')
        except Exception as e: print('  ', arm, f, k, why, 'NOT BUILT', repr(e)[:80]); continue
        try: c, bad, tot = attack(arm, exe, list(d['program']['definitions'])); print('  ', arm, f, why, '-> wrong positives', len(bad), bad[:1])
        except AssertionError as e: print('  ', arm, f, why, '-> meter stopped', str(e)[:80])
        sys.stdout.flush()
