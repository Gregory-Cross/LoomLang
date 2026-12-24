"""PROPOSED. Runs a whole start document (the member names of edition 4) with the operations of ops.py.
It checks no document: it is given right ones. zero='pair', 'undefined', 'lost' or 'stop' chooses x divided by 0
('lost' is undefined that no operation hands on);
kinds='one' or 'two' chooses whether an integer is a second kind of value, ('Z', number)."""
import json, sys, threading
import ops
from ops import EMPTY, NONE, Quote, h, is_num, quote, settle

UNDEF = ('C', 'undefined', 1, 0, EMPTY)

class End(Exception): pass

def numeral(form):
    if isinstance(form, int): return form
    n = int(form[2][::-1], 2)
    return n if form[0] == 'natural' else -1 - n                    # ["negative",w,s]: s are the digits of the place

def pool_values(doc):
    pool, done = doc['pool'], {}
    def get(label):
        if label not in done:
            f = pool[label]
            if isinstance(f, list) and f[0] == 'integer': done[label] = ('Z', numeral(f[1]))
            elif isinstance(f, int) or f[0] in ('natural', 'negative'): done[label] = numeral(f)
            elif f[0] == 'tuple': done[label] = ('T', tuple(get(l) for l in f[1]))
            else: done[label] = ('C', f[1], f[2], f[3], get(f[4]))
        return done[label]
    return get

def text(v):
    if is_num(v): return str(v)
    if v[0] == 'Z': return '%+d' % v[1]
    if v[0] == 'T': return '⟨' + ','.join(map(text, v[1])) + '⟩'
    return '%s.%d(%s)' % (v[1], v[3], text(v[4]))

def size(v): return h(v[1]) if not is_num(v) and v[0] == 'Z' else h(v)

class Run:
    def __init__(self, doc, zero='pair', kinds='one'):
        self.doc, self.zero, self.kinds = doc, zero, kinds
        self.W, self.C = doc['grant']['W'], doc['grant']['C']
        self.defs, self.pool = doc['program']['definitions'], pool_values(doc)
        self.visits, self.events = {}, []
        self.counts = {'option': 2, 'order': 3, 'truth': 2, 'undefined': 1}
        d = doc['declarations']
        self.counts.update(d if isinstance(d, dict) else dict(map(tuple, d)))
        s = doc['context']['schedule']
        self.stop_at = (tuple(s['selection']), s['after'], s['cause']) if isinstance(s, dict) else None

    def event(self, d, o, q):
        """Pays for one reached site or ends the run. q is a function of W, so that it is quoted after the operands."""
        v = self.visits[d, o] = self.visits.get((d, o), 0) + 1
        at = self.stop_at and self.stop_at[0] == (d, o, v) and self.stop_at[1]
        row = dict(site=d + '.' + o, visit=v, before=(self.W, self.C), q=None, paid=(0, 0), phase='HostStop')
        self.events.append(row)
        if at == 'before-quote': raise End({'stop': {'cause': self.stop_at[2]}})
        q = row['q'] = q(self.W)
        what, more = settle(q, self.W, self.C)
        if what != 'paid':
            row.update(phase=what, deficits=more)
            raise End({'stop': {'axis': 'construction' if what == 'ConstructionCheck' or (what == 'PairCheck' and more[0] == 0) else 'work'}})
        if at == 'hold': raise End({'stop': {'cause': self.stop_at[2]}})
        self.W, self.C = more
        row.update(phase='Commit', paid=(q.w, q.c))
        if at == 'commit': raise End({'stop': {'cause': self.stop_at[2]}})
        if q.result == 'division-by-zero': raise End({'stop': {'cause': 'division by zero', 'site': d + '.' + o}})
        return q.result

    def simple(self, d, o, row, w, c, result):
        return self.event(d, o, lambda W: Quote(row, 'paired' if c else 'work', w, c, result))

    def prim(self, op, x, y, W):
        wrong = lambda: Quote(op + '.wrong-kind', 'work', size(x) + size(y) + 1, 0, NONE)
        if self.zero == 'undefined' and UNDEF in (x, y):
            return Quote(op + '.undefined', 'work', size(x) + size(y) + 1, 0, UNDEF)
        zx, zy = (not is_num(v) and v[0] == 'Z' for v in (x, y))
        if zx or zy:                                                # only with two kinds
            shift = op in ('shl', 'shr')
            if not zx or zy == shift or shift and not is_num(y): return wrong()
            q = quote('minus' if op == 'sub' else op, x[1], y if shift else y[1], W)
            if is_num(q.result): q.result = ('Z', q.result)
            elif q.result and q.result[0] == 'T': q.result = ('T', tuple(('Z', z) for z in q.result[1]))
            if op == 'divmod' and y[1] == 0: return self.by_zero(q, x[1])
            return q
        q = quote(op, x, y, W)
        return self.by_zero(q, x) if op == 'divmod' and y == 0 and is_num(x) and self.kinds == 'one' else q

    def by_zero(self, q, x):
        if self.zero == 'pair': return q
        return Quote('divmod.zero', 'work', h(x) + 2, 0, UNDEF if self.zero != 'stop' else 'division-by-zero')

    def ev(self, d, o, env):
        while True:                                                 # let bodies, branches and calls of itself in last place
            node = self.defs[d]['sites'][o]
            k = node[0]
            if k == 'let':
                env = dict(env); env[d + '.' + o] = self.ev(d, node[1], env); o = node[2]
            elif k == 'case_of':
                v = self.ev(d, node[1], env)
                if is_num(v) or v[0] != 'C' or (v[1], v[2]) != (node[2], self.counts[node[2]]):
                    return UNDEF if v == UNDEF and self.zero == 'undefined' else NONE
                for i, (j, body) in enumerate(node[3]):
                    if j == v[3]:
                        env = dict(env); env['%s.%s.b%d' % (d, o, i)] = v[4]; o = body
                        break
                else: o = node[4]
            elif k == 'call':
                args = [self.ev(d, a, env) for a in node[2]]
                self.simple(d, o, 'call.ordinary', 1, 0, None)
                f = node[1]
                body = self.enter(f, args)
                if f != d: return self.ev(f, *body)
                o, env = body
            else: return self.leaf(d, o, node, env)

    def enter(self, f, args):
        D = self.defs[f]
        if D.get('root') is not None: return D['root'], {f + '.' + p: v for p, v in zip(D['parameters'], args)}
        for i, r in enumerate(D['rules']):
            env = {}
            if all(self.match(p, v, '%s.r%d.' % (f, i), env) for p, v in zip(r['patterns'], args)): return r['body'], env
        raise End({'failure': {'held': [], 'payload': {'definition': f, 'arguments': [show(a) for a in args]}}})

    def match(self, p, v, pre, env):
        if p[0] == 'var': env[pre + p[1]] = v; return True
        if is_num(v) or v[0] != 'C' or v[1:4] != (p[1], self.counts[p[1]], p[2]): return False
        return self.match(p[3][0], v[4], pre, env) if p[3] else v[4] == EMPTY

    def leaf(self, d, o, node, env):
        k, A = node[0], [self.ev(d, a, env) for a in (node[2] if node[0] == 'prim' else node[1:] if node[0] in ('get', 'length')
                         else node[1] if node[0] == 'tuple' else [node[3]] if node[0] == 'case' else [])]
        if k == 'local': return self.simple(d, o, 'local.read', 1, 0, env[node[1]])
        if k == 'literal': return self.simple(d, o, 'literal.read', 1, 0, self.pool(node[1]))
        if k == 'tuple': return self.simple(d, o, 'tuple.form', sum(map(size, A)) + len(A) + 1, len(A) + 1, ('T', tuple(A)))
        if k == 'case': return self.simple(d, o, 'case.form', size(A[0]) + 2, 2, ('C', node[1], self.counts[node[1]], node[2], A[0]))
        if k == 'prim':
            if node[1] in ('int', 'nat'): return self.event(d, o, lambda W: self.turn(node[1], A[0]))
            return self.event(d, o, lambda W: self.prim(node[1], *A, W))
        t = A[0]
        if self.zero == 'undefined' and UNDEF in A: return self.simple(d, o, k + '.undefined', sum(map(size, A)) + 1, 0, UNDEF)
        istuple = not is_num(t) and t[0] == 'T'
        if k == 'length':
            if not istuple: return self.simple(d, o, 'length.wrong-kind', size(t) + 1, 0, NONE)
            j = len(t[1]); return self.simple(d, o, 'length.tuple', 1 + size(j), size(j), j)
        i = A[1]
        if not istuple or not is_num(i): return self.simple(d, o, 'get.wrong-kind', size(t) + size(i) + 1, 0, NONE)
        if ops.FAULT == 'get-counts-from-the-end' and i < 0: i += len(t[1])
        if 0 <= i < len(t[1]): return self.simple(d, o, 'get.inside', 2 + size(i), 0, t[1][i])
        return self.simple(d, o, 'get.outside', size(t) + size(i) + 1, 0, NONE)

    def turn(self, op, v):                                          # int and nat, only with two kinds
        if op == 'int' and is_num(v) or op == 'nat' and not is_num(v) and v[0] == 'Z' and v[1] >= 0:
            a = size(v); p = ops.bits(2 * (a + 2))
            return Quote(op + '.natural', 'paired', 3 * a + 4 * p, a, ('Z', v) if op == 'int' else v[1])
        return Quote(op + '.wrong-kind', 'work', size(v) + 1, 0, NONE)

    def go(self):
        f = self.doc['program']['entry']
        try:
            self.simple(f, 'entry', 'top.entry', 1, 0, None)
            x = self.pool(self.doc['admissions'][self.doc['offered'][0]])
            v = self.ev(f, *self.enter(f, [x])); self.value = v
            self.end = {'result': show(v)}
        except End as e: self.end = e.args[0]
        return self

def show(v): return v if is_num(v) else text(v)

def deep(work):                                                     # room for deep recursion
    sys.setrecursionlimit(10 ** 6); sys.set_int_max_str_digits(0); threading.stack_size(1 << 29)
    out = []
    t = threading.Thread(target=lambda: out.append(work())); t.start(); t.join()
    return out[0]

if __name__ == '__main__':
    r = deep(lambda: Run(json.load(open(sys.argv[1]))).go())
    print(json.dumps(r.end, ensure_ascii=False), 'paid', [r.doc['grant']['W'] - r.W, r.doc['grant']['C'] - r.C])
