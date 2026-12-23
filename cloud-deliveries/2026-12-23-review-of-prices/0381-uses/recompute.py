"""The author's six programs, written again as direct Python that pays each event (prices: my loomkit). Compares W, C and events
of the arms `full` and `none` with the archive for all 2,040 inputs, then medians with TABLES.md. Usage: recompute.py panel.jsonl TABLES.md"""
import sys, json
from collections import defaultdict
from statistics import median
from loomkit import price, bits, h
class M:
    def __init__(s, full): s.W = s.C = s.E = 0; s.full = full; s.pay(1)
    def pay(s, w, c=0): s.W += w; s.C += c; s.E += 1
    def rd(s, k=1):
        for _ in range(k): s.pay(1)
    def op(s, o, x, y): w, c, v = price(o, x, y); s.pay(w, c); return v          # operands already read
    def get(s, t, i): s.rd(2); s.pay(2+bits(i)); return t[i]                      # t a local, i a literal
    def tup(s, *v): s.pay(sum(map(h, v))+len(v)+1, len(v)+1); return v
    def bit(s, k, x, y):                                                         # the helper bk, call included
        s.pay(1); s.rd(2)
        if s.full: return s.op(k, x, y)
        z = s.op('add', x, y); s.rd(); s.op('compare', z, 0)
        if z == 0: s.rd(); return 0
        s.rd(2); q = s.op('divmod', x, 2); s.rd(2); r = s.op('divmod', y, 2)
        s.rd(); u = s.bit(k, s.get(q, 0), s.get(r, 0)); u = s.op('mul', 2, u)
        ab = lambda: s.op('mul', s.get(q, 1), s.get(r, 1))
        if k == 'and': low = ab()
        else:
            t = s.op('add', s.get(q, 1), s.get(r, 1)); low = s.op('sub', t, ab() if k == 'or' else s.op('add', ab(), ab()))
        return s.op('add', u, low)
    def shift(s, k, x, y):
        while True:
            s.pay(1)
            if s.full: s.rd(2); return s.op(k, x, y)
            s.rd(2); s.op('compare', y, 0)
            if y == 0: s.rd(); return x
            s.rd(2)
            if k == 'shl': x = s.op('add', x, x)
            else: x = s.op('divmod', x, 2)[0]; s.rd(); s.pay(3)
            s.rd(2); y = s.op('sub', y, 1)
    def pop(s, x):
        s.pay(1); s.rd(2); s.op('compare', x, 0)
        if x == 0: s.rd(); return 0
        s.rd(2); q = s.op('divmod', x, 2); low = s.get(q, 1); return s.op('add', low, s.pop(s.get(q, 0)))
    def highest(s, x):
        s.pay(1); s.rd(2); s.op('compare', x, 2)
        if x < 2: s.rd(); return 0
        s.rd(); s.rd(2); q = s.op('divmod', x, 2); s.rd(); s.pay(3); return s.op('add', 1, s.highest(q[0]))
def run(t, n, v, full):
    m = M(full); at = lambda i: m.get(v, i)
    if t == 0: return m, m.tup(*[m.bit(k, at(0), at(1)) for k in ('and', 'or', 'xor')])
    if t == 1:
        p = m.pop(m.bit('and', at(0), at(1))); m.rd(); d = m.op('divmod', p, 2); m.rd(); m.pay(3); return m, d[1]
    if t == 2:
        a = at(0)
        for _ in range(n):
            m.rd(); m.pay(1); m.rd()                                             # read v, call round, read m
            for j in range(n):
                m.rd(); r = at(j+1); m.rd(); m.pay(1); m.rd(2)                    # m, row, bit; call selectrow; m, b
                z = m.bit('and', a, 1 << j); m.rd(); m.op('compare', z, 0); m.rd(); s = r if z else 0
                m.rd(2); a = m.bit('or', a, s)
        return m, a
    if t == 3:
        a = at(0)
        for j in range(2, n+1):
            m.rd(2); m.pay(1); m.rd(2); z = m.bit('and', a, 1 << j); m.rd(); m.op('compare', z, 0)
            if z: m.rd()
            else: m.rd(2); a = m.bit('or', a, sum(1 << k for k in range(j*j, n+1, j)))
        m.rd(); a = m.bit('xor', a, 2**(n+1)-1); m.rd(); return m, m.bit('and', a, 2**(n+1)-4)
    if t == 4:
        x = at(0); y = at(1); m.rd(); z = m.bit('or', x, m.shift('shl', y, n))
        m.rd(2); p = m.bit('and', z, 2**n-1); m.rd(2); return m, m.tup(p, m.shift('shr', z, n))
    x = at(0); z = m.shift('shl', x, at(1)); m.rd(); m.rd(); b = m.shift('shr', z, at(1)); return m, m.tup(z, b, m.highest(at(0)))
rows, bad, seen, first = defaultdict(list), 0, 0, None
for line in open(sys.argv[1]):
    r = json.loads(line); row = []
    for arm in ('full', 'none'):
        m, g = run(r['task'], r['n'], r['v'], arm == 'full'); a = r['arms'][arm]; seen += 1
        if (m.W, m.C, m.E, str(g)) != (a['W'], a['C'], a['E'], a['expected']): bad += 1; first = first or (r['task'], r['n'], arm, (m.W, m.C, m.E, g), a['W'], a['C'], a['E'])
        row += [(m.W, m.C)]
    rows[r['task'], r['n']].append(row)
print('arms compared with the archive', seen, 'differ', bad, first or '')
T = ['sets', 'code parity', 'reachability', 'sieve', 'pack/unpack', 'scale/highest']; ok = no = 0
for l in open(sys.argv[2]):
    f = l.strip().strip('|').split('|')
    if len(f) in (8, 9) and f[0] in T:
        rs = rows[T.index(f[0]), int(f[1])]; mine = [len(rs)]+[median(x[i][j] for x in rs) for j in (0, 1) for i in (0, 1)]+[sum(x[0][0] < x[1][0] for x in rs)]
        same = mine == [float(z) for z in f[2:8]]; ok += same; no += not same
        if not same: print('ROW DIFFERS', l.strip(), mine)
print('rows of TABLES.md equal', ok, 'differ', no); sys.exit(bool(bad or no or not ok))
