"""plant.py EVALUATOR STARTS.jsonl : plants one fault at a time in a copy of e4.py; each must be noticed by compare.py."""
import sys, os, subprocess, tempfile, shutil, concurrent.futures as F
H = os.path.dirname(os.path.abspath(__file__)); src = open(H + '/e4.py').read()
FAULTS = [('certified one width later', "b >= bits(s.W) + 2: Q", "b >= bits(s.W) + 3: Q"), ('certified by the grant', "b >= bits(s.W) + 2: Q", "b >= bits(s.init[0]) + 2: Q"),
 ('image keeps minus', "{'minus': e['minus'] + C,", "{'minus': e['minus'],"), ('image strict', "<= e['minus'] + C else", "< e['minus'] + C else"),
 ('pieces never join', "return iv(0, u) if p == 0 and l == 0 else", "return"), ('certified quote asks 0', "[None, None] if cert else [w, None]", "[None, 0] if cert else [w, None]"),
 ('certified without d', "[None if cert else w - W, only(Dm)]", "[None if cert else w - W, None if cert else only(Dm)]"), ('certified upper end', "{'minus': 1, 'plus': a, 'power': b}", "{'minus': 0, 'plus': a, 'power': b}"),
 ('wrong kind pays 1 more', "'work', sh + 1, 0, Q, lambda: ({'construction': 0", "'work', sh + 2, 0, Q, lambda: ({'construction': 0"), ('wrong kind route', "op + '.wrong-kind' if op in SEVEN else", "'wrong-kind' if op in SEVEN else"),
 ('wrong kind gives builtin', "s.none = o[0] if o else", "s.none ="), ('tuple counts its arity', "def h(v): return bits(v.n) if v.k == 'natural' else 1", "def h(v): return bits(v.n) if v.k == 'natural' else 1 + len(v.f) * (v.k == 'tuple')"),
 ('work deficit of a wrong kind shows c', "L['deficits'] = [w - W, 0]", "L['deficits'] = [w - W, None]"), ('zero divisor by b', "'method': 'zero-mark' if b == 1", "'method': 'zero-mark' if y == 0"),
 ('remainder first', "n1, n2 = V('natural', s.name(), q), V('natural', s.name(), r)", "n2, n1 = V('natural', s.name(), r), V('natural', s.name(), q)"), ('far has a size pass', "if not near: size = None;", "if not near:"),
 ('near to a', "near = b <= bits(a)", "near = b < bits(a)"), ('and S', "return mkset(a) if a == b else iv(1, n)", "return iv(1, n)"), ('xor S', "iv(1, max(1, a - 1))\ndef", "iv(1, a)\ndef"),
 ('no subtract if q=0', "if q else [])", "if 1 else [])"), ('work first', "'work' if w > W else 'construction')", "'construction' if c > C else 'work')"), ('hold route', "if prow in ('add', 'sub'):", "if prow:"),
 ('empty tuple is always builtin', "s.empty = e[0] if e else", "s.empty ="), ('stop frames', "if pp or hook == 'before-quote':", "if pp:")]
def go(a):
    n, x, y = a
    if src.count(x) != 1: return n, 'BAD PLANT %d' % src.count(x)
    d = tempfile.mkdtemp(); open(d + '/e4.py', 'w').write(src.replace(x, y)); shutil.copy(H + '/compare.py', d)
    p = subprocess.run([sys.executable, '-B', d + '/compare.py', sys.argv[1], sys.argv[2], 'ordinary'], capture_output=True, text=True); shutil.rmtree(d)
    return n, next((l for l in p.stdout.splitlines() if 'different' in l), p.stderr[-300:])
if len(sys.argv) > 3: FAULTS = [f for f in FAULTS if f[0] in sys.argv[3:]]
with F.ThreadPoolExecutor(2) as X: res = list(X.map(go, FAULTS))
for n, r in res: print(f'{n}: {r}')
print(sum(' runs, 0 ' not in r and 'different' in r for _, r in res), 'of', len(res), 'noticed')
