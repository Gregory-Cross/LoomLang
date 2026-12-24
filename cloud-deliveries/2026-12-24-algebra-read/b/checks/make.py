"""Make the program for the shelf from the author's: any prime in place of 2, 3, 5, 7, and no limit on the degree. make.py CHECKER.json NEW.json [LEAN.txt]"""
import copy, json, sys
from pathlib import Path
from rival import mkdef, L, K, C, P, G, ORD
t = json.loads(Path(sys.argv[1]).read_text()); d = t['program']['definitions']; one, zero, two = K('one'), K('zero'), K('two')
assert list(d)[22] == 'f_prime' and list(d)[48] == 'f_mod' and len(d) == 53
# p is prime: at least 2, and no number from 2 on whose square isn't larger than p divides it
d['f_prime'] = mkdef('f_prime', ['p'], ORD(L('p'), two, zero, C('f_nodiv', L('p'), two), C('f_nodiv', L('p'), two)))
step = ORD(G(P('divmod', L('p'), L('d')), 'one'), zero, zero, zero, C('f_nodiv', L('p'), P('add', L('d'), one)))
d['f_nodiv'] = mkdef('f_nodiv', ['p', 'd'], ORD(P('mul', L('d'), L('d')), L('p'), step, step, one))
# the first question of f_mod, whether the degree is below 7, is left out
m = d['f_mod']; s = m['sites']; root = s[m['root']]; assert root[0] == 'case_of' and [a[0] for a in root[3]] == [0, 1, 2]
m['root'] = root[3][1][1]; keep = set()
def walk(o):
    keep.add(o); v = s[o]
    kids = {'local': [], 'literal': [], 'call': v[2:3], 'prim': v[2:3], 'length': [v[1:]], 'get': [v[1:]], 'let': [v[1:]], 'tuple': [v[1]], 'case': [v[3:]]}.get(v[0]) if v[0] != 'case_of' else [[v[1]] + [a[1] for a in v[3]] + ([v[4]] if v[4] else [])]
    for l in kids: [walk(k) for k in l]
walk(m['root']); m['sites'] = {k: v for k, v in s.items() if k in keep}
assert all(v[0] != 'local' or 'f_mod.' in v[1] and v[1].split('.')[1] in ('f', 's') for v in m['sites'].values())
Path(sys.argv[2]).write_text(json.dumps(t, separators=(',', ':'), ensure_ascii=False) + '\n')
if len(sys.argv) > 3:                            # the new definitions in Lean, for reference/lean/E4-shelf/Shelf4/Poly/Program.lean
    names = list(d); pool = t['pool']
    def lit(k):
        v = pool[k]
        if type(v) is int: return f'(.nat {v})'
        if v[0] == 'tuple': return '(.tuple [' + ', '.join(map(lit, v[1])) + '])'
        return f'(.case ⟨"{v[1]}", {v[2]}⟩ {v[3]} {lit(v[4])})'
    def lean(n):
        q = d[n]; s = q['sites']
        def e(o, env):
            v = s[o]; w = f'⟨"{n}", "{o}"⟩'
            if v[0] == 'local': return f'(.loc {w} {env.index(v[1])})'
            if v[0] == 'literal': return f'(.lit {w} {lit(v[1])})'
            if v[0] == 'call': return f'(.call {w} {names.index(v[1])} [' + ', '.join(e(x, env) for x in v[2]) + '])'
            if v[0] == 'prim': return f'(.prim {w} .{v[1]} {e(v[2][0], env)} {e(v[2][1], env)})'
            if v[0] == 'get': return f'(.get {w} {e(v[1], env)} {e(v[2], env)})'
            if v[0] == 'length': return f'(.len {w} {e(v[1], env)})'
            if v[0] == 'case_of': return f'(.caseOf {w} {e(v[1], env)} ⟨"order", 3⟩ [' + ', '.join(f'({j}, {e(b, [f"{n}.{o}.b{i}"] + env)})' for i, (j, b) in enumerate(v[3])) + '] none)'
            raise ValueError(v)
        return f'def body_{n} : Expr :=\n  {e(q["root"], [f"{n}.{p}" for p in q["parameters"]])[1:-1]}\ndef definition_{n} : Def := ⟨"{n}", {len(q["parameters"])}, .plain body_{n}⟩\n'
    Path(sys.argv[3]).write_text('\n'.join(map(lean, ('nmul', 'q_rem', 'f_prime', 'f_mmul', 'f_mod', 'f_nodiv'))))
