"""Second reader: answers for every start, derived from the pages alone.
Page:line citations use E3 = compiler/m2/editions/E3/EDITION.md, others are docs/spec/evaluator/*.md."""
import json, glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.set_int_max_str_digits(0)

def bits(n):                        # MUL:3, E3:19  width, zero has width 1
    return max(1, n.bit_length())

# Values: int | ('t', (fields...)) | ('c', name, number, payload)
EMPTY = ('t', ())
NONE = ('c', 'option', 0, EMPTY)    # WRONG-KIND:11
nat = lambda v: isinstance(v, int)
def h(v):                           # E3:19,24; WRONG-KIND:7; SHIFT:55; BITWISE:56
    return bits(v) if nat(v) else 1

def show(v):
    if nat(v): return str(v)
    if v[0] == 't': return '⟨' + ','.join(map(show, v[1])) + '⟩'
    return '%s.%d(%s)' % (v[1], v[2], show(v[3]))

# A row is a dict: kind 'work' (work-only check), 'pair' (both axes at quote), 'sized' (size pass).
def workrow(w, val): return dict(kind='work', w=w, c=0, val=val)
def pairrow(w, c, val): return dict(kind='pair', w=w, c=c, val=val)
def sized(w, S, f): return dict(kind='sized', w=w, S=S, f=f)   # f() -> (c, value), called only once work is funded
def pts(*xs): return [[x, x] for x in sorted(set(xs))]          # MUL:13 "Deduplicate members"

def r_add(x, y):
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2*(a+b+2))
    w = a+b+(m+1)+4*p+2*(m+1)                                   # E3:23
    S = pts(a+1) if a == b >= 2 else pts(m, m+1)                # E3:53
    return sized(w, S, lambda: (bits(x+y), x+y))
def r_sub(x, y):
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2*(a+b+2))
    w = a+b+a+4*p+2*(m+1)                                       # E3:44
    if a < b: S = pts(1)                                        # E3:53
    elif a == b: S = [[1, max(1, a-1)]]
    elif a == b+1: S = [[1, a]]
    else: S = pts(a-1, a)
    r = max(x-y, 0)
    return sized(w, S, lambda: (bits(r), r))
def r_compare(x, y):
    a, b = bits(x), bits(y); p = bits(2*(a+b+2))
    w = a+b+3+4*p+1 + (2*a if a == b else 0)                    # E3:30-31
    return pairrow(w, 2, ('c', 'order', 0 if x < y else 1 if x == y else 2, EMPTY))   # E3:49
def r_mul(x, y):
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2*(a+b+2)) # MUL:7
    R = a+b; T = 8*p
    w = a+b+R+T+2*(a*b+R)                                       # MUL:9
    S = pts(1, m) if min(a, b) == 1 else pts(a+b-1, a+b)        # MUL:13
    return sized(w, S, lambda: (bits(x*y), x*y))                # MUL:11
def r_divmod(n, d):
    a, b = bits(n), bits(d)
    if d == 0:                                                  # DIVMOD-ZERO:7 (0,n)
        return pairrow(a+b+4, 3, ('t', (0, n)))                 # DIVMOD-ZERO:15 price, :21 PairCheck
    K = max(1, a-b+1); L = min(a, b); p = bits(2*(a+b+2)); R = 3+K+L; alpha = a+b     # DIVMOD:9
    if a < b:                                                   # DIVMOD:15 short arm, both exact at PairCheck
        return pairrow(alpha+R+8*p+2*R, a+4, ('t', (0, n)))
    T = b+1+8*p; g = 8*a*(b+1)+2*R                              # DIVMOD:13 funded arm
    S = pts(a+4) if b == 1 else [[5, R]]                        # DIVMOD:27
    def f():
        q, r = divmod(n, d); return 3+bits(q)+bits(r), ('t', (q, r))    # DIVMOD:7
    return sized(alpha+R+T+g, S, f)
def LU(b): return (0, 1) if b == 1 else (1 << (b-1), (1 << b)-1)       # SHIFT:7 amount class
def r_shl(x, n, W):
    a, b = bits(x), bits(n)
    L, U = LU(b)            # integers of b digits only (b is a header width), not shifted results
    S = [[a+L, a+U]] if a >= 2 else [[1, 2]] if b == 1 else [[1, 1], [1+L, 1+U]]      # SHIFT:68-69
    if b >= bits(W)+2: w = None                                 # SHIFT:60 certificate exit
    else:
        R = a+U; T = 4*bits(2*(R+2)); w = a+b+R+T+(b+1)+R       # SHIFT:31
    # SHIFT:16-18; only called when funded, where n <= U_b < w <= W
    return sized(w, S, lambda: (1, 0) if x == 0 else (a+n, x << n))
def r_shr(x, n):
    a, b = bits(x), bits(n); T = 4*bits(2*(a+2))                # SHIFT:32
    if b > bits(a): R, sz, S = 1, 0, pts(1)                     # SHIFT:34,60,70
    else:
        L, U = LU(b); R, sz = max(1, a-L), b
        S = [[max(1, a-U), max(1, a-L)]]                        # SHIFT:70
    return sized(a+b+R+T+sz+R, S, lambda: (1, 0) if n >= a else (a-n, x >> n))   # SHIFT:19,74
def r_bit(op, x, y):
    a, b = bits(x), bits(y); m = max(a, b); p = bits(2*(a+b+2))
    R = min(a, b) if op == 'and' else m
    w = a+b+R+4*p+2*(m+1)                                       # BITWISE:35-37
    if op == 'and': S = pts(a) if a == b else [[1, min(a, b)]]  # BITWISE:21
    elif op == 'or': S = pts(m)                                 # BITWISE:22
    else: S = pts(m) if a != b else [[1, max(1, a-1)]]          # BITWISE:23
    v = x & y if op == 'and' else x | y if op == 'or' else x ^ y
    return sized(w, S, lambda: (bits(v), v))
def r_prim(op, x, y, W):
    if not (nat(x) and nat(y)):                                 # WRONG-KIND:9, WRONG-KIND-B8:7, SHIFT:55, BITWISE:56, E3:24,32,45
        return workrow(h(x)+h(y)+1, NONE)
    if op == 'shl': return r_shl(x, y, W)
    if op in ('and', 'or', 'xor'): return r_bit(op, x, y)
    return dict(add=r_add, sub=r_sub, compare=r_compare, mul=r_mul, divmod=r_divmod, shr=r_shr)[op](x, y)

def image(S, C):                    # SHIFT:105, BITWISE:96 "Basis per field": coalesce overlaps, preserve gaps
    out = []
    for lo, hi in ([max(0, l-C), max(0, u-C)] for l, u in S):
        if out and lo <= out[-1][1]: out[-1][1] = max(out[-1][1], hi)
        else: out.append([lo, hi])
    return out

class Stop(Exception): pass

class Run:
    def __init__(s, d):
        s.d = d; s.W, s.C = d['grant']['W'], d['grant']['C']; s.paid = [0, 0]; s.visits = {}; s.sample = None
        s.req = s.dfc = s.S = s.D = s.phase = None; s.kinds = []
        sch = d['context']['schedule']; s.sch = None if isinstance(sch, str) else sch
        s.defs = d['program']['definitions']; s.memo = {}
    def pool(s, k):
        if k not in s.memo:
            v = s.d['pool'][k]
            if isinstance(v, int): r = v
            elif v[0] == 'natural':                             # E3:13 low bit first
                r = sum(1 << i for i, ch in enumerate(v[2]) if ch == '1')
                assert len(v[2]) == v[1] == bits(r)
            elif v[0] == 'tuple': r = ('t', tuple(s.pool(x) for x in v[1]))
            else: assert v[0] == 'case'; r = ('c', v[1], v[3], s.pool(v[4]))
            s.memo[k] = r
        return s.memo[k]
    def event(s, dn, occ, row):     # row: thunk of the effective balances, read at Quote
        key = (dn, occ); s.visits[key] = s.visits.get(key, 0)+1
        me = [dn, occ, s.visits[key]]
        at = s.sch['after'] if s.sch and s.sch['selection'] == me else None
        if at == 'before-quote': s.halt('interrupted', 'HostStop')      # E3:122
        r = row(); w = r['w']; s.S = s.D = None
        k = r['kind']; s.kinds.append(k)
        if w is None or w > s.W:                                # work first: E3:51, B8-RECORDS:25,27
            wd = None if w is None else w-s.W
            if k == 'sized':                                    # MUL:13, E3:53
                s.S = r['S']; s.D = image(s.S, s.C)
                one = lambda Z: Z[0][0] if len(Z) == 1 and Z[0][0] == Z[0][1] else None
                s.req, s.dfc = [w, one(s.S)], [wd, one(s.D)]
            else: s.req, s.dfc = [w, r['c']], [wd, max(0, r['c']-s.C)]
            s.halt('work', 'PairCheck' if k == 'pair' else 'WorkCheck')
        c, val = r['f']() if k == 'sized' else (r['c'], r['val'])
        s.req, s.dfc = [w, c], [0, max(0, c-s.C)]
        if c > s.C: s.halt('construction', 'ConstructionCheck' if k == 'sized' else 'PairCheck')
        if at == 'hold': s.halt('interrupted', 'HostStop')      # E3:122, released: zero debit
        s.W -= w; s.C -= c; s.paid[0] += w; s.paid[1] += c; s.phase = 'Commit'
        if s.d['selection'] == me: s.sample = [[w, c], [s.W, s.C]]      # LINKED-EXACT:5
        if at == 'commit': s.halt('interrupted', 'HostStop')
        return val
    def halt(s, o, ph): s.phase = ph; raise Stop(o)
    def ev(s, dn, occ, env):
        n = s.defs[dn]['sites'][occ]; t = n[0]; go = lambda c, e=env: s.ev(dn, c, e)
        E = lambda f: s.event(dn, occ, f)
        if t == 'local': return E(lambda: workrow(1, env[n[1]]))        # E3:40
        if t == 'literal': return E(lambda: workrow(1, s.pool(n[1])))   # E3:39
        if t == 'let': return go(n[2], {**env, dn+'.'+occ: go(n[1])})   # E3:38, binder d.l E3:15
        if t == 'call':                                         # E3:26
            args = [go(c) for c in n[2]]; E(lambda: workrow(1, None)); D = s.defs[n[1]]
            return s.ev(n[1], D['root'], {n[1]+'.'+q: v for q, v in zip(D['parameters'], args)})
        if t == 'tuple':                                        # E3:47
            fs = [go(c) for c in n[1]]
            return E(lambda: pairrow(sum(map(h, fs))+len(fs)+1, len(fs)+1, ('t', tuple(fs))))
        if t == 'case':                                         # E3:27
            v = go(n[3]); return E(lambda: pairrow(h(v)+2, 2, ('c', n[1], n[2], v)))
        if t == 'length':                                       # E3:36-37
            v = go(n[1])
            return E(lambda: pairrow(1+bits(len(v[1])), bits(len(v[1])), len(v[1])) if not nat(v) and v[0] == 't'
                     else workrow(h(v)+1, NONE))
        if t == 'get':                                          # E3:33-35
            v, i = go(n[1]), go(n[2])
            return E(lambda: workrow(2+bits(i), v[1][i]) if not nat(v) and v[0] == 't' and nat(i) and i < len(v[1])
                     else workrow(h(v)+h(i)+1, NONE))
        if t == 'prim':
            x, y = go(n[2][0]), go(n[2][1])                     # E3:25, B8-RECORDS:11
            return E(lambda: r_prim(n[1], x, y, s.W))
        raise ValueError(t)                                     # case_of/rules: absent from these starts
    def go(s):
        d = s.d; P = d['program']; dn = P['entry']; D = s.defs[dn]; val = None
        try:
            inp = s.pool(d['admissions'][d['offered'][0]])
            s.event(dn, 'entry', lambda: workrow(1, None))      # E3:46
            val = s.ev(dn, D['root'], {dn+'.'+D['parameters'][0]: inp}); out = 'return'
        except Stop as e: out = e.args[0]
        return dict(outcome=out, paid=s.paid,
                    linked=s.sample or [[0, 0], [s.W, s.C]],    # LINKED-EXACT:6
                    result=None if val is None else val if nat(val) else show(val),
                    request=s.req, deficits=s.dfc, S=s.S, D=s.D, phase=s.phase)

if __name__ == '__main__':
    ans = {}
    for f in sorted(glob.glob(HERE+'/../starts/*/*.json')):
        d = json.load(open(f)); assert d['start'] not in ans and d['context']['descriptors']['profile'] == 'a4-pair'
        ans[d['start']] = Run(d).go()
    json.dump(ans, open(HERE+'/answers.json', 'w'), ensure_ascii=False, indent=1, sort_keys=True)
