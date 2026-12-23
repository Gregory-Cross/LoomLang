"""The ten programs: marks of the draft rule and of the author's method, against the frozen hand marks (typed below from FREEZE.md)."""
from names import *
from ten import TEN
del TEN['P9 one name twice']
TEN["P9'"] = dict(f=dict(parameters=['x'], rules=[dict(patterns=[['con', 'option', 1, [['var', 'b0']]]], body='k'), dict(patterns=[['var', 'q']], body='r0')],
    sites={'k': ['local', 'f.r0.b0'], 'r0': ['case_of', 'sq', 'option', [[0, 'b']], 'e'], 'sq': ['local', 'f.r1.q'], 'b': ['local', 'f.r0.b0'], 'e': ['local', 'f.r1.q']}))
HAND = {   # definition: moment-or-read-path label -> names; labels are resolved by site below
'P1 keep': 'f: s.b0 s.b0|mn n|pa a|k2 k|e a|s.else n k|s.out n a k',
'P2 drop': 'f: start u|s.b0 s.b0|mn n|e n|s.out n',
'P3 swap': 'f: s.b0 s.b0|mn n|jb b|ja a|s.else n|ea a|eb b|s.out n a b',
'P4 rules': 'f: rule0 x y|t2 r0.v|t3 r0.w|rule1 x y r1.q|r2 r1.r',
'P5 branches': 'f: start c|si i|s.b0 s.b0 b|x1 b|s.out b|z1 a|z2 l',
'P6 lets': 'f: nx x|y2 n|zi o|z.let z',
'P7 same child': 'f: r#2 x|q#2 y',
'P8 same let and call': 'f: l2#1 l|l1#2 x|l2#2 l|o.let o|g1 w; h: start q|h1#2 p',
"P9'": 'f: rule0 x|k r0.b0|rule1 x|r0.b0 r1.q|b r0.b0|e r1.q|r0.out r1.q',
'P10 dead branch': 'f: s.b0 s.b0 n x|d w|s.b1 s.b1 w|gx x|j2 n|j3 t|s.out n w x; h: h1 p'}
def label(g, d, path, mo):
    """site label of a mark, with #run for a child reached twice"""
    z = g['definitions'][d]
    if mo == 'start': return 'start' if path[0] == 'root' else 'rule%d' % path[1]
    n = 1 if path[0] == 'root' else 2; s = z['root'] if n == 1 else z['rules'][path[1]]['body']; run = ''
    steps = path[n:]; last = None
    if mo in ('sel', 'else'): last = steps[-1]; steps = steps[:-1]
    for i in steps:
        a = z['sites'][s]
        if a[0] == 'let': s = a[1 + i]
        elif a[0] == 'case_of': s = a[1] if i == 0 else a[3][i - 1][1] if i <= len(a[3]) else a[4]
        else:
            if a[0] == 'prim' and a[2][0] == a[2][1]: run = '#%d' % (i + 1)
            s = kids(a)[i]
    return {'read': s, 'let': s + '.let', 'sel': '%s.b%d' % (s, (last or 1) - 1), 'else': s + '.else', 'outside': s + '.out'}[mo] + run
def show(g, M):
    out = {}
    for (d, p, mo), ns in M.items():
        if ns: out.setdefault(d, {}).setdefault(label(g, d, p, mo), set()).update(n[len(d) + 1:] for n in ns)
    return out
tot = {}
for name, prog in TEN.items():
    g = {'entry': 'f', 'definitions': prog}; hand = {}
    for part in HAND[name].split('; '):
        d, r = part.split(': '); hand[d] = {x.split()[0]: set(x.split()[1:]) for x in r.split('|')}
    line = [name]
    for who, M in (('draft', draft(g)), ('text', author(g, 'text')), ('points', author(g, 'points'))):
        got = show(g, M); ok = got == hand; line.append('%s %s' % (who, 'agrees' if ok else 'DIFFERS'))
        if not ok:
            for d in set(got) | set(hand):
                for k in set(got.get(d, {})) | set(hand.get(d, {})):
                    a, b = got.get(d, {}).get(k), hand.get(d, {}).get(k)
                    if a != b: line.append('\n    %s %s: method %s, hand %s' % (d, k, sorted(a or []), sorted(b or [])))
    print(' | '.join(line))
