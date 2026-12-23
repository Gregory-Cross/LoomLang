"""Take each branch away once. usage: guards.py AUTHOR shard shards CACHE
CACHE: file for the branches each input takes (made once; an input that never takes the changed branch is skipped).
Every case_of site of every definition (new and reused), every branch (and the 'no such case' exit): send it to each
other branch of the same site instead. Rules of the kind predicates: '#zero' bodies answer 1, and the reverse.
For each mutant: (1) does the author's PANEL.json (255) or reader (8) notice it; (2) smallest input of the reviewer's
battery with a FALSE claim about a legal matrix ('unsound'), else an input outside the stated domain or an
invalid certificate accepted ('lax'), else a valid certificate refused ('incomplete'), else 'same'."""
import collections, time
from lib import *
sh, N = (int(sys.argv[2]), int(sys.argv[3])) if __name__ == '__main__' else (0, 1); t0 = time.time()
panel = [(r['key'], unpack(r['input']), r['expected']) for r in json.load(open(AUTHOR + '/PANEL.json'))]
reader = []
for k in ('PD', 'PSD', 'empty', 'false-negative-null', 'false-negative-zero', 'falsePD-changed', 'falsePD-zero', 'negative'):
    d = json.load(open(f'{AUTHOR}/reader/{k}.json')); v = decode(d['pool'], d['admissions']['input']); reader.append(('reader-' + k, v, valid(v)))
def size(v): return len(text(v))
def battery():
    B = []
    I = lambda n, c=1: [[c * (i == j) for j in range(n)] for i in range(n)]
    B.append(build([]))
    for a in range(-1, 3):
        for h in (0, 1, 2):
            for k in (0, 1, 2):
                for t in (-1, 0, 1, 2):
                    for w in (-1, 0, 1, 2):
                        for m, x in ((0, ()), (0, (1,)), (1, (1,)), (1, (0,)), (1, ())): B.append((1, zm([[a]]), m, (h, k, zm([[t]]), zv([w]), zv(x))))
        for x in (0, 1, -1): B.append((1, zm([[a]]), 2, zv([x])))
    for t in itertools.product((-1, 0, 1), repeat=4):
        for w in itertools.product((-1, 0, 1), repeat=2):
            G = [[sum(t[2 * i + l] * w[l] * t[2 * j + l] for l in (0, 1)) for j in (0, 1)] for i in (0, 1)]
            for m, x in ((0, ()), (1, (1, 0)), (1, (0, 1)), (1, (1, 1)), (1, (1, -1))): B.append((2, zm(G), m, (1, 1, zm([t[:2], t[2:]]), zv(w), zv(x))))
    for a, b, c, d in itertools.product((-1, 0, 1, 2), repeat=4):
        for x in ((1, 0), (0, 1), (1, 1), (1, -1), (0, 0)): B.append((2, zm([[a, b], [c, d]]), 2, zv(x)))
        if b != c and (a, d) != (1, 1): continue
        for m, x in ((0, ()), (1, (1, 0)), (1, (0, 1)), (1, (1, 1)), (1, (1, -1))):
            for w in ((1, 1), (1, 0), (0, 0), (2, 1)):
                for t in (0, 1, -1): B.append((2, zm([[a, b], [c, d]]), m, (1, 1, zm([[1, 0], [t, 1]]), zv(w), zv(x))))
    for A in ([[2, 1], [1, 2]], [[2, -1], [-1, 2]], [[4, 2], [2, 1]], [[3, 5], [5, 1]], [[5, 3], [3, 7]], [[2, 1, 0], [1, 2, 1], [0, 1, 2]], [[2, -1, -1], [-1, 2, -1], [-1, -1, 2]], [[1, 2, 3], [2, 4, 6], [3, 6, 9]], [[0, 0, 1], [0, 0, 0], [1, 0, 9]], [[7, 3, -2], [3, 5, 1], [-2, 1, 4]]):
        v = build(A); B.append(v)
        if v[2] < 2:
            h, k, T, w, x = v[3]; B += [v[:3] + ((h, k + 1, T, w, x),), v[:3] + ((h + 1, k, T, w, x),), v[:3] + ((h, k, T, w[:-1] + (z(iz(w[-1]) + 1),), x),)]
    # wrong shapes and kinds, on one valid input of each class
    odd = [0, 1, (), z(0), z(1), z(-1), NONE, Case('order', 1, ()), Case('zrow', 0, ()), Case('zrow', 1, ()), Case('zrow', 0, z(1))]
    def edits(v):
        if isz(v): yield from odd; return
        yield from odd
        if type(v) is tuple:
            yield v + (z(0),); yield v + ((),); yield v[:-1]
            for i, y in enumerate(v):
                for q in edits(y): yield v[:i] + (q,) + v[i + 1:]
    for A in ([], [[1]], [[0]], [[-1]], [[1, 1], [1, 2]], [[1, 1], [1, 1]], [[0, 1], [1, 0]], [[0, 0], [0, 0]], [[-1, 0], [0, 0]]): v = build(A); B += list(edits(v)) + [v[:2] + (m, v[3]) for m in (0, 1, 2, 3, 4)]
    seen = set(); out = []
    for v in sorted(B, key=size):
        if v not in seen: seen.add(v); out.append((v, valid(v)))
    return out
BAT = battery()
def legal(v):
    try: n, A, *_ = v; return type(n) is int and type(A) is tuple and len(A) == n and all(type(r) is tuple and len(r) == n and all(map(isz, r)) for r in A) and matrix(v) == [list(c) for c in zip(*matrix(v))]
    except Exception: return False
def run(P, v, lim=150000):
    try: return P.run(v, lim)
    except Exception as e: return ('crash', repr(e)[:80])
def trace(v):
    """Second small evaluator, values only, recording (definition, site or rule, branch taken)."""
    seen = set(); DD = PROG['definitions']; lit = {k: decode(POOL, k) for k in POOL}
    def match(p, x, b):
        if p[0] == 'var': b[p[1]] = x; return True
        return type(x) is Case and (x.c, x.t) == (p[1], p[2]) and (match(p[3][0], x.v, b) if p[3] else x.v == ())
    def call(d, a):
        while True:
            D = DD[d]
            if 'rules' in D:
                for i, r in enumerate(D['rules']):
                    b = {}
                    if all(match(p, x, b) for p, x in zip(r['patterns'], a)): break
                seen.add((d, r['body'], None)); env = {f'{d}.r{i}.{k}': x for k, x in b.items()}; s = r['body']
            else: env = {f'{d}.{p}': x for p, x in zip(D['parameters'], a)}; s = D['root']
            r = ev(d, D['sites'], s, env, True)
            if type(r) is not list: return r
            d, a = r
    def ev(d, S, s, env, tail=False):
        while True:
            a = S[s]; o = a[0]
            if o == 'local': return env[a[1]]
            if o == 'literal': return lit[a[1]]
            if o == 'call':
                xs = [ev(d, S, k, env) for k in a[2]]; return [a[1], xs] if tail else call(a[1], xs)
            if o == 'let': env = {**env, f'{d}.{s}': ev(d, S, a[1], env)}; s = a[2]; continue
            if o == 'case_of':
                x = ev(d, S, a[1], env); k = next((i for i, (t, _) in enumerate(a[3]) if type(x) is Case and x.c == a[2] and t == x.t), None)
                seen.add((d, s, None if k is None else a[3][k][0]))
                if k is None: return NONE
                env = {**env, f'{d}.{s}.b{k}': x.v}; s = a[3][k][1]; continue
            if o == 'tuple': return tuple(ev(d, S, k, env) for k in a[1])
            if o == 'case': return Case(a[1], a[2], ev(d, S, a[3], env))
            if o == 'length': x = ev(d, S, a[1], env); return len(x) if type(x) is tuple else NONE
            if o == 'get': x, y = ev(d, S, a[1], env), ev(d, S, a[2], env); return x[y] if type(x) is tuple and type(y) is int and y < len(x) else NONE
            x, y = (ev(d, S, k, env) for k in a[2])
            if type(x) is not int or type(y) is not int: return NONE
            return x + y if a[1] == 'add' else max(x - y, 0) if a[1] == 'sub' else Case('order', (x > y) - (x < y) + 1, ())
    return call(PROG['entry'], [v]), frozenset(seen)
def render(d, s, i, base=None):
    """Text of a branch body with site names removed; the branch's own payload is called P."""
    S = PROG['definitions'][d]['sites']; names = {f'{d}.{base}.b{i}': 'P'}
    def f(s):
        a = S[s]; names[f'{d}.{s}'] = f'let{len(names)}'
        if a[0] == 'case_of':
            x = f(a[1]); out = [x, a[2]]
            for k, (t, b) in enumerate(a[3]): names[f'{d}.{s}.b{k}'] = f'pay{len(names)}'; out.append([t, f(b)])
            return ['case_of', out, a[4] and f(a[4])]
        if a[0] == 'local': return ['local', names.get(a[1], a[1])]
        return [f(x) if type(x) is str and x in S and k and not (a[0] in ('call', 'literal') and k == 1) else [f(y) for y in x] if type(x) is list else x for k, x in enumerate(a)]
    return json.dumps(f(s))
def copied(q, d, s, src, i, l):
    """Copy branch body src (payload b{l}) under fresh site names, payload renamed to b{i}: also legal for the reference evaluator."""
    S = q['definitions'][d]['sites']; m = {}
    def ids(x):
        if x in m: return
        m[x] = 'm' + str(len(m)); a = S[x]
        for y in [a[1], a[4]] + [b for _, b in a[3]] if a[0] == 'case_of' else a[2] if a[0] in ('call', 'prim') else a[1] if a[0] == 'tuple' else [a[3]] if a[0] == 'case' else a[1:] if a[0] in ('get', 'length', 'let') else []:
            if y is not None: ids(y)
    ids(src)
    def nm(x):
        p = x.split('.')
        if p[1] == s and len(p) > 2: return None if i is None else f'{d}.{s}.b{i}' if p[2] == f'b{l}' else x
        if p[1] in m: p[1] = m[p[1]]
        return '.'.join(p)
    new = {}
    for x, y in m.items():
        a = S[x]; o = a[0]
        if o == 'local':
            n = nm(a[1])
            if n is None: return None
            a = ['local', n]
        elif o in ('call', 'prim'): a = [o, a[1], [m[k] for k in a[2]]]
        elif o == 'tuple': a = [o, [m[k] for k in a[1]]]
        elif o == 'case': a = [o, a[1], a[2], m[a[3]]]
        elif o in ('get', 'length', 'let'): a = [o] + [m[k] for k in a[1:]]
        elif o == 'case_of': a = [o, m[a[1]], a[2], [[t, m[b]] for t, b in a[3]], a[4] and m[a[4]]]
        new[y] = a
    S.update(new); return m[src]
def mutants():
    """(definition, site, what) for every branch that differs from the other one."""
    for d, D in PROG['definitions'].items():
        for s, a in D['sites'].items():
            if a[0] == 'case_of':
                for i, (k, b) in enumerate(a[3]):
                    done = {render(d, b, i, s)}
                    for l, (k2, b2) in enumerate(a[3]):
                        t = render(d, b2, l, s)
                        if t not in done: done.add(t); yield d, s, f'{k}->{k2}'
                done = set()
                if a[4] is None:
                    for l, (k2, b2) in enumerate(a[3]):
                        t = render(d, b2, l, s)
                        if t not in done: done.add(t); yield d, s, f'none->{k2}'
        for i, r in enumerate(D.get('rules') or []): yield d, r['body'], f'rule {i} other constant'
def mutate(d, s, what):
    q = json.loads(json.dumps(PROG)); S = q['definitions'][d]['sites']; a = S[s]
    if what[:4] == 'rule': S[s] = ['literal', 'one'] if a == ['literal', 'zero'] else ['literal', 'zero']; return q
    f, t = what.split('->'); l = next(i for i, (k, _) in enumerate(a[3]) if k == int(t)); i = None if f == 'none' else next(i for i, (k, _) in enumerate(a[3]) if k == int(f))
    new = copied(q, d, s, a[3][l][1], i, l)
    if new is None: return None
    if i is None: a[4] = new
    else: a[3][i][1] = new
    keep = set(); todo = [q['definitions'][d]['root']]      # the reference refuses sites that nothing reaches
    while todo:
        x = todo.pop(); keep.add(x); b = S[x]
        def f(y): todo.extend(filter(None, [z for z in y if type(z) is str]))
        o = b[0]
        if o == 'case_of': f([b[1], b[4]] + [z for _, z in b[3]])
        elif o in ('call', 'prim'): f(b[2])
        elif o == 'tuple': f(b[1])
        elif o == 'case': f([b[3]])
        elif o in ('get', 'length', 'let'): f(b[1:])
    q['definitions'][d]['sites'] = {k: x for k, x in S.items() if k in keep}
    return q
if __name__ == '__main__':
    import pickle, resource; resource.setrlimit(resource.RLIMIT_AS, (2 << 30, 2 << 30)); resource.setrlimit(resource.RLIMIT_STACK, (1 << 29, resource.RLIM_INFINITY))
    mine = [(k, v, e) for k, v, e in reader + panel[7:] + panel[:3]]; cache = sys.argv[4]; M = list(mutants()); P0 = machine()
    if not os.path.exists(cache):
        T = []
        for v, e in [(v, e) for _, v, e in mine] + BAT:
            r, seen = trace(v); assert run(P0, v)[1] == r; assert answer(('result', r)) == e; T.append(seen)
        pickle.dump(T, open(cache, 'wb'))
    T = pickle.load(open(cache, 'rb')); TA, TB = T[:len(mine)], T[len(mine):]; assert len(TB) == len(BAT)
    if sh == 0: print('mutants', len(M), 'battery', len(BAT), collections.Counter(e for _, e in BAT), flush=True)
    for n, (d, s, what) in enumerate(M):
        if n % N != sh: continue
        q = mutate(d, s, what)
        if q is None: print(json.dumps([d, s, what, 'not buildable: the branch needs a payload'])); continue
        P = machine(q)
        key = (d, s, None if what[0] in 'rn' else int(what[0]))
        seen = ' and '.join(k for k in (next((k for (k, v, e), t in zip(mine, TA) if (k[:6] == 'reader') == w and key in t and answer(run(P, v)) != e), None) for w in (True, False)) if k)
        hit = {}; endless = reach = 0
        for (v, e), t in zip(BAT, TB):
            if key not in t: continue
            reach += 1
            if endless > 5: break
            r = run(P, v); a = answer(r)
            if r[0] == 'stop-work': endless += 1; hit.setdefault('endless', (text(v), r[0], e)); continue
            if a == e: continue
            if a is None: kind = 'incomplete'
            elif a != 'odd' and legal(v) and a != decide(matrix(v)): kind = 'unsound'
            else: kind = 'lax'
            hit.setdefault(kind, (text(v), a, e))
            if kind == 'unsound': break
        worst = next((k for k in ('unsound', 'lax', 'endless', 'incomplete') if k in hit), 'same' if reach else 'branch never taken')
        print(json.dumps([d, s, what, worst, 'seen ' + seen if seen else 'NOT SEEN', reach, hit.get(worst)]), flush=True)
    print('seconds', round(time.time() - t0))
