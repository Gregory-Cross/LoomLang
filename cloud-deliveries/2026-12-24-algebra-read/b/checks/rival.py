"""A rival that wasn't written to lose: for degree 2 and 3 a polynomial that ends in 1 splits exactly if a divisor of its constant is a root. It tries
d and c/d with both signs for d·d <= c, stops at the first root, and uses the product and division of edition 4. 0: splits, 1: can't be split.
rival.py TREE EVALUATOR CHECKER.json"""
import copy, json, sys
from pathlib import Path
import ask
L = lambda n: ('local', n); K = lambda n: ('literal', n); C = lambda f, *a: ('call', f, a); P = lambda o, a, b: ('prim', o, a, b)
G = lambda a, i: ('get', a, K(i)); Z = lambda i, a: ('case', 'zrow', i, a)
ORD = lambda a, b, lt, eq, gt: ('case_of', P('compare', a, b), 'order', [(0, lt), (1, eq), (2, gt)])
LET = lambda n, a, b: ('let', n, a, b)
def mkdef(name, params, e):
    sites = {}
    def emit(e, env):
        o = 'n' + str(len(sites)); sites[o] = None; t = e[0]
        if t == 'local': v = ['local', env[e[1]]]
        elif t == 'literal': v = list(e)
        elif t == 'call': v = ['call', e[1], [emit(a, env) for a in e[2]]]
        elif t == 'prim': v = ['prim', e[1], [emit(e[2], env), emit(e[3], env)]]
        elif t == 'get': v = ['get', emit(e[1], env), emit(e[2], env)]
        elif t == 'length': v = ['length', emit(e[1], env)]
        elif t == 'case': v = ['case', e[1], e[2], emit(e[3], env)]
        elif t == 'case_of': v = ['case_of', emit(e[1], env), e[2], [[i, emit(a, env)] for i, a in e[3]], None]
        elif t == 'let': v = ['let', emit(e[2], env), emit(e[3], {**env, e[1]: f'{name}.{o}'})]
        sites[o] = v; return o
    return {'parameters': params, 'root': emit(e, {p: f'{name}.{p}' for p in params}), 'sites': sites}
def rival(checker):
    t = copy.deepcopy(checker); d = t['program']['definitions']; one, zero = K('one'), K('zero')
    d['value'] = mkdef('value', ['f', 'x'], ORD(('length', L('f')), zero, Z(0, zero), Z(0, zero), C('add', G(L('f'), 'zero'), C('mul', L('x'), C('value', G(L('f'), 'one'), L('x'))))))
    # is x a root: 1, else 0
    d['root'] = mkdef('root', ['f', 'x'], ORD(C('size', C('value', L('f'), L('x'))), zero, zero, one, zero))
    # is d or -d a root; -d is zrow.1(d - 1)
    d['both'] = mkdef('both', ['f', 'd'], ORD(C('root', L('f'), Z(0, L('d'))), one, C('root', L('f'), Z(1, P('sub', L('d'), one))), one, one))
    go = C('walk', L('f'), L('c'), P('add', L('d'), one))
    d['walk'] = mkdef('walk', ['f', 'c', 'd'], ORD(P('mul', L('d'), L('d')), L('c'), C('try', L('f'), L('c'), L('d')), C('try', L('f'), L('c'), L('d')), one))
    d['try'] = mkdef('try', ['f', 'c', 'd'], LET('q', P('divmod', L('c'), L('d')), ORD(G(L('q'), 'one'), zero, go,
        ORD(C('both', L('f'), L('d')), one, ORD(C('both', L('f'), G(L('q'), 'zero')), one, go, zero, zero), zero, zero), go)))
    body = LET('c', C('size', G(L('f'), 'zero')), ORD(L('c'), zero, zero, zero, C('walk', L('f'), L('c'), one)))
    d['rival'] = mkdef('rival', ['f'], ORD(C('f_monic', L('f')), one, K('two'), ORD(C('f_len', L('f')), K('five'), body, K('two'), K('two')), K('two')))
    t['program']['entry'] = 'rival'; return t
if __name__ == '__main__':
    run, go = ask.setup(*sys.argv[1:3]); checker = json.loads(Path(sys.argv[3]).read_text()); r = rival(checker)
    big = 10**6 + 3
    rows = [('x^2 + 2', [2, 0, 1], ask.E(2, 0)), ('x^2 + 1', [1, 0, 1], ask.M((3, [1, 0, 1]))), ('x^3 - 2', [-2, 0, 0, 1], ask.E(2, 0)),
            ('x^3 - 3x - 1', [-1, -3, 0, 1], ask.M((2, [1, 1, 0, 1]))), ('x^3 - x', [0, -1, 0, 1], ask.P([0, 1], [-1, 0, 1])), ('x^2 - 1', [-1, 0, 1], ask.P([1, 1], [-1, 1])),
            ('x^3 + x + 101', [101, 1, 0, 1], ask.M((2, [1, 1, 0, 1]))), ('x^3 + x + 10007', [10007, 1, 0, 1], ask.M((2, [1, 1, 0, 1]))),
            ('x^3 + x + 1000003', [big, 1, 0, 1], ask.M((2, [1, 1, 0, 1]))), ('x^2 - 1000003^2', [-big * big, 0, 1], ask.P([-big, 1], [big, 1]))]
    run.TIME = 60
    for n, f, c in rows:
        a = go(checker, (ask.poly(f), c), 'a4-pair'); b = go(r, ask.poly(f), 'a4-pair')
        print(n, '| evidence checked:', a[0][1], a[1], '| searched:', *(b[0]), b[1], flush=True)
