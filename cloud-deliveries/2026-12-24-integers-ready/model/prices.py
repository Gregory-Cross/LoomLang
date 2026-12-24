"""The table of PRICES.md. usage: python3 prices.py DRAFT-MODEL.py"""
import importlib.util, sys
from ops import quote
spec = importlib.util.spec_from_file_location('draft', sys.argv[1]); D = importlib.util.module_from_spec(spec); spec.loader.exec_module(D)
sys.set_int_max_str_digits(0)
def num(n, s, k):                                                   # a number of n digits; k tells the two operands apart
    p = (1 << (n - 1)) + k; return -1 - p if s else p
OLD = {'add': 'iadd', 'minus': 'isub', 'mul': 'imul', 'divmod': 'idiv', 'compare': 'icmp', 'and': 'iand', 'or': 'ior', 'xor': 'ixor', 'shr': 'ishr', 'shl': 'ishl'}
def draft(op, x, y):
    if op == 'sub': return '–'
    v = [('I', x), ('N' if op in ('shl', 'shr') else 'I', y)]
    return D.calculate(OLD[op], v, 'B', None)[1]
print('| Operation | digits | edition 4 | 0 or more, both | left negative | right negative | both negative | the draft, both 0 or more |')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
f = lambda n: format(n, ',') if isinstance(n, int) else n
def line(name, op, ns, y=None):
    for a, b in ns:
        w = [quote(op, num(a, s, 3 if a > 2 else 0), y if y is not None else num(b, t, 1)).w for s, t in ((0, 0), (1, 0), (0, 1), (1, 1))]
        x0, y0 = num(a, 0, 3 if a > 2 else 0), y if y is not None else num(b, 0, 1)
        cells = [w[0], w[1], w[2], w[3]] if y is None else [w[0], w[1], '–', '–']
        print('| %s | %s | %s | %s | %s |' % (name, a if a == b else '%s, %s' % (f(a), f(b)), '–' if op == 'minus' else f(w[0]), ' | '.join(map(f, cells)), f(draft(op, x0, y0))))
same = [(3, 3), (100, 100), (1000, 1000)]
for op in ('add', 'sub', 'minus', 'mul', 'compare'): line('`%s`' % op, op, same)
line('`divmod`', 'divmod', same); line('`divmod`, long by half as long', 'divmod', [(6, 3), (200, 100), (1000, 500)])
line('`divmod`, short by long', 'divmod', [(1, 3), (1, 100), (1, 1000)])
for op in ('and', 'or', 'xor'): line('`%s`' % op, op, same)
line('`shl` by 5 places', 'shl', [(3, 3), (100, 3), (1000, 3)], 5); line('`shr` by 2 places', 'shr', [(3, 2), (100, 2), (1000, 2)], 2)
