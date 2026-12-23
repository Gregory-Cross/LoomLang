"""The ten programs of FREEZE.md, in the forms of L-f. Site names are written; pool labels: zero one u(empty tuple) T0 T1 (truth cases)."""
CMP = {'c': ['prim', 'compare', ['cn', 'c0']], 'cn': None, 'c0': ['literal', 'zero']}
def L(b): return ['local', b]
def K(l): return ['literal', l]
def loop(d, extra, jump, els):
    s = {'s': ['case_of', 'c', 'order', [[2, 'j']], els], 'c': ['prim', 'compare', ['cn', 'c0']],
         'cn': L(d + '.n'), 'c0': K('zero'), 'j': ['call', d, ['m'] + jump], 'm': ['prim', 'sub', ['mn', 'm1']],
         'mn': L(d + '.n'), 'm1': K('one')}
    s.update(extra); return s
def P(**defs): return defs
TEN = {
'P1 keep': P(f=dict(parameters=['n', 'a', 'k'], root='s', sites=loop('f', {'p': ['prim', 'add', ['pa', 'pk']],
      'pa': L('f.a'), 'pk': L('f.k'), 'k2': L('f.k'), 'e': L('f.a')}, ['p', 'k2'], 'e'))),
'P2 drop': P(f=dict(parameters=['n', 'u'], root='s', sites=loop('f', {'z': K('zero'), 'e': L('f.n')}, ['z'], 'e'))),
'P3 swap': P(f=dict(parameters=['n', 'a', 'b'], root='s', sites=loop('f', {'jb': L('f.b'), 'ja': L('f.a'),
      'e': ['tuple', ['ea', 'eb']], 'ea': L('f.a'), 'eb': L('f.b')}, ['jb', 'ja'], 'e'))),
'P4 rules': P(f=dict(parameters=['x', 'y'], rules=[
      dict(patterns=[['con', 'option', 1, [['var', 'v']]], ['var', 'w']], body='j'),
      dict(patterns=[['var', 'q'], ['var', 'r']], body='q3')],
      sites={'j': ['call', 'f', ['jv', 't']], 'jv': L('f.r0.v'), 't': ['tuple', ['t1', 't2', 't3']], 't1': L('f.r0.w'),
             't2': L('f.r0.v'), 't3': L('f.r0.w'), 'q3': ['tuple', ['r1', 'r2']], 'r1': L('f.r1.r'), 'r2': L('f.r1.r')})),
'P5 branches': P(f=dict(parameters=['i', 'a', 'b', 'c'], root='l', sites={
      'l': ['let', 's', 'after'], 's': ['case_of', 'si', 'option', [[0, 'x0']], 'x1'], 'si': L('f.i'), 'x0': L('f.a'),
      'x1': L('f.b'), 'after': ['tuple', ['z1', 'z2']], 'z1': L('f.a'), 'z2': L('f.l')})),
'P6 lets': P(f=dict(parameters=['x'], root='o', sites={
      'o': ['let', 'n', 'z'], 'n': ['let', 'nx', 'nb'], 'nx': L('f.x'), 'nb': ['tuple', ['y1', 'y2']],
      'y1': L('f.n'), 'y2': L('f.n'), 'z': ['let', 'zi', 'zb'], 'zi': L('f.o'), 'zb': K('zero')})),
'P7 same child': P(f=dict(parameters=['x', 'y'], root='t', sites={
      't': ['tuple', ['a', 'b']], 'a': ['prim', 'add', ['r', 'r']], 'r': L('f.x'), 'b': ['prim', 'sub', ['q', 'q']], 'q': L('f.y')})),
'P8 same let and call': P(f=dict(parameters=['x', 'w'], root='o', sites={
      'o': ['let', 'a', 'g'], 'a': ['prim', 'add', ['l', 'l']], 'l': ['let', 'li', 'lb'], 'li': L('f.x'),
      'lb': ['call', 'h', ['l1', 'l2']], 'l1': L('f.x'), 'l2': L('f.l'),
      'g': ['call', 'h', ['g1', 'g2']], 'g1': L('f.w'), 'g2': K('zero')}),
      h=dict(parameters=['p', 'q'], root='hr', sites={'hr': ['prim', 'add', ['h1', 'h1']], 'h1': L('h.p')})),
'P9 one name twice': P(f=dict(parameters=['x'], root='s', sites={
      's': ['case_of', 's.b0', 'option', [[0, 'k'], [1, 'b']], None], 's.b0': ['let', 'i', 'ib'], 'i': L('f.x'),
      'ib': ['tuple', ['i1']], 'i1': L('f.s.b0'), 'k': L('f.s.b0'), 'b': ['tuple', ['b1', 'b2']],
      'b1': L('f.s.b1'), 'b2': L('f.s.b1')})),
'P10 dead branch': P(f=dict(parameters=['n', 'w', 'x'], root='s', sites={
      's': ['case_of', 'k', 'truth', [[0, 'd'], [1, 't']], None], 'k': K('T1'), 'd': L('f.w'),
      't': ['let', 'g', 'j'], 'g': ['call', 'h', ['gx']], 'gx': L('f.x'), 'j': ['call', 'f', ['j1', 'j2', 'j3']],
      'j1': L('f.n'), 'j2': L('f.n'), 'j3': L('f.t')}),
      h=dict(parameters=['p'], root='h1', sites={'h1': L('h.p')})),
}
