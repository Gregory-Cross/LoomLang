"""Review of 0377. Own code, written from text/EDITION.md with patches/text-last-read.patch. Standard library only.
draft(g)   the static rule of the patch: marks {(definition, path, moment): names}
author(g)  the same marks as PROOF.md describes them, stored under the keys of mark.py: 'points' (JSON and marked model)
           holds one entry for each (definition, path, phase); 'text' (by_site) holds one for each site as well
traces(d)  every way through one activation that the text allows (any branch, else, outside): the meaning of "can be read"
Path: child positions from the root, as in mark.py. Moment: start, rule, let, sel (branch), else, outside, read."""
import itertools

def kids(a):
    t = a[0]
    if t in ('call', 'prim'): return a[2]
    if t == 'tuple': return a[1]
    if t == 'case': return [a[3]]
    if t in ('length', 'get'): return a[1:]
    return []
def pvars(p): return [p[1]] if p[0] == 'var' else [x for q in p[3] for x in pvars(q)]
def root_of(d, z):
    """(path, root, readable binders at its start, hidden names) for the root or each rule"""
    ps = [d + '.' + p for p in z['parameters']]
    if 'root' in z: return [(('root',), z['root'], ps, [])]
    return [(('rule', i), r['body'], ['%s.r%d.%s' % (d, i, x) for p in r['patterns'] for x in pvars(p)], ps)
            for i, r in enumerate(z['rules'])]

def draft(g, fault=None):
    """after = what can still be read after the site, a set of binders. A binder is (written name, path where it begins)."""
    M = {}
    for d, z in g['definitions'].items():
        S = z['sites']
        def reads(s, env, path):          # binders made outside s that s reads
            a = S[s]; t = a[0]
            if t == 'local': return {env[a[1]]}
            if t == 'let':
                return reads(a[1], env, path + (0,)) | (reads(a[2], {**env, d + '.' + s: ('new', path)}, path + (1,)) - {('new', path)})
            if t == 'case_of':
                out = reads(a[1], env, path + (0,))
                for i, (_, b) in enumerate(a[3]): out |= reads(b, {**env, '%s.%s.b%d' % (d, s, i): ('new', path + (i,))}, path + (i + 1,)) - {('new', path + (i,))}
                return out | (reads(a[4], env, path) if a[4] is not None else set())
            return set().union(*(reads(c, env, path + (i,)) for i, c in enumerate(kids(a))))
        def put(path, moment, xs): M[d, path, moment] = {x[0] for x in xs}
        def go(s, env, path, after):
            a = S[s]; t = a[0]
            if t == 'local': put(path, 'read', {env[a[1]]} - after)
            elif t == 'let':
                me = (d + '.' + s, path); e2 = {**env, me[0]: me}
                go(a[1], env, path + (0,), after | (reads(a[2], e2, path + (1,)) - {me} if fault != 'let' else set()))
                put(path, 'let', set() if fault == 'unread' else {me} - reads(a[2], e2, path + (1,)))
                go(a[2], e2, path + (1,), after)
            elif t == 'case_of':
                parts = []
                for i, (_, b) in enumerate(a[3]):
                    me = ('%s.%s.b%d' % (d, s, i), path + (i + 1,)); e2 = {**env, me[0]: me}
                    parts.append((i, b, me, e2, reads(b, e2, path + (i + 1,))))
                other = reads(a[4], env, path) if a[4] is not None else set()
                every = other.union(*(r - {me} for _, _, me, _, r in parts))
                sub = parts[0][4] - {parts[0][2]} if fault == 'one branch' else every
                go(a[1], env, path + (0,), after | sub)
                rest = set() if fault == 'select' else after
                for i, b, me, e2, r in parts:
                    dead = set() if fault == 'no select' else every - r - rest
                    put(path + (i + 1,), 'sel', dead | (set() if fault == 'unread' else {me} - r)); go(b, e2, path + (i + 1,), after)
                p = path + (len(a[3]) + 1,)
                if a[4] is not None: put(p, 'else', every - other - rest); go(a[4], env, p, after)
                put(path, 'outside', set() if fault == 'no outside' else every - rest)
            else:
                cs = kids(a)
                for i, c in enumerate(cs):
                    later = set().union(*(reads(x, env, path + (j,)) for j, x in enumerate(cs) if j > i and not (fault == 'same child' and x == c)))
                    go(c, env, path + (i,), after | (set() if fault == 'children' else later))
        for path, root, names, hidden in root_of(d, z):
            env = {n: (n, path) for n in names}
            un = set() if fault == 'unread' else set(env.values()) - reads(root, env, path)
            put(path, 'start', un | (set() if fault == 'hidden' else {(h, path) for h in hidden})); go(root, env, path, set())
    return M

def author(g, store):
    P = {}; W = {}
    def put(d, path, phase, site, names):
        k = (d, path, phase) if store == 'points' else (d, path, phase, site if phase == 'begin' else 0)
        W.setdefault(k, set()).add(site); P[k] = set(names)                      # mark.py: self.points[key]=frozenset(drop)
    for d, z in g['definitions'].items():
        S = z['sites']
        def F(s):
            a = S[s]; t = a[0]
            if t == 'local': return {a[1]}
            if t == 'let': return F(a[1]) | (F(a[2]) - {d + '.' + s})
            if t == 'case_of':
                o = F(a[1])
                for i, (_, b) in enumerate(a[3]): o |= F(b) - {'%s.%s.b%d' % (d, s, i)}
                return o | (F(a[4]) if a[4] is not None else set())
            return set().union(*map(F, kids(a)))
        def go(s, path, A, N):
            a = S[s]; t = a[0]
            if t == 'local': put(d, path, 'after-read', s, {a[1]} - N)
            elif t == 'let':
                n = d + '.' + s
                go(a[1], path + (0,), A, N | F(a[2])); put(d, path, 'begin', s, {n} - F(a[2])); go(a[2], path + (1,), A | {n}, N)
            elif t == 'case_of':
                bs = [b for _, b in a[3]] + ([a[4]] if a[4] is not None else []); every = A & set().union(*map(F, bs))
                go(a[1], path + (0,), A, N | every)
                for i, (_, b) in enumerate(a[3]):
                    n = '%s.%s.b%d' % (d, s, i); p = path + (i + 1,)
                    put(d, p, 'select', s, every - F(b) - N); put(d, p, 'begin', s, {n} - F(b)); go(b, p, A | {n}, N)
                p = path + (len(a[3]) + 1,)
                put(d, p, 'else', s, every - (F(a[4]) if a[4] is not None else set()) - N)
                if a[4] is not None: go(a[4], p, A, N)
                put(d, path, 'outside', s, every - N)
            else:
                cs = kids(a)
                for i, c in enumerate(cs): go(c, path + (i,), A, N | set().union(*map(F, cs[i + 1:])))
        for path, root, names, hidden in root_of(d, z):
            if hidden: put(d, path, 'parameters-end', '@', hidden)
            put(d, path, 'begin', '@', set(names) - F(root)); go(root, path, set(names), set())
    M = {}                                     # each mark at the moments of a run at which the model looks its key up
    for k, names in P.items():
        d, path, phase = k[:3]
        if phase == 'begin':
            where = {'let' if S_is_let(g, d, w) else 'start' if w == '@' else 'sel' for w in W[k]}
        else: where = [{'after-read': 'read', 'select': 'sel', 'parameters-end': 'start'}.get(phase, phase)]
        for w in where: M.setdefault((d, path, w), set()).update(names)
    return M
def S_is_let(g, d, site): return site != '@' and g['definitions'][d]['sites'][site][0] == 'let'

def traces(d, z, cap=4000):
    """list of traces; a trace is a list of (moment, path, name read or None, names begun). None if more than cap."""
    S = z['sites']; count = [0]
    def ev(s, path):
        a = S[s]; t = a[0]
        if t == 'local': return [[('read', path, a[1], ())]]
        if t == 'literal': return [[]]
        if t == 'let':
            return cross(ev(a[1], path + (0,)), [[('let', path, None, (d + '.' + s,))]], ev(a[2], path + (1,)))
        if t == 'case_of':
            tails = [[('outside', path, None, ())]]
            for i, (_, b) in enumerate(a[3]):
                p = path + (i + 1,); tails += cross([[('sel', p, None, ('%s.%s.b%d' % (d, s, i),))]], ev(b, p))
            if a[4] is not None:
                p = path + (len(a[3]) + 1,); tails += cross([[('else', p, None, ())]], ev(a[4], p))
            return cross(ev(a[1], path + (0,)), tails)
        return cross(*(ev(c, path + (i,)) for i, c in enumerate(kids(a))))
    def cross(*ls):
        n = 1
        for l in ls: n *= len(l)
        if n > cap: raise OverflowError
        return [list(itertools.chain(*x)) for x in itertools.product(*ls)]
    out = []
    for path, root, names, hidden in root_of(d, z):
        for t in ev(root, path): out.append(([('enter', (), None, tuple(hidden))] if hidden else []) + [('start', path, tuple(hidden) or None, tuple(names))] + t)
    return out

def ends_by_runs(ts):
    """For each trace: {(name, begin index): first moment after which no trace with the same beginning reads it}; last true read."""
    # ids of reads on each trace; a read means the newest binder of that name whose scope holds it: names on one way down are distinct,
    # and a later binder of the same name starts a new instance
    below = {}; info = []
    for t in ts:
        born = {}; rd = []
        for m, (mo, _, r, begun) in enumerate(t):
            # choosing a rule looks at the hidden parameters: their last use, and the draft ends them there
            for x in (() if r is None else r if mo == 'start' else (r,)): rd.append((m, (x, born[x])))
            for n in begun: born[n] = m
        pre = [()]
        for x in t: pre.append(hash((pre[-1], x)))
        inst = [(n, m) for m, x in enumerate(t) for n in x[3]]
        info.append((pre, inst, rd))
        for m, b in rd:
            for k in range(1, m + 1): below.setdefault(pre[k], set()).add(b)     # after moment k-1, b is still read
    res = []
    for t, (pre, inst, rd) in zip(ts, info):
        e = {b: next(m for m in range(b[1], len(t)) if b not in below.get(pre[m + 1], ())) for b in inst}
        last = {}
        for m, b in rd: last[b] = m
        res.append((e, last))
    return res

def ends_by_marks(M, d, t):
    born = {}; e = {}; bad = 0
    for m, (mo, path, _, begun) in enumerate(t):
        for n in begun: born[n] = m
        for n in M.get((d, path, mo), ()):
            if n not in born: bad += 1
            else: e.setdefault((n, born[n]), m)
    return e, bad
