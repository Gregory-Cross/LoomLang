"""The live refusal against the stack guard at the 65th frame, and against the three planned stops. L in the environment, as in proto.py."""
import sys; sys.path.insert(0,"tools")
from proto import *
def end(d, L):
    g = run(image(d), d, L); r = [x for x in g['rows'] if x['kind'] == 'private-event'][-1]; s = r['terminal'].get('stop', {}); l = g['live']
    return dict(code=g['code'], calls=sum(nodes_op == 'call' for nodes_op in [x.get('event') for x in g['rows']]), stop=(s.get('axis') or s.get('cause'), s.get('phase'), s.get('after')), released=r['holds_released'], blocks=(l['blocks_allocated'], l['blocks_freed']), held=l['held_before_close'], left=g['left'], most=g['most'], checks=g['checks'][-1])
n = lambda k: {'main': (['x'], ('call', 'g', [('x', 'x')])), 'g': (['n'], ('of', ('prim', 'compare', ('x', 'n'), ('lit', 0)), 'order', [(1, 'z', ('lit', 5))], ('prim', 'add', ('lit', 1), ('call', 'g', [('prim', 'sub', ('x', 'n'), ('lit', 1))]))))}
def doc(defs, x, W=10**6, C=10**6, sched=None):
    d = document(defs, x, dict(W=W, C=C), 'a4-pair', sched); return d
d = doc(n(0), 100); a = end(d, 10**9); print("guard, large L:", a); k = sum(a['checks'][1:4]); print("L one less:", end(d, k - 1))
s = doc({'main': (['x'], ('prim', 'mul', ('x', 'x'), ('x', 'x')))}, 1000)
o = [k for k, v in s['program']['definitions']['main']['sites'].items() if v[0] == 'prim'][0]
for after in ('before-quote', 'hold', 'commit'):
    t = doc({'main': (['x'], ('prim', 'mul', ('x', 'x'), ('x', 'x')))}, 1000, sched={'selection': ['main', o, 1], 'after': after, 'cause': 'test'}); print(after, end(t, 20)); print(after, "L large", end(t, 1000)['stop'], end(t, 1000)['most'])
print("entry, L 0:", {k: v for k, v in end(s, 0).items()})
