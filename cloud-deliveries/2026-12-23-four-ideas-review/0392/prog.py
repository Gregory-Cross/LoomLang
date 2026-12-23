"""Programs written by the reader. Same algorithms as the study, so that the prices can be compared."""
def tup(x): return tuple(map(tup, x)) if isinstance(x, list) else x
MUL = {'mul': (['a','b'], ('case', ('cmp','b',0), 0, 0, ('add','a',('mul','a',('sub','b',1)))))}
def rows(cell, extra=()):       # builders of a row in both ways
    X = tuple(extra)
    return {'chain': {'row': (['n',*X], ('go',0,'n',*X)),
      'go': (['i','n',*X], ('case', ('cmp','i','n'), ('tuple', cell, ('go',('add','i',1),'n',*X)), (), ()))},
      'table': {'row': (['n',*X], ('table','i','n',cell))}}
def squares(mode): return {**MUL, 'cell': (['i'], ('mul','i','i')), **rows(('cell','i'))[mode], 'main': (['x'], ('row','x'))}
def poly(mode): return {'coef': (['i','A'], ('case', ('cmp','i',('length','A')), ('get','A','i'), 0, 0)),
  'cell': (['i','A','B'], ('add',('coef','i','A'),('coef','i','B'))), 'max': (['a','b'], ('case',('cmp','a','b'),'b','a','a')),
  **rows(('cell','i','A','B'), 'AB')[mode],
  'main': (['x'], ('let','A',('get','x',0),('let','B',('get','x',1),('row',('max',('length','A'),('length','B')),'A','B'))))}
def reverse(mode): return {'cell': (['i','A','m'], ('get','A',('sub',('sub','m',1),'i'))),
  **rows(('cell','i','A','m'), 'Am')[mode], 'main': (['x'], ('let','n',('length','x'),('row','n','x','n')))}
# the cells of squares in one written tuple of four fields: plain E3, a flat row
def written4(): return {**MUL, 'cell': (['i'], ('mul','i','i')), 'main': (['x'], ('tuple',*[('cell',i) for i in range(4)]))}
def flat(v):                    # outside the program: chain of pairs -> flat row
    r = []
    while v: r.append(v[0]); v = v[1]
    return tuple(r)
# prefix sums, input = a row
P_CARRY = {'go': (['i','s','A','n'], ('case',('cmp','i','n'), ('let','t',('add','s',('get','A','i')), ('tuple','t',('go',('add','i',1),'t','A','n'))), (), ())),
  'main': (['x'], ('go',0,0,'x',('length','x')))}
P_TABLE = {'sum': (['i','A'], ('case',('cmp','i',0), 0, ('get','A',0), ('add',('sum',('sub','i',1),'A'),('get','A','i')))),
  'main': (['x'], ('table','i',('length','x'),('sum','i','x')))}
