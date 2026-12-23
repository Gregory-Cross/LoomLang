"""Memory of the evaluator during a run whose result is small: memory.py IMAGE"""
import sys, concurrent.futures as F, lang, printing as p
X, L = lang.X, lang.L
def loop(n): return {'main': (['x'], ('length', ('call', 'go', X('x'), ('tuple', X('x'))))), 'go': (['n', 'l'], ('of', ('compare', X('n'), L(0)), 'order', [(1, 'b', X('l'))], ('call', 'go', ('sub', X('n'), L(1)), ('tuple', X('n'), X('n')))))}, n
def waits(n): return {'main': (['x'], ('call', 'go', X('x'))), 'go': (['n'], ('of', ('compare', X('n'), L(0)), 'order', [(1, 'b', X('n'))], ('let', 'r', ('call', 'go', ('sub', X('n'), L(1))), X('r'))))}, n
def grows(n): return {'main': (['x'], ('length', p.nested(1)[0]['main'][1])), 'go': p.nested(1)[0]['go']}, n
with F.ThreadPoolExecutor(3) as e:
    for (w, i, q, n), h, l in e.map(p.job, [('list', sys.argv[1], q, n) for q, ns in ((loop, (100, 400, 1600)), (waits, (50, 200, 800)), (grows, (100, 400, 1600))) for n in ns]):
        print('%-6s %5d exit %s largest_alive %s memory %s MB, record %s bytes' % (q.__name__, n, h[0], p.json.loads(l)['largest_alive'], h[3], h[1]), flush=True)
