"""Draws programs in the page's format. gen(seed, wild): wild also draws wrong kinds (the page excludes them; E3 has them).
Every analysis covers all choices or has an else, and pool contents are unique, so that E3 admits every draw."""
import random, json, sys
NCH = {'option': 2, 'truth': 2, 'order': 3}
class G:
    def __init__(s, seed, wild):
        s.g = random.Random(seed); s.wild = wild; s.id = seed; s.pool = {}; s.keys = {}; s.kind = {}
        s.big = s.g.random() < .1
        for n in s.g.sample(range(0, 40), 4): s.add(n)
        s.add(s.g.randrange(2**20, 2**60)); s.e = s.add(('tuple', ())); s.none = s.add(('case', 'option', 0, s.e))
        last = s.none
        for i in range(s.g.randrange(1, 9)): last = s.add(('case', 'option', 1, last))
        s.chain = last
        nat = [k for k in s.pool if s.kind[k] == 'nat']
        s.add(('tuple', tuple(s.g.choice(nat) for _ in range(s.g.randrange(1, 5))))); s.add(('case', 'truth', s.g.randrange(2), s.g.choice(nat)))
    def add(s, v):
        if v in s.keys: return s.keys[v]
        k = 'p%d' % len(s.pool); s.keys[v] = k; s.pool[k] = v if isinstance(v, int) else [v[0], list(v[1])] if v[0] == 'tuple' else list(v)
        s.kind[k] = 'nat' if isinstance(v, int) else 'tup' if v[0] == 'tuple' else v[1]; return k
    def new(s, a):
        s.n += 1; k = 's%d' % s.n; s.sites[k] = a; return k
    def prim(s, op, xs):
        """E3 refuses an analysis as a primitive's operand, also through let bodies: bind it and read the name."""
        lets = []
        for i, x in enumerate(xs):
            a = s.sites[x]
            while a[0] == 'let': a = s.sites[a[3]]
            if a[0] == 'analysis': s.b += 1; lets.append(('v%d' % s.b, x)); xs[i] = s.new(['local', 'v%d' % s.b])
        r = s.new([op] + xs if op in ('length', 'get') else ['prim', op, xs])
        for v, x in reversed(lets): r = s.new(['let', v, x, r])
        return r
    def leaf(s, want, env):
        c = [n for n, k in env.items() if want is None or k == want]
        if c and s.g.random() < .75: return s.new(['local', s.g.choice(c)])
        c = [k for k in s.pool if want is None or s.kind[k] == want]
        if not c: c = [s.add(('case', 'order', 1, s.e))]
        return s.new(['literal', s.g.choice(c)])
    def ex(s, want, env, d, tail):
        """want: nat, tup, option, truth, order or None (any kind)"""
        g = s.g
        if s.wild and g.random() < .12: want = None
        if d <= 0: return s.leaf(want, env)
        c = [('leaf', 2), ('let', 4), ('an', 4), ('call', 5 if tail else 3), ('get', 1.5 if want is None else 0), ('tup', 4 if want in (None, 'tup') else 0),
             ('case', 4 if want in (None, 'option', 'truth', 'order') else 0), ('ar', 5 if want == 'nat' else 2 if want is None else 0), ('len', 1.5 if want in (None, 'nat') else 0), ('cmp', 12 if want == 'order' else 0)]
        t = g.choices([x for x, _ in c], [w for _, w in c])[0]
        if t == 'let':
            k = g.choice(['nat', 'tup', 'option', None]); a = s.ex(k, env, d - 1, False); s.b += 1; x = 'v%d' % s.b
            return s.new(['let', x, a, s.ex(want, {**env, x: None if s.wild else k}, d - 1, tail)])
        if t == 'an':
            f = g.choice(['option', 'option', 'truth', 'order', 'order']); subj = s.ex(f, env, d - 1, False); arms = []
            some = [i for i in range(NCH[f])]; g.shuffle(some); full = g.random() < .7
            if not full: some = some[:g.randrange(0, NCH[f])]
            for i in some:
                s.b += 1; x = 'v%d' % s.b
                arms.append([i, x, s.ex(want, {**env, x: 'option' if f == 'option' else None}, d - 1, tail)])
            return s.new(['analysis', subj, f, arms, None if len(some) == NCH[f] else s.ex(want, env, d - 1, tail)])
        if t == 'call':
            o = [n for n, z in s.sig.items() if want is None or z[1] == want]
            if not o: return s.leaf(want, env)
            n = s.me if tail and s.me in o and g.random() < .6 else g.choice(o)
            return s.new(['call', n, [s.ex(k, env, d - 1 if i else 0, False) for i, k in enumerate(s.sig[n][0])]])
        if t == 'get': return s.prim('get', [s.ex('tup', env, d - 1, False), s.leaf('nat', env)])
        if t == 'tup': return s.new(['tuple', [s.ex(None, env, d - 1 if i < 2 else 0, False) for i in range(g.choice([0, 1, 1, 2, 2, 3, 4, 9]))]])
        if t == 'case': f = want or 'option'; return s.new(['case', f, g.randrange(NCH[f]), s.ex('option' if f == 'option' else None, env, d - 1, False)])
        if t == 'ar': return s.prim(g.choice(['add', 'sub']), [s.ex('nat', env, d - 1, False), s.ex('nat', env, d - 1, False)])
        if t == 'cmp': return s.prim('compare', [s.ex('nat', env, d - 1, False), s.ex('nat', env, d - 1, False)])
        if t == 'len': return s.prim('length', [s.ex('tup', env, d - 1, False)])
        return s.leaf(want, env)
    def pat(s, k, env, d=2):
        if k in NCH and d and s.g.random() < .7:
            j = s.g.randrange(NCH[k])
            return ['case', k, j, None if s.g.random() < .3 else s.pat('option' if k == 'option' else None, env, d - 1)]
        s.b += 1; env['v%d' % s.b] = k; return ['var', 'v%d' % s.b]
    def make(s):
        g = s.g; ks = ['nat', 'option', 'tup', None]
        s.sig = {'f': (['option'], g.choice(ks))}
        for n in ('g', 'h', 'k')[:g.randrange(1, 4)]: s.sig[n] = (['option'] + [g.choice(ks) for _ in range(g.randrange(0, 3))], g.choice(ks))
        defs = {}
        for n, (ps, ret) in s.sig.items():
            s.me = n; s.sites = {}; s.n = s.b = 0; names = ['a%d' % i for i in range(len(ps))]; z = {'params': names, 'sites': s.sites}
            dep = g.randrange(2, 5)
            if n != 'f' and g.random() < .4:
                z['rules'] = []
                for i in range(g.randrange(1, 4)):
                    env = {}; p = [s.pat(k, env) for k in ps]; z['rules'].append({'patterns': p, 'body': s.ex(ret, env, dep, True)})
                if g.random() < .45:
                    env = {}; p = []
                    for k in ps: s.b += 1; env['v%d' % s.b] = k; p.append(['var', 'v%d' % s.b])
                    z['rules'].append({'patterns': p, 'body': s.ex(ret, env, 1, True)})
            elif n != 'f' and g.random() < .6:    # recursion on the first parameter
                s.b += 1; x = 'v%d' % s.b; env = dict(zip(names, ps)); sub = s.new(['local', 'a0'])
                one = s.ex(ret, {**env, x: 'option', 'a0': None}, dep, True)
                step = s.new(['call', n, [s.new(['local', x])] + [s.ex(k, {**env, x: 'option'}, 2, False) for k in ps[1:]]])
                how = g.randrange(3)
                if how == 1 and ret in (None, 'tup'): step = s.new(['tuple', [step, s.leaf(None, env)]])
                if how == 2: s.b += 1; step = s.new(['let', 'v%d' % s.b, one, step])
                s.b += 1; z['root'] = s.new(['analysis', sub, 'option', [[1, x, step], [0, 'v%d' % s.b, s.ex(ret, env, 2, True)]], None])
            else: z['root'] = s.ex(ret, dict(zip(names, ps)), dep, True)
            defs[n] = z
        if s.id >= 5000:    # f calls a ruled definition on formed arguments
            ks = [g.choice(['option', None]) for _ in range(g.randrange(1, 3))]; s.sites = {}; s.n = s.b = 0; s.me = 'r'; s.sig = {'r': (ks, None)}; rules = []
            for i in range(3):
                env = {}; p = [s.pat(k, env) if i < 2 else ['var', 'w%d' % j] for j, k in enumerate(ks)]
                if i == 2: env = {'w%d' % j: k for j, k in enumerate(ks)}
                b = s.new(['tuple', [s.ex(None, env, 1, False), s.ex(None, env, 2, False)]]) if g.random() < .7 else s.ex(None, env, 2, True)
                rules.append({'patterns': p, 'body': b})
            defs = {'r': {'params': ['a%d' % i for i in range(len(ks))], 'sites': s.sites, 'rules': rules[:g.choice([2, 3, 3])]}}
            s.sites = {}; s.n = 0; env = {'a0': 'option'}
            arg = lambda: s.new(['case', 'option', g.randrange(2), s.new(['case', 'option', g.randrange(2), s.new(['tuple', [s.leaf(None, env) for _ in range(g.randrange(3))]])])])
            c = lambda: s.new(['call', 'r', [arg() for _ in ks]])
            defs['f'] = {'params': ['a0'], 'sites': s.sites, 'root': g.choice([c, lambda: s.new(['tuple', [c(), c()]])])()}
        # drop disconnected sites (rejected choices leave none, but recursion heads may)
        for z in defs.values():
            keep = set(); todo = [z['root']] if 'root' in z else [u['body'] for u in z['rules']]
            while todo:
                k = todo.pop(); keep.add(k); a = z['sites'][k]; t = a[0]
                todo += [a[2], a[3]] if t == 'let' else [a[1]] + [b for _, _, b in a[3]] + ([a[4]] if a[4] else []) if t == 'analysis' else a[1] if t == 'tuple' else a[2] if t in ('call', 'prim') else a[3:] if t == 'case' else a[1:] if t in ('length', 'get') else []
            z['sites'] = {k: a for k, a in z['sites'].items() if k in keep}
        return {'id': '%s%d' % ('w' if s.wild else 'd', s.id), 'W': 400, 'C': 10**6, 'L': None, 'pool': s.pool, 'defs': defs, 'entry': 'f', 'arg': s.chain}
def gen(seed, wild=False): return G(seed, wild).make()
if __name__ == '__main__':
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for i in range(a, b): print(json.dumps(gen(i, 'wild' in sys.argv), sort_keys=True))
