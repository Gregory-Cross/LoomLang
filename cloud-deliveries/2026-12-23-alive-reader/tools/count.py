"""Second counting, written from PAGE.md, the sheet of edition 3 and table E4-b. It interprets a start document and keeps a list of
places for each open call. At every check it adds up what the places reach. Its author had read the
patches under review by then, but not the delivery's own second evaluator, one.py."""
import sys, threading
from collections import Counter
sys.setrecursionlimit(1000000); threading.stack_size(512 << 20)
bits = lambda n: max(1, n.bit_length())

class V:
    __slots__ = ('kind', 'body', 'cost')           # kind n/t/c, body: int, list, or (choice, count, j, V); cost 0: not formed
    def __init__(s, kind, body, cost=0): s.kind, s.body, s.cost = kind, body, cost
    def parts(s): return s.body if s.kind == 't' else [s.body[3]] if s.kind == 'c' else []
class End(Exception): pass
UNIT = V('t', []); NONE = V('c', ('option', 2, 0, UNIT))
CHOICES = {'option': 2, 'order': 3, 'truth': 2}
head = lambda v: bits(v.body) if v.kind == 'n' else 1

def price(op, x, y):
    "work and construction of an operation on two numbers, and the result as (value, [costs])"
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
    if op == 'add': r = x + y; return a + b + 3 * (m + 1) + 4 * p, r
    if op == 'sub': r = max(0, x - y); return 2 * a + b + 2 * (m + 1) + 4 * p, r
    if op == 'mul': return a + b + (a + b) + 8 * p + 2 * (a * b + a + b), x * y
    if op == 'shl':
        R = a + 2 ** b - 1; return a + b + R + 4 * bits(2 * (R + 2)) + b + 1 + R, (lambda: x << y)
    if op == 'shr':
        near = b <= bits(a); R = max(1, a - (2 ** (b - 1) if b > 1 else 0)) if near else 1
        return a + b + R + 4 * bits(2 * (a + 2)) + (b + R if near else 1), x >> y
    R = min(a, b) if op == 'and' else m
    return a + b + R + 4 * p + R + 1, {'and': x & y, 'or': x | y, 'xor': x ^ y}[op]
def division(x, y):
    a, b = bits(x), bits(y); p = bits(2 * (a + b + 2))
    if y == 0: return a + b + 3 + 1
    R = a + 4
    if a < b: return a + b + R + 8 * p + 2 * R
    B, K = b + 1, a - b + 1; return a + b + R + b + 1 + 8 * p + 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3

class Run:
    def __init__(s, doc, fault=None, last=False):
        s.doc, s.fault, s.last = doc, fault, last; s.choices = {**CHOICES, **dict(doc['declarations'])}; s.names = []; s.memo = {}; s.depth = 0; s.peak_at = None; g = doc['grant']; s.W, s.C, s.L = g['W'], g['C'], g.get('L'); s.w = s.c = 0
        s.defs = doc['program']['definitions']; s.pool = {}; s.calls = []; s.checks = []; s.largest = 0; s.visits = Counter(); s.events = 0; s.kinds = Counter()
        sch = doc['context']['schedule']; s.stop = sch if isinstance(sch, dict) else None; s.floating = []
    def lit(s, k):
        if k not in s.pool:
            e = s.doc['pool'][k]
            s.pool[k] = V('n', e) if isinstance(e, int) else V('t', [s.lit(j) for j in e[1]]) if e[0] == 'tuple' else V('c', (e[1], e[2], e[3], s.lit(e[4])))
        return s.pool[k]
    def values(s):
        seen, todo, n = set(), [v for c in s.calls for v in c if v is not None] + s.floating, 0
        while todo:
            v = todo.pop()
            if id(v) in seen: continue
            seen.add(id(v)); n += v.cost; todo += v.parts()
        return n
    def pay(s, d, site, kind, w, c=0, cells=0):
        "one event: every check in its order. cells: what an entry or call asks for"
        s.visits[d, site] += 1; at = s.stop and s.stop['selection'] == [d, site, s.visits[d, site]] and s.stop['after']
        s.kinds[kind] += 1
        if at == 'before-quote': raise End('planned')
        if w > s.W - s.w: raise End('work')
        if callable(c): c = c()
        if c > s.C - s.c: raise End('construction')
        g = c + cells
        if g and s.L is not None:
            v = s.values(); k = sum(1 + sum(v is not None for v in p) for p in s.calls[:-1]) + (1 if s.calls else 0); ok = v + k + g <= s.L
            s.checks.append([d + '.' + site, v, k, g, ok])
            if not ok: raise End('live')
            if v + k + g > s.largest: s.largest = v + k + g; s.peak_at = (v + c, k + cells)
        if at == 'hold': raise End('planned')
        s.w += w; s.c += c; s.events += 1
        s.after = at == 'commit'
        if s.after: raise End('planned')
    def go(s):
        s.result = s.args = None
        try:
            s.pay(s.doc['program']['entry'], 'entry', 'entry', 1, 0, 1)
            s.result = s.body(s.doc['program']['entry'], [s.lit(s.doc['admissions']['input'])]); s.end = 'result'
        except End as e: s.end = e.args[0]
        return s
    def body(s, d, args):
        z = s.defs[d]; s.calls.append(None); s.names.append({}); s.depth = max(s.depth, len(s.calls))
        while True:
            places = list(args); s.calls[-1] = places
            env = {d + '.' + p: v for p, v in zip(z['parameters'], args)}; s.names[-1] = {n: i for i, n in enumerate(env)}
            if 'root' in z: root = z['root']
            else:
                for r, rule in enumerate(z['rules']):
                    got = []
                    def fits(p, v):
                        if p[0] == 'var': got.append((p[1], v)); return True
                        if v.kind != 'c' or v.body[0] != p[1] or v.body[2] != p[2]: return False
                        q = v.body[3]; return fits(p[3][0], q) if p[3] else q.kind == 't' and not q.body
                    if all(fits(p, v) for p, v in zip(rule['patterns'], args)): break
                else: s.args = args; s.kinds['no rule'] += 1; raise End('failure')
                env = {'%s.r%d.%s' % (d, r, n): v for n, v in got}; s.names[-1] = {n: len(places) + i for i, n in enumerate(env)}; places += [v for _, v in got]; root = rule['body']
                if s.last in (True, 'rules'): places[:len(args)] = [None] * len(args)
            s.prune(s.reads(d, root)); out = s.ev(d, root, env, True, frozenset())
            if isinstance(out, V): s.calls.pop(); s.names.pop(); return out
            s.kinds['jump'] += 1; args = out[1]
    # A-g, Q2: a name ends as soon as no read of it can follow. reads: the names that a site and what lies below it read
    def kids(s, n):
        return [n[1], n[2]] if n[0] in ('let', 'get') else [n[1]] + [b for _, b in n[3]] + ([n[4]] if n[4] else []) if n[0] == 'case_of' else n[1] if n[0] == 'tuple' else [n[3]] if n[0] == 'case' else [n[1]] if n[0] == 'length' else n[2] if n[0] in ('call', 'prim') else []
    def reads(s, d, site):
        if (d, site) not in s.memo:
            n = s.defs[d]['sites'][site]; s.memo[d, site] = frozenset([n[1]]) if n[0] == 'local' else frozenset().union(*[s.reads(d, x) for x in s.kids(n)])
        return s.memo[d, site]
    def prune(s, needed, tail=False):
        "last: True is Q2's last read. 'tail': only a call in last place lets go of all names. 'rules': only unreadable parameters end"
        if s.last is True or tail:
            for n in [n for n in s.names[-1] if n not in needed]: s.calls[-1][s.names[-1].pop(n)] = None
    def name(s, n): s.names[-1][n] = len(s.calls[-1]) - 1
    def ev(s, d, site, env, last=False, after=frozenset()):
        n = s.defs[d]['sites'][site]; k = n[0]; places = s.calls[-1]; base = len(places); rest = list(s.kids(n)) if s.last else []
        def child(x):
            if s.last: rest.pop(0)
            v = s.ev(d, x, env, False, after.union(*[s.reads(d, y) for y in rest]) if s.last else after); places.append(v); return v
        def formed(v):
            del places[base:]
            for m in [m for m, i in s.names[-1].items() if i >= base]: del s.names[-1][m]
            return v
        if k == 'local': s.pay(d, site, k, 1); s.prune(after); return env[n[1]]
        if k == 'literal': s.pay(d, site, k, 1); return s.lit(n[1])
        if k == 'let':
            v = child(n[1]); s.name(d + '.' + site); s.prune(after | s.reads(d, n[2])); out = s.ev(d, n[2], {**env, d + '.' + site: v}, last, after); return out if isinstance(out, tuple) else formed(out)
        if k == 'case_of':
            v = s.ev(d, n[1], env, False, after.union(*[s.reads(d, y) for y in rest[1:]]) if s.last else after)
            if v.kind != 'c' or v.body[0] != n[2]: s.kinds['none of an analysis'] += 1; s.prune(after); return NONE
            for i, (j, b) in enumerate(n[3]):
                if j == v.body[2]:
                    p = v.body[3]; v = None; places.append(p); s.name('%s.%s.b%d' % (d, site, i)); s.prune(after | s.reads(d, b)); out = s.ev(d, b, {**env, '%s.%s.b%d' % (d, site, i): p}, last, after); return out if isinstance(out, tuple) else formed(out)
            v = None; s.prune(after | s.reads(d, n[4])); return s.ev(d, n[4], env, last, after)
        if k == 'tuple':
            f = [child(x) for x in n[1]]; s.pay(d, site, k, sum(map(head, f)) + len(f) + 1, len(f) + 1); return formed(V('t', f, len(f) + 1))
        if k == 'case':
            v = child(n[3]); s.pay(d, site, k, head(v) + 2, 2); return formed(V('c', (n[1], s.choices[n[1]], n[2], v), 2))
        if k == 'length':
            v = child(n[1])
            if v.kind != 't': s.pay(d, site, 'wrong length', head(v) + 1); return formed(NONE)
            j = len(v.body); s.pay(d, site, k, 1 + bits(j), bits(j)); return formed(V('n', j, bits(j)))
        if k == 'get':
            t = child(n[1]); i = child(n[2]); inside = t.kind == 't' and i.kind == 'n' and i.body < len(t.body)
            s.pay(d, site, k if inside else 'wrong get', 2 + bits(i.body) if inside else head(t) + head(i) + 1); return formed(t.body[i.body] if inside else NONE)
        if k == 'call':
            args = [child(x) for x in n[2]]; jump = last and n[1] == d
            if s.last == 'tail' and last and not jump: s.prune((), True)
            s.pay(d, site, 'jump call' if jump else k, 1, 0, 0 if jump else 1 + sum(v is not None for v in places[:base]))
            if s.fault == 'args' and not jump: return s.body(n[1], args)
            del places[base:]
            return ('jump', args) if jump else s.body(n[1], args)
        op = n[1]; x = child(n[2][0]); y = child(n[2][1])
        if n[2][0] == n[2][1]: s.kinds['one site twice'] += 1
        if x.kind != 'n' or y.kind != 'n': s.pay(d, site, 'wrong ' + op, head(x) + head(y) + 1); return formed(NONE)
        x, y = x.body, y.body
        if op == 'compare':
            a, b = bits(x), bits(y); s.pay(d, site, op, a + b + 4 + 4 * bits(2 * (a + b + 2)) + (2 * a if a == b else 0), 2)
            return formed(V('c', ('order', 3, (x > y) - (x < y) + 1, UNIT), 2))
        if op == 'divmod':
            w = division(x, y)
            if y == 0: s.pay(d, site, 'divmod by 0', w, 3); return formed(V('t', [V('n', 0), places[base]], 3))
            q, r = divmod(x, y); s.pay(d, site, op + (' short' if bits(x) < bits(y) else ' funded'), w, 3 + bits(q) + bits(r))
            return formed(V('t', [V('n', q, bits(q)), V('n', r, bits(r))], 3))
        w, r = price(op, x, y); value = []
        def c(): value.append(r() if callable(r) else r); return bits(value[0])
        s.pay(d, site, op, w, c); return formed(V('n', value[0], bits(value[0])))

def blocks(roots):
    "A-e.5: each content once, in the order in which a walk from left to right finishes them"
    out, index, done = [], {}, {}
    def visit(v):
        if id(v) in done: return done[id(v)]
        p = [visit(x) for x in v.parts()]
        b = ['natural', v.body] if v.kind == 'n' else ['tuple', p] if v.kind == 't' else ['case', v.body[0], v.body[1], v.body[2], p[0]]
        k = repr(b)
        if k not in index: index[k] = len(out); out.append(b)
        done[id(v)] = index[k]; return index[k]
    r = [visit(v) for v in roots]; return out, r
def show(v):
    return str(v.body) if v.kind == 'n' else '⟨' + ','.join(map(show, v.body)) + '⟩' if v.kind == 't' else '%s.%d(%s)' % (v.body[0], v.body[2], show(v.body[3]))

def count(doc, fault=None, last=False):
    box = []
    def f(): box.append(Run(doc, fault, last).go())
    t = threading.Thread(target=f); t.start(); t.join(); return box[0]
