"""Start documents of 0316 and 0319, rebuilt from their data files. Used as a module. Set SRC."""
import json, glob, hashlib, os
SRC = os.environ['SRC']                       # folder with the exports 0316, 0319, 0323
D16, D19, D23 = (glob.glob(f'{SRC}/{k}/dot-deliveries/2026-12-22-DOT-{k}-*')[0] for k in ('0316', '0319', '0323'))
sha = lambda b: hashlib.sha256(b).hexdigest()
def load(p): return json.load(open(p, encoding='utf-8'))
def rows(d, pat): return [json.loads(l) for f in sorted(glob.glob(f'{d}/{pat}')) for l in open(f, encoding='utf-8')]

# Values: int, ('t', items...), ('c', choice, ordinal, payload)
def val16(v):
    if isinstance(v, int): return v
    return ('c', v[1], v[2], val16(v[3])) if v[0] == 'case' else ('t', *map(val16, v[1:]))
def val19(v):
    if isinstance(v, int): return v
    if len(v) == 3 and isinstance(v[0], str): return ('c', v[0], v[1], val19(v[2]))
    return ('t', *map(val19, v))
def ones(n):
    s = lambda x: ('c', 'signed', 0, x); one = ('t', *[s(1)] * n)
    return ('t', n, n, ('t', *[one] * n), ('t', *[s(n)] * n), ('c', 'certificate', 0, ('t', 1, one)))
def payload(r):
    p = r['payload']
    return ones(p[1]) if isinstance(p, list) and p[0] == 'dense-ones' else val16(p)

class Pool:
    def __init__(self, pool, counts, name):
        self.pool, self.counts, self.name, self.by = dict(pool), counts, name, {}
        for k in pool: self.by[self.read(k)] = k
    def read(self, k):
        v = self.pool[k]
        if isinstance(v, int): return v
        return ('t', *map(self.read, v[1])) if v[0] == 'tuple' else ('c', v[1], v[3], self.read(v[4]))
    def put(self, v, label=None):
        if v in self.by: return self.by[v]
        e = v if isinstance(v, int) else ['tuple', [self.put(x) for x in v[1:]]] if v[0] == 't' else \
            ['case', v[1], self.counts[v[1]], v[2], self.put(v[3])]
        k = label or f'{self.name}{len(self.pool)}'
        self.by[v] = k; self.pool[k] = e
        return k
BASE = {'order': 3, 'option': 2, 'truth': 2}
def ctx(adm, m, build, k, h, prof, prog):
    return {'admission': adm, 'admission_map': m, 'build': build, 'descriptors': {'canonical': k, 'hash': h, 'profile': prof},
            'export': 'b', 'program': prog, 'schedule': 'no-external-interruption', 'scope': 'serial-root'}
def dump(d): return (json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
def start16(doc, v, W, C, key, profile='a4-pair'):
    p = Pool(doc['pool'], {**BASE, **dict(doc['declarations'])}, 'pnew'); root = p.put(v)
    return dump({'batch': 'DOT0316', 'start': key, 'context': ctx('dot0316', 'dot0316-map', 'dot-study', 'K0', 'H0', profile, 'arithmetic-libraries'),
        'pool': p.pool, 'admissions': {'input': root}, 'offered': ['input'], 'grant': {'W': W, 'C': C}, 'declarations': doc['declarations'],
        'program': doc['program'], 'selection': [doc['program']['entry'], 'entry', 1], 'builtin_pool': doc['builtin_pool']})
DECL19 = {'pcert': 2, 'claim': 3, 'prime': 1, 'composite': 1, 'unknown': 1}
def start19(v, key):
    p = Pool({}, {**BASE, **DECL19}, 'v')
    for n, x in enumerate(('zero', 'one', 'two', 'three', 'four')): p.put(n, x)
    e = ('t',); p.put(e, 'empty')
    for k, c in (('true', ('truth', 1)), ('false', ('truth', 0)), ('none', ('option', 0)), ('prime', ('prime', 0)), ('composite', ('composite', 0)), ('unknown', ('unknown', 0))):
        p.put(('c', *c, e), k)
    root = p.put(v)
    return dump({'batch': 'DOT0319', 'start': key, 'context': ctx('author', 'map', 'draft-e4-js', 'educational', 'candidate-label', 'a4-pair', 'pratt-checker'),
        'pool': p.pool, 'admissions': {'input': root}, 'offered': ['input'], 'grant': {'W': 10**7, 'C': 10**7}, 'declarations': [list(x) for x in DECL19.items()],
        'program': load(f'{D19}/PROGRAM-E4.json'), 'selection': ['check', 'entry', 1], 'builtin_pool': ['empty', 'none']})

_doc = {}
def program(kind, arm='new'):
    k = 'gcd-program.json' if kind == 'gcd' else f'{kind}-{arm}-program.json'
    return _doc.setdefault(k, load(f'{D16}/{k}'))
def bank():
    """(kind,key) -> source row of 0316 or 0319"""
    b = {(r['kind'], r['key']): r for pat in ('panel-*.jsonl', 'curves-*.jsonl', 'SYSTEM-REFINEMENT.jsonl') for r in rows(D16, pat)}
    b.update({('gcd', r['key']): r for r in rows(D16, 'gcd-[0-9]*.jsonl')})
    b.update({('prime', r['id']): r for r in rows(D19, 'CERTIFICATES-*.jsonl')})
    return b
def document(kind, key, b):
    if kind == 'primitive': return open(f'{D16}/{key}.json', 'rb').read()
    r = b[kind, key]
    if kind == 'prime': return start19(val19(r['input']), key)
    price = r['price'] if kind == 'gcd' else r['new']['price']
    return start16(program(kind), payload(r), price[0], price[1], key if kind == 'gcd' else f'{kind}-{key}')
