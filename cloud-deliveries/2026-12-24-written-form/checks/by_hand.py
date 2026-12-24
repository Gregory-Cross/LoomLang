"""Texts with documents that were written by hand from the edition's table of forms. A trip there and back cannot
see a mistake that reader and writer share, such as swapped operands. This can."""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else __file__.rsplit('/', 2)[0] + '/tool')
import loomtext as L
def one(body, sites, pool, top='body', head='main(x)', more='', edition=''):
    return f'{edition}{head} = {body}\n{more}', {'main': {'parameters': ['x'], 'root': top, 'sites': sites}}, pool
X = ['local', 'main.x']; E4 = 'edition 4\n'
CASES = {
 'minus keeps its order': one('x - 1', {'body': ['prim', 'sub', ['body-left', 'body-right']], 'body-left': X, 'body-right': ['literal', '1']}, {'1': 1}),
 'chain from the left': one('x - 1 - 2', {'body': ['prim', 'sub', ['body-left', 'body-right']], 'body-left': ['prim', 'sub', ['body-left-left', 'body-left-right']],
    'body-left-left': X, 'body-left-right': ['literal', '1'], 'body-right': ['literal', '2']}, {'1': 1, '2': 2}),
 'times before plus': one('1 + x*x', {'body': ['prim', 'add', ['body-left', 'body-right']], 'body-left': ['literal', '1'], 'body-right': ['prim', 'mul', ['body-right-left', 'body-right-right']],
    'body-right-left': X, 'body-right-right': X}, {'1': 1}, edition=E4),
 'less': one('if x < 1 then 2 else 3', {'body': ['case_of', 'body-look', 'order', [[0, 'body-then']], 'body-else'], 'body-look': ['prim', 'compare', ['body-look-left', 'body-look-right']],
    'body-look-left': X, 'body-look-right': ['literal', '1'], 'body-then': ['literal', '2'], 'body-else': ['literal', '3']}, {'1': 1, '2': 2, '3': 3}),
 'at least': one('if x >= 1 then 2 else 3', {'body': ['case_of', 'body-look', 'order', [[0, 'body-else']], 'body-then'], 'body-look': ['prim', 'compare', ['body-look-left', 'body-look-right']],
    'body-look-left': X, 'body-look-right': ['literal', '1'], 'body-else': ['literal', '3'], 'body-then': ['literal', '2']}, {'1': 1, '3': 3, '2': 2}),
 'guards': one('\n  if x = 0 then 1\n  if x > 5 then 2\n  x', {
    'body-if1': ['case_of', 'body-if1-look', 'order', [[1, 'body-if1-then']], 'body-if2'], 'body-if1-look': ['prim', 'compare', ['body-if1-look-left', 'body-if1-look-right']],
    'body-if1-look-left': X, 'body-if1-look-right': ['literal', '0'], 'body-if1-then': ['literal', '1'],
    'body-if2': ['case_of', 'body-if2-look', 'order', [[2, 'body-if2-then']], 'body'], 'body-if2-look': ['prim', 'compare', ['body-if2-look-left', 'body-if2-look-right']],
    'body-if2-look-left': X, 'body-if2-look-right': ['literal', '5'], 'body-if2-then': ['literal', '2'], 'body': X}, {'0': 0, '1': 1, '5': 5, '2': 2}, top='body-if1'),
 'let': one('\n  let a = x + 1\n  a', {'a': ['let', 'a-is', 'body'], 'a-is': ['prim', 'add', ['a-is-left', 'a-is-right']], 'a-is-left': X, 'a-is-right': ['literal', '1'],
    'body': ['local', 'main.a']}, {'1': 1}, top='a'),
 'position': one('x[1][0]', {'body': ['get', 'body-of', 'body-at'], 'body-of': ['get', 'body-of-of', 'body-of-at'], 'body-of-of': X, 'body-of-at': ['literal', '1'], 'body-at': ['literal', '0']}, {'1': 1, '0': 0}),
 'built and looked up': one('<truth.1, truth.1(<>), yes>', {'body': ['tuple', ['body-0', 'body-1', 'body-2']], 'body-0': ['literal', 'yes'], 'body-1': ['case', 'truth', 1, 'body-1-in'], 'body-1-in': ['tuple', []],
    'body-2': ['literal', 'yes']}, {'yes': ['case', 'truth', 2, 1, '<>'], '<>': ['tuple', []]}, more='yes = truth.1\n'),
 'names of the writer': one('sum:(l:x + 1)', {'sum': ['prim', 'add', ['l', 'sum-right']], 'l': X, 'sum-right': ['literal', '1']}, {'1': 1}, top='sum'),
 'one site twice': one('a:x + a:x', {'body': ['prim', 'add', ['a', 'a']], 'a': X}, {}),
 'case': one('case x\n  option.1(v) -> v\n  else -> length(x)', {'body': ['case_of', 'body-look', 'option', [[1, 'body-1']], 'body-else'], 'body-look': X, 'body-1': ['local', 'main.body.b0'],
    'body-else': ['length', 'body-else-of'], 'body-else-of': X}, {}),
 'is not': one('if x is not truth.1 then 0 else 1', {'body': ['case_of', 'body-look', 'truth', [[1, 'body-else']], 'body-then'], 'body-look': X, 'body-else': ['literal', '1'], 'body-then': ['literal', '0']}, {'1': 1, '0': 0}),
 'division': one('divmod(x, 7)[1]', {'body': ['get', 'body-of', 'body-at'], 'body-of': ['prim', 'divmod', ['body-of-left', 'body-of-right']], 'body-of-left': X, 'body-of-right': ['literal', '7'], 'body-at': ['literal', '1']}, {'7': 7, '1': 1}, edition=E4),
 'binary': one('m', {'body': ['literal', 'm']}, {'m': ['natural', 3, '011']}, more='m = 0b110\n'),
}
rules = 'main(x) = f(x, 1)\nf(option.1(v), w) = v - w\nf(u, order.0) = u\n'
CASES['rules'] = (rules, {'main': {'parameters': ['x'], 'root': 'body', 'sites': {'body': ['call', 'f', ['body-0', 'body-1']], 'body-0': X, 'body-1': ['literal', '1']}},
 'f': {'parameters': ['p1', 'p2'], 'rules': [{'patterns': [['con', 'option', 1, [['var', 'v']]], ['var', 'w']], 'body': 'rule-0'}, {'patterns': [['var', 'u'], ['con', 'order', 0, []]], 'body': 'rule-1'}],
  'sites': {'rule-0': ['prim', 'sub', ['rule-0-left', 'rule-0-right']], 'rule-0-left': ['local', 'f.r0.v'], 'rule-0-right': ['local', 'f.r0.w'], 'rule-1': ['local', 'f.r1.u']}}}, {'1': 1})
bad = 0
for name, (text, defs, pool) in CASES.items():
    want = {'program': {'entry': 'main', 'definitions': defs}, 'declarations': [], 'builtin_pool': [], 'pool': pool}
    try: got = L.Program(text).doc
    except L.Refused as e: got = str(e)
    same = L.raw(got) == L.raw(want); back = L.write(want) if same else ''
    if same: same = L.raw(L.Program(back).doc) == L.raw(want)
    if not same: bad += 1; print('DIFFERENT', name, '\n  want', L.raw(want), '\n  got ', L.raw(got))
print(len(CASES) - bad, 'of', len(CASES), 'texts give the document written by hand'); sys.exit(bad > 0)
