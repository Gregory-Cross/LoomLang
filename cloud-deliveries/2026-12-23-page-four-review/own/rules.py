"""rules.py SEED N : drawn starts with calls of ruled definitions: bare nones as arguments, nested patterns that match, one of the seven in the bodies"""
import sys, json, random, draw as dl
R = random.Random(int(sys.argv[1]))
def one(i):
    S = {}; pool = {'n': R.randrange(1, 9), 'e': ['tuple', []], 'o': ['case', 'option', 2, 0, 'e'], 'c': ['case', 'a', 2, 0, 'n'], 'g': ['case', 'a', 2, 1, 'c'], 'z': 0, 't': ['case', 'a', 2, 1, 'e']}
    if R.random() < .5: del pool['z']
    if R.random() < .3: del pool['o']
    lits = [k for k in pool if k != 'e']
    def put(x): k = f's{len(S)}'; S[k] = x; return k
    def arg(d=2):
        r = R.random()
        if d and r < .35: return put(['case_of', arg(d - 1), 'truth', [], put(['literal', 'n'])])      # a bare none
        if d and r < .5: return put(['let', arg(d - 1), arg(d - 1)])
        if d and r < .65: return put(['case', 'a', R.randrange(2), arg(d - 1)])
        if d and r < .75: return put(['prim', R.choice(dl.SEVEN), [put(['literal', R.choice(lits)]), put(['literal', 'n'])]])
        return put(['literal', R.choice(lits)])
    k = R.randrange(1, 3); body = put(['call', 'f', [arg() for _ in range(k)]])
    if R.random() < .3: body = put(['let', arg(), body])
    if R.random() < .3: body = put(['case_of', body, 'a', [[0, put(['literal', 'n'])]], put(['literal', 'n'])])
    F = {}; rules = []
    for q in range(R.randrange(1, 4)):
        vs = []
        def pat(d=0):
            if d and R.random() < .5 or R.random() < .25: vs.append(f'v{len(vs)}'); return ['var', vs[-1]]
            return ['con', *R.choice([('a', 0), ('a', 1), ('a', 1), ('option', 0)]), [pat(d + 1)] if d < 2 and R.random() < .75 else []]
        ps = [pat() for _ in range(k)]; b = f'b{q}'
        if vs: F[b] = ['prim', R.choice(dl.SEVEN), [b + 'x', b + 'y']]; F[b + 'x'] = ['local', f'f.r{q}.{R.choice(vs)}']; F[b + 'y'] = ['local', f'f.r{q}.{R.choice(vs)}']
        else: F[b] = ['literal', 'n']
        rules.append({'patterns': ps, 'body': b})
    D = dl.doc(f'r{i}', pool, 'n', S, body, 9, 9, [['a', 2]], {'f': {'parameters': ['p', 'q'][:k], 'rules': rules, 'sites': F}})
    D['selection'] = ['d', 'entry', 1]; D['grant'] = {'W': R.choice([10 ** 5, 10 ** 5, R.randrange(3, 200)]), 'C': R.choice([99, 99, R.randrange(9)])}
    if R.random() < .25: D['context']['schedule'] = {'selection': R.choice([['d', k, 1] for k, x in S.items() if x[0] not in ('let', 'case_of')] + [['f', k, 1] for k in F]), 'after': R.choice(['before-quote', 'hold', 'commit']), 'cause': 'c'}
    return D
for i in range(int(sys.argv[2])): print(json.dumps(one(i), ensure_ascii=False, separators=(',', ':')))
