"""costs.py STARTS.jsonl : how many of the 508 documents get another record under another answer (own evaluator changed, grants as they are)"""
import sys, os, tempfile, importlib.util, json
src = open(os.path.dirname(os.path.abspath(__file__)) + '/e4.py').read(); raws = [l.rstrip(b'\n') for l in open(sys.argv[1], 'rb')]
def load(t):
    s = importlib.util.spec_from_loader('x', None); m = importlib.util.module_from_spec(s); exec(compile(t, 'x', 'exec'), m.__dict__); return m
O = ('ordinary', 'linked-exact'); base = [[load(src).evaluate(r, o) for o in O] for r in raws] if 0 else None
m0 = load(src); base = [[m0.evaluate(r, o)[:2] for o in O] for r in raws]
def rep(*p):
    t = src
    for a, b in p: assert t.count(a) == 1, a; t = t.replace(a, b)
    m = load(t); new = [[m.evaluate(r, o)[:2] for o in O] for r in raws]; d = [i for i in range(len(raws)) if new[i] != base[i]]
    proj = lambda t: t.splitlines()[-1] if t else ''
    return len(d), 'documents,', sum(proj(a[1]) != proj(b[1]) for i in d for a, b in [(new[i][0], base[i][0])]), 'of them with another last line'
print('Q1 no, 2(m+1) steps:', *rep(("g = R + 1; c = bits(z)", "g = 2 * (m + 1); c = bits(z)")))
names = "n1, n2 = V('natural', s.name(), q), V('natural', s.name(), r); v = V('tuple', s.name(), f=[n1, n2])"
print('Q2 no, tuple first:', *rep((names, "a0 = s.name(); n1, n2 = V('natural', s.name(), q), V('natural', s.name(), r); v = V('tuple', a0, f=[n1, n2])")))
print('Q2 no, remainder first:', *rep((names, "n2 = V('natural', s.name(), r); n1 = V('natural', s.name(), q); v = V('tuple', s.name(), f=[n1, n2])")))
print('short division with R steps:', *rep(("g = 2 * R if short", "g = R if short")))
print('sharper S:', *rep(("iv(5, a + 4)", "iv(max(5, a - b + 4), a + 4)")))
