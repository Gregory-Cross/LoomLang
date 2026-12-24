"""Draws Loom documents from the forms of the edition, not from the text tool (it imports nothing of it)."""
import random
ODD = ['if', 'length', 'a b', "it's", 'body', 'body-left', 'rule-0', 'größe', '0', 'x-is', 'const', 'n+1', 'truth', 'order', '<>', '5']
PRIMS = 'add sub compare mul divmod shl shr and or xor'.split()
CHOICES = {'option': 2, 'order': 3, 'truth': 2}

class Draw:
    def __init__(self, seed, odd):
        self.r, self.odd, self.n = random.Random(seed), odd, 0
    def name(self, used, stem='s'):
        r = self.r
        if self.odd and r.random() < .25:
            k = r.choice(ODD) + r.choice(['', '', '2'])
        else: k = r.choice('abcdefghnqrtuv') + r.choice(['', '1', '2', '_x', str(r.randrange(99))])
        while k in used or k == 'entry' or '.' in k: self.n += 1; k = f'{stem}{self.n}'
        used.add(k); return k
    def pool(self, choices):
        r, pool, seen, used = self.r, {}, {}, set()
        for _ in range(r.randint(2, 8)):
            kind = r.random(); old = list(pool)
            if kind < .55 or not old: v = r.choice([0, 1, 2, 3, 5, 9, 200, 2 ** 70]); body = v; key = ('n', v)
            elif kind < .62: v = r.randrange(300); d = bin(v)[2:][::-1]; body = ['natural', len(d), d]; key = ('n', v)
            elif kind < .8: xs = [r.choice(old) for _ in range(r.randrange(4))]; body = ['tuple', xs]; key = ('t', *(seen[x] for x in xs))
            else: c = r.choice(list(choices)); j = r.randrange(choices[c]); x = r.choice(old); body = ['case', c, choices[c], j, x]; key = ('c', c, j, seen[x])
            if key in seen.values(): continue
            k = self.name(used, 'k')
            if (k.isdigit() and key != ('n', int(k))) or (k == '<>' and key != ('t',)): k = 'k' + str(len(pool)) + 'z'; used.add(k)
            pool[k] = body; seen[k] = key
        return pool
    def pattern(self, choices, used, depth):
        r = self.r
        if depth == 0 or r.random() < .5: return ['var', self.name(used, 'v')]
        c = r.choice(list(choices))
        return ['con', c, r.randrange(choices[c]), [] if r.random() < .4 else [self.pattern(choices, used, depth - 1)]]
    def program(self):
        r = self.r; choices = dict(CHOICES); decl = []; used = set()
        for _ in range(r.randrange(3)): c = self.name(set(choices), 'c'); choices[c] = r.randint(1, 5); decl.append([c, choices[c]])
        pool = self.pool(choices); fs = {}
        for i in range(r.randint(1, 4)):
            f = 'main' if i == 0 and r.random() < .8 else self.name(used, 'f')
            used.add(f); fs[f] = 1 if i == 0 else r.randint(1, 3)
        entry = next(iter(fs)); defs = {}
        for f, arity in fs.items():
            names = set(); ps = [self.name(names, 'p') for _ in range(arity)]; sites = {}
            def site(env, budget, choice_ok=True):
                """Adds one site and returns its name; choice_ok is off below prim, get, length."""
                s = self.name(names); sites[s] = None
                op = r.choice(['read'] * 2 + ['lit']) if budget <= 0 else r.choice('read lit prim prim prim get length tuple case call call let case_of case_of'.split())
                if op == 'case_of' and not choice_ok: op = 'prim'
                if op == 'read' and not env: op = 'lit'
                b = budget - 1
                if op == 'read': x = ['local', f + '.' + r.choice(env)]
                elif op == 'lit': x = ['literal', r.choice(list(pool))]
                elif op == 'prim':
                    a = site(env, b, False); x = ['prim', r.choice(PRIMS), [a, a if r.random() < .08 else site(env, b, False)]]
                elif op == 'get': x = ['get', site(env, b, False), site(env, b, False)]
                elif op == 'length': x = ['length', site(env, b, False)]
                elif op == 'tuple': x = ['tuple', [site(env, b) for _ in range(r.randrange(4))]]
                elif op == 'case': c = r.choice(list(choices)); x = ['case', c, r.randrange(choices[c]), site(env, b)]
                elif op == 'call': g = r.choice(list(fs)); x = ['call', g, [site(env, b) for _ in range(fs[g])]]
                elif op == 'let': a = site(env, b); x = ['let', a, site([*env, s], b, choice_ok)]
                else:
                    c = r.choice(list(choices)); ks = r.sample(range(choices[c]), r.randint(0, choices[c])); subject = site(env, b)
                    arms = [[k, site([*env, f'{s}.b{i}'], b)] for i, k in enumerate(ks)]
                    x = ['case_of', subject, c, arms, None if len(ks) == choices[c] and r.random() < .7 else site(env, b)]
                sites[s] = x; return s
            depth = r.randint(1, 4)
            if f != entry and r.random() < .35:
                rules = []
                for i in range(r.randint(1, 3)):
                    vs = set(); heads = [self.pattern(choices, vs, 2) for _ in ps]
                    rules.append({'patterns': heads, 'body': site([f'r{i}.{v}' for v in vs], depth)})
                defs[f] = {'parameters': ps, 'rules': rules, 'sites': sites}
            else: defs[f] = {'parameters': ps, 'root': site(ps, depth), 'sites': sites}
            if r.random() < .5: ks = list(sites); r.shuffle(ks); defs[f]['sites'] = {k: sites[k] for k in ks}
        items = [('entry', entry), ('definitions', defs)]
        if r.random() < .2: items.reverse()
        doc = [('program', dict(items)), ('declarations', decl), ('builtin_pool', []), ('pool', pool)]
        if r.random() < .2: r.shuffle(doc)
        return dict(doc)
def draw(seed): return Draw(seed, odd=seed % 2 == 1).program()
