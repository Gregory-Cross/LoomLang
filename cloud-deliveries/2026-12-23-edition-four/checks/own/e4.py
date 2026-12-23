"""Evaluator of a4-pair, written from the page of edition 4 and E3's page alone.
usage: e4.py OBSERVER < document ; lines on stdout, exit 0 or 2. Python 3.11+"""
import sys, json, threading
sys.setrecursionlimit(1000000)
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
class Bad(Exception): pass            # document error
class Stop(Exception):
    def __init__(s, stop, pub): s.stop = stop; s.pub = pub
class Fail(Exception):
    def __init__(s, d, args): s.d = d; s.args_ = args
def bits(n): return max(1, n.bit_length())
def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=False, separators=(',', ':'))
def srt(o):
    if isinstance(o, dict): return {k: srt(o[k]) for k in sorted(o, key=lambda k: k.encode())}
    return [srt(x) for x in o] if isinstance(o, (list, tuple)) else o
def need(c, m='form'):
    if not c: raise Bad(m)
BUILTIN = {'option': 2, 'order': 3, 'truth': 2}
OPS = {'add', 'sub', 'compare', 'mul', 'divmod', 'shl', 'shr', 'and', 'or', 'xor'}
SEVEN = OPS - {'add', 'sub', 'compare'}

class V:                                # a value with its one name
    __slots__ = ('k', 'n', 'f', 'tag', 'name')
    def __init__(s, k, name, n=0, f=(), tag=None): s.k = k; s.name = name; s.n = n; s.f = f; s.tag = tag
def h(v): return bits(v.n) if v.k == 'natural' else 1
def header(v):
    if v.k == 'natural': return {'kind': 'natural'}
    if v.k == 'tuple': return {'kind': 'tuple', 'arity': len(v.f)}
    return {'kind': 'case', 'choice': v.tag[0], 'count': v.tag[1], 'alternative': v.tag[2]}
def text(v):
    if v.k == 'natural': return str(v.n)
    if v.k == 'tuple': return '⟨' + ','.join(map(text, v.f)) + '⟩'
    return f'{v.tag[0]}.{v.tag[2]}({text(v.f[0])})'
class Ret:                              # value, its payment, its origin if it is a bare none
    __slots__ = ('v', 'paid', 'origin')
    def __init__(s, v, paid, origin=None): s.v = v; s.paid = paid; s.origin = origin

# ---------- reader ----------
def parse(raw):
    need(len(raw) <= 8000000, 'size'); need(b'\\' not in raw, 'backslash')
    try: t = raw.decode('utf-8')
    except UnicodeDecodeError: raise Bad('utf-8')
    def pairs(p):
        d = dict(p); need(len(d) == len(p), 'member twice'); return d
    def num(s): need(s[0] != '-', 'sign'); return int(s)
    def no(s): raise Bad('number')
    try: doc = json.loads(t, object_pairs_hook=pairs, parse_int=num, parse_float=no, parse_constant=no)
    except (ValueError, RecursionError) as e: raise Bad(str(e))
    def walk(o, dep):
        need(not isinstance(o, bool), 'truth')
        if isinstance(o, (dict, list)):
            need(dep < 64, 'depth')
            for x in (o.values() if isinstance(o, dict) else o): walk(x, dep + 1)
    walk(doc, 0); need(isinstance(doc, dict)); return doc
def isn(x): return isinstance(x, int) and not isinstance(x, bool)
def iss(x): return isinstance(x, str)
def exact(o, *ks): need(isinstance(o, dict) and set(o) == set(ks), 'members')
def children(s):
    k = s[0]
    if k in ('local', 'literal'): return []
    if k == 'let': return [s[1], s[2]]
    if k in ('call', 'prim'): return s[2]
    if k == 'tuple': return s[1]
    if k == 'case': return [s[3]]
    if k == 'case_of': return [s[1]] + [b[1] for b in s[3]] + ([s[4]] if s[4] is not None else [])
    if k == 'length': return [s[1]]
    if k == 'get': return [s[1], s[2]]
def check_doc(D):
    exact(D, 'batch', 'start', 'context', 'pool', 'admissions', 'offered', 'builtin_pool', 'grant', 'declarations', 'program', 'selection')
    need(iss(D['batch']) and iss(D['start'])); c = D['context']
    exact(c, 'admission', 'admission_map', 'build', 'descriptors', 'export', 'program', 'schedule', 'scope')
    exact(c['descriptors'], 'canonical', 'hash', 'profile'); need(c['descriptors'] == {'canonical': 'K0', 'hash': 'H0', 'profile': 'a4-pair'}, 'descriptors')
    need(c['export'] == 'b' and c['scope'] == 'serial-root' and all(iss(c[k]) for k in ('admission', 'admission_map', 'build', 'program')))
    g = D['grant']; need(isinstance(g, dict) and set(g) <= {'W', 'C'} and all(map(isn, g.values())))
    P = D['pool']; need(isinstance(P, dict)); norm = {}
    for l, v in P.items():
        if isn(v): continue
        need(isinstance(v, list) and v and iss(v[0]))
        if v[0] == 'natural':
            need(len(v) == 3 and isn(v[1]) and iss(v[2]) and v[1] == len(v[2]) >= 1 and set(v[2]) <= {'0', '1'} and (v[2][-1] == '1' or v[2] == '0'))
        elif v[0] == 'tuple': need(len(v) == 2 and isinstance(v[1], list) and all(iss(x) and x in P for x in v[1]))
        elif v[0] == 'case': need(len(v) == 5 and iss(v[1]) and isn(v[2]) and isn(v[3]) and iss(v[4]) and v[4] in P)
        else: raise Bad('pool')
    ids, state = {}, {}
    def ident(l):                       # hash-consing: equal contents, equal identity
        if state.get(l) == 1: raise Bad('cycle')
        if l in norm: return norm[l]
        state[l] = 1; v = P[l]
        key = ('n', v) if isn(v) else ('n', int(v[2][::-1], 2)) if v[0] == 'natural' else ('t',) + tuple(ident(x) for x in v[1]) if v[0] == 'tuple' else ('c', v[1], v[2], v[3], ident(v[4]))
        state[l] = 2; norm[l] = ids.setdefault(key, len(ids)); return norm[l]
    for l in P: ident(l)
    need(len(ids) == len(P), 'equal contents')
    a = D['admissions']; need(isinstance(a, dict) and all(iss(x) and x in P for x in a.values()))
    need(isinstance(D['offered'], list) and len(D['offered']) == 1 and iss(D['offered'][0]))
    need(isinstance(D['builtin_pool'], list) and all(iss(x) and x in P for x in D['builtin_pool']))
    dec = D['declarations']
    if isinstance(dec, dict): dec = [[k, n] for k, n in dec.items()]
    need(isinstance(dec, list) and all(isinstance(x, list) and len(x) == 2 and iss(x[0]) and isn(x[1]) for x in dec))
    need(not any(ch in x[0] for x in dec for ch in '.(),⟨⟩'), 'marks')
    s = D['selection']; need(isinstance(s, list) and len(s) == 3 and iss(s[0]) and iss(s[1]) and isn(s[2]))
    pr = D['program']; exact(pr, 'entry', 'definitions'); F = pr['definitions']; need(isinstance(F, dict) and iss(pr['entry']) and pr['entry'] in F)
    nm = lambda x: iss(x) and x != '' and '.' not in x
    for d, f in F.items():
        need(nm(d)); need(isinstance(f, dict)); ruled = 'rules' in f
        exact(f, 'parameters', 'sites', 'rules' if ruled else 'root'); ps = f['parameters']; S = f['sites']
        need(isinstance(ps, list) and all(nm(p) and p != 'entry' for p in ps) and len(set(ps)) == len(ps))
        need(isinstance(S, dict) and all(nm(k) and k != 'entry' for k in S) and not set(ps) & set(S))
        for k, s in S.items():
            need(isinstance(s, list) and s and iss(s[0])); t = s[0]; oc = lambda x: iss(x) and x in S
            if t == 'local': need(len(s) == 2 and iss(s[1]))
            elif t == 'literal': need(len(s) == 2 and iss(s[1]) and s[1] in P)
            elif t == 'let': need(len(s) == 3 and oc(s[1]) and oc(s[2]))
            elif t == 'call': need(len(s) == 3 and iss(s[1]) and s[1] in F and isinstance(s[2], list) and all(map(oc, s[2])) and s[2] and len(s[2]) == len(F[s[1]]['parameters']))
            elif t == 'tuple': need(len(s) == 2 and isinstance(s[1], list) and all(map(oc, s[1])))
            elif t == 'case': need(len(s) == 4 and iss(s[1]) and isn(s[2]) and oc(s[3]))
            elif t == 'case_of':
                need(len(s) == 5 and oc(s[1]) and iss(s[2]) and isinstance(s[3], list) and (s[4] is None or oc(s[4])))
                need(all(isinstance(b, list) and len(b) == 2 and isn(b[0]) and oc(b[1]) for b in s[3]))
            elif t == 'prim': need(len(s) == 3 and iss(s[1]) and s[1] in OPS and isinstance(s[2], list) and len(s[2]) == 2 and all(map(oc, s[2])))
            elif t == 'length': need(len(s) == 2 and oc(s[1]))
            elif t == 'get': need(len(s) == 3 and oc(s[1]) and oc(s[2]))
            else: raise Bad('node')
        seen = set()
        def tree(k, scope):
            need(k not in seen, 'two parents'); seen.add(k); s = S[k]
            if s[0] == 'local': need(scope.count(s[1]) == 1, 'scope')
            elif s[0] == 'let': tree(s[1], scope); tree(s[2], scope + [f'{d}.{k}'])
            elif s[0] == 'case_of':
                tree(s[1], scope)
                for i, b in enumerate(s[3]): tree(b[1], scope + [f'{d}.{k}.b{i}'])
                if s[4] is not None: tree(s[4], scope)
            elif s[0] == 'prim' and s[2][0] == s[2][1]: tree(s[2][0], scope)
            else:
                for x in children(s): tree(x, scope)
        if ruled:
            need(isinstance(f['rules'], list))
            for i, r in enumerate(f['rules']):
                exact(r, 'patterns', 'body'); need(isinstance(r['patterns'], list) and iss(r['body']) and r['body'] in S); vs = []
                def pat(p):
                    need(isinstance(p, list) and p and iss(p[0]))
                    if p[0] == 'var': need(len(p) == 2 and nm(p[1])); vs.append(f'{d}.r{i}.{p[1]}')
                    else:
                        need(p[0] == 'con' and len(p) == 4 and iss(p[1]) and isn(p[2]) and isinstance(p[3], list) and len(p[3]) <= 1)
                        for q in p[3]: pat(q)
                for p in r['patterns']: pat(p)
                tree(r['body'], list(dict.fromkeys(vs)))
        else: need(iss(f['root']) and f['root'] in S); tree(f['root'], [f'{d}.{p}' for p in ps])
        need(seen == set(S), 'site on no path')
    e = F[pr['entry']]; need(len(e['parameters']) == 1 and 'root' in e, 'entry')
    sc = c['schedule']
    if sc != 'no-external-interruption':
        exact(sc, 'selection', 'after', 'cause'); q = sc['selection']
        need(isinstance(q, list) and len(q) == 3 and iss(q[0]) and iss(q[1]) and isn(q[2]) and q[2] > 0 and sc['after'] in ('before-quote', 'hold', 'commit') and iss(sc['cause']))
        need(q[0] in F and (q[1] == 'entry' and q[0] == pr['entry'] or q[1] in F[q[0]]['sites'] and F[q[0]]['sites'][q[1]][0] not in ('let', 'case_of')))
    return dec
# ---------- grounds (E3-d) ----------
def grounds(D, dec, obs):
    G = []; F = D['program']['definitions']; P = D['pool']; c = D['context']; en = D['program']['entry']
    def g(cat, cause, kind, loc, **ex): G.append({'category': cat, 'cause': cause, 'detail': cause, 'phase': 'pre-entry', 'subject': {'kind': 'program', 'program': c['program']}, 'locus': {'kind': kind, **loc}, **ex})
    if set(D['grant']) != {'W', 'C'}: g('configuration', 'missing-required-grant', 'export', {'export': c['export']})
    if obs == 'linked-exact':
        d, o, v = D['selection']; L = {'selection': D['selection']}
        if v == 0: g('configuration', 'visit-zero', 'selection', L)
        if d not in F or (o != 'entry' and o not in F[d]['sites']): g('configuration', 'unknown-occurrence', 'selection', L)
        elif (d != en if o == 'entry' else F[d]['sites'][o][0] in ('let', 'case_of')): g('admission', 'structural-selection', 'selection', L)
    of = D['offered'][0]
    if of not in D['admissions']: g('admission', 'unadmitted-handle', 'handle', {'admission_map': c['admission_map'], 'offered': D['offered']})
    seen = set(); cnt = {}
    for i, (n, k) in enumerate(dec):
        if n in BUILTIN: g('admission', 'built-in-choice-redeclared', 'declaration', {'declaration_position': i}, choice=n)
        if n in seen: g('admission', 'duplicate-choice-declaration', 'declaration', {'declaration_position': i}, choice=n)
        seen.add(n); cnt.setdefault(n, []).append(k)
    for n, k in BUILTIN.items(): cnt.setdefault(n, []).insert(0, k)
    res = lambda n: cnt[n][0] if n in cnt and len(cnt[n]) == 1 else None
    def root(l, kind, loc):
        def go(x, path):
            v = P[x]; path = path + [x]
            if isn(v) or v[0] == 'natural': return
            if v[0] == 'tuple':
                for y in v[1]: go(y, path)
                return
            _, n, k, j, y = v; ex = dict(alternative=j, catalogue_reference=x, choice=n, count=k, path=path)
            if n not in cnt or (len(cnt[n]) == 1 and cnt[n][0] != k): g('admission', 'choice-descriptor-outside-program', kind, loc, **ex)
            if j >= k: g('admission', 'root-case-number-out-of-range', kind, loc, **ex)
            go(y, path)
        go(l, [])
    if of in D['admissions']: root(D['admissions'][of], 'input', {'handle': of, 'reference': D['admissions'][of]})
    for d, f in F.items():
        for o, s in f['sites'].items():
            if s[0] == 'literal': root(s[1], 'literal', {'definition': d, 'occurrence': o, 'reference': s[1], 'site': f'{d}.{o}'})
    for l in D['builtin_pool']: root(l, 'builtin', {'reference': l})
    for d, f in F.items():
        for o, s in f['sites'].items():
            L = {'definition': d, 'occurrence': o}
            if s[0] == 'case':
                if s[1] not in cnt: g('admission', 'undeclared-choice', 'constructor', L, choice=s[1], alternative=s[2])
                elif res(s[1]) is not None and s[2] >= res(s[1]): g('admission', 'case-number-out-of-range', 'constructor', L, choice=s[1], alternative=s[2], count=res(s[1]))
            if s[0] == 'case_of':
                n = s[2]; k = res(n); had = set()
                if n not in cnt: g('admission', 'undeclared-analysis-choice', 'occurrence', L, choice=n)
                for i, (j, _) in enumerate(s[3]):
                    ex = dict(choice=n, position=i, alternative=j); ex.update({'count': k} if k is not None else {})
                    if j in had: g('admission', 'duplicate-branch-number', 'occurrence', L, **ex)
                    if k is not None and j >= k: g('admission', 'branch-number-out-of-range', 'occurrence', L, **ex)
                    had.add(j)
                if k is not None and s[4] is None and len({j for j in had if j < k}) < k: g('admission', 'incomplete-case-coverage', 'occurrence', L)
        if 'rules' in f:
            if not f['rules']: g('admission', 'empty-rule-definition', 'definition', {'definition': d})
            for i, r in enumerate(f['rules']):
                if len(r['patterns']) != len(f['parameters']): g('admission', 'rule-head-arity', 'rule-head', {'definition': d, 'rule': i}, expected=len(f['parameters']), observed=len(r['patterns']))
                vs = set()
                for pp, p in enumerate(r['patterns'], 1):
                    dep = 0
                    while p is not None:
                        L = {'definition': d, 'rule': i, 'parameter_position': pp, 'payload_depth': dep}
                        if p[0] == 'var':
                            if p[1] in vs: g('admission', 'duplicate-pattern-variable', 'rule-head', L, variable=p[1])
                            vs.add(p[1]); p = None
                        else:
                            if p[1] not in cnt: g('admission', 'undeclared-pattern-choice', 'rule-head', L, choice=p[1])
                            elif res(p[1]) is not None and p[2] >= res(p[1]): g('admission', 'pattern-alternative-out-of-range', 'rule-head', L, choice=p[1], alternative=p[2], count=res(p[1]))
                            p = p[3][0] if p[3] else None; dep += 1
    return G
def allvar(r): return all(p[0] == 'var' for p in r['patterns'])
def screen(D):
    F = D['program']['definitions']; seen = {D['program']['entry']}; todo = list(seen)
    while todo:
        f = F[todo.pop()]; S = f['sites']; st = []
        if 'root' in f: st = [f['root']]
        else:
            for r in f['rules']:
                st.append(r['body'])
                if allvar(r): break
        while st:
            s = S[st.pop()]; st += children(s)
            if s[0] == 'call' and s[1] not in seen: seen.add(s[1]); todo.append(s[1])
            if s[0] in ('prim', 'length', 'get'):
                for x in children(s):
                    while S[x][0] == 'let': x = S[x][2]
                    need(S[x][0] != 'case_of', 'screen')
# ---------- S and D ----------
def val(e): return e if isn(e) else 2 ** e['power'] + e['plus'] - e['minus']
def image(e, C):
    if isn(e): return max(0, e - C)
    return 0 if 2 ** e['power'] + e['plus'] <= e['minus'] + C else {'minus': e['minus'] + C, 'plus': e['plus'], 'power': e['power']}
def mkset(*m): return {'kind': 'set', 'members': sorted(set(m))}
def iv(l, u): return {'kind': 'interval', 'lower': l, 'upper': u}
def setS(row, a, b, cert):
    m, n = max(a, b), min(a, b); u = 2 ** b - 1 if not cert else {'minus': 1, 'plus': a, 'power': b}; l = 0 if b == 1 else 2 ** (b - 1) if not cert else {'minus': 0, 'plus': a, 'power': b - 1}
    if row == 'add': return mkset(a + 1) if a == b >= 2 else mkset(m, m + 1)
    if row == 'sub': return iv(1, 1) if a < b else iv(1, max(1, a - 1)) if a == b else iv(1, a) if a == b + 1 else mkset(a - 1, a)
    if row == 'mul': return mkset(1, m) if n == 1 else mkset(a + b - 1, a + b)
    if row == 'divmod': return iv(a + 4, a + 4) if b == 1 else iv(max(5, a - b + 4), a + 4)
    if row == 'shl':
        if not cert: l += a; u += a
        if a >= 2: return iv(l, u)
        return iv(1, 2) if b == 1 else {'kind': 'point-interval', 'point': 1, 'lower': l, 'upper': u}
    if row == 'shr': return iv(1, 1) if b > bits(a) else iv(max(1, a - u), max(1, a - l))
    if row == 'and': return mkset(a) if a == b else iv(1, n)
    if row == 'or': return mkset(m)
    return mkset(m) if a != b else iv(1, max(1, a - 1))
def imageS(S, C):
    if S['kind'] == 'set': return mkset(*(max(0, s - C) for s in S['members']))
    l, u = image(S['lower'], C), image(S['upper'], C)
    if S['kind'] == 'interval': return iv(l, u)
    p = max(0, S['point'] - C)
    return iv(0, u) if p == 0 and l == 0 else {'kind': 'point-interval', 'point': p, 'lower': l, 'upper': u}
def only(S):
    if S['kind'] == 'set': return S['members'][0] if len(S['members']) == 1 else None
    if S['kind'] == 'interval' and isn(S['lower']) and S['lower'] == S['upper']: return S['lower']
def ends(S): return (S['members'][0], S['members'][-1]) if S['kind'] == 'set' else (S.get('point', S['lower']), S['upper'])
EXPR = {'add': 'bits(left+right)', 'sub': 'bits(max(left-right,0))', 'mul': 'bits(left*right)', 'divmod': '3+bits(quotient)+bits(remainder)', 'shl': 'bits(left<<right)', 'shr': 'bits(left>>right)', 'and': 'bits(left&right)', 'or': 'bits(left|right)', 'xor': 'bits(left^right)'}
KIND = {'add': 'constructed-sum', 'sub': 'constructed-difference', 'mul': 'constructed-product', 'shl': 'constructed-shift', 'shr': 'constructed-shift', 'and': 'constructed-bits', 'or': 'constructed-bits', 'xor': 'constructed-bits'}

class Run:
    def __init__(s, D, dec, obs):
        s.D = D; s.obs = obs; s.out = []; s.F = D['program']['definitions']; s.W, s.C = D['grant']['W'], D['grant']['C']; s.init = [s.W, s.C]
        s.n = 0; s.paid = [0, 0]; s.latest = [0, 0]; s.visits = {}; s.formed = 0; s.act = 0; s.frames = []; s.sample = None
        s.cnt = dict(BUILTIN); s.cnt.update(dec); P = D['pool']; ctx = D['context']; en = D['program']['entry']; s.sched = ctx['schedule']
        used = set(); todo = [D['admissions'][D['offered'][0]]] + D['builtin_pool'] + [x[1] for f in s.F.values() for x in f['sites'].values() if x[0] == 'literal']
        while todo:
            l = todo.pop()
            if l in used: continue
            used.add(l); v = P[l]
            if not isn(v): todo += v[1] if v[0] == 'tuple' else [v[4]] if v[0] == 'case' else []
        s.vals = {}; zero = False
        for v in P.values(): zero |= v == 0 or v == ['natural', 1, '0']
        def mk(l):
            if l not in s.vals:
                v = P[l]
                if isn(v) or v[0] == 'natural': n = v if isn(v) else int(v[2][::-1], 2); s.vals[l] = V('natural', l if n else ['canonical', 'natural-zero'], n)
                elif v[0] == 'tuple': s.vals[l] = V('tuple', l, f=[mk(x) for x in v[1]])
                else: s.vals[l] = V('case', l, f=[mk(v[4])], tag=(v[1], v[2], v[3]))
            return s.vals[l]
        for l in used: mk(l)
        e = [v for v in s.vals.values() if v.k == 'tuple' and not v.f]; s.empty = e[0] if e else V('tuple', ['builtin', 'empty-tuple'])
        o = [v for v in s.vals.values() if v.k == 'case' and v.tag == ('option', 2, 0) and v.f[0].k == 'tuple' and not v.f[0].f]
        s.none = o[0] if o else V('case', ['builtin', 'none'], f=[s.empty], tag=('option', 2, 0))
        cov = {d: 'all-variable-head' if any(map(allvar, f['rules'])) else 'coverage-unestablished' for d, f in s.F.items() if 'rules' in f}
        s.ctx = dict(ctx, admitted_input=mk(D['admissions'][D['offered'][0]]).name, choices=s.cnt, entry=en, grant=D['grant'], offered=D['offered'], selection=D['selection'],
                     meaning_manifest={'head_coverage': cov, 'possible_effects': ['unmatched-call'] if 'coverage-unestablished' in cov.values() else []})
        if zero: s.ctx['canonical_zero'] = ['canonical', 'natural-zero']
    def emit(s, o): s.out.append(dump(srt(dict(o, batch=s.D['batch'], start=s.D['start'], observer=s.obs))))
    def name(s): s.formed += 1; return ['formed', s.formed]
    def place(s, d, o): return {'definition': d, 'occurrence': o, 'site': f'{d}.{o}'}
    # one event. kind: sized, paired, work. stage(): (fragment members, value, result_source kind, route)
    def event(s, act, d, o, name, source, kind, w, c, quote, stage, ops=(), S=None, size=None, cert=None, position=None, prow=None):
        site = s.place(d, o); vis = s.visits[d, o] = s.visits.get((d, o), 0) + 1; W, C = s.W, s.C
        hook = s.sched['after'] if isinstance(s.sched, dict) and s.sched['selection'] == [d, o, vis] else None
        L = dict(site, kind='private-event', activation=act, attempted_debit=None, balances_before=[W, C], committed_prefix_before=s.n, committed_prefix_after=s.n, committed_pair=list(s.paid),
                 debit_attempted=False, deficits=[0, 0], event=name, event_debit=[0, 0], fragments=[], held_account=[], holds_consumed=[], holds_reached=[], holds_released=[], initial=s.init,
                 latest_debit=s.latest, outstanding=[0, 0], request_prefix=[], trail_prefix=[], requested=[w, c], settled=[W, C], source=source, start_context=s.ctx, visit=vis)
        fr = L['fragments']; pc = [f for k, f in s.frames if k == 'c']; pp = [f for k, f in s.frames if k == 'p']; L['pending_arguments'] = [f for k, f in s.frames if k == 'a']
        if pc: L['pending_construction'] = pc
        if pp or hook == 'before-quote': L['pending_primitives'] = pp
        def halt(phase, stop, pub): L['phase'] = phase; L.setdefault('terminal', {})['stop'] = stop; s.emit(L); raise Stop(stop, pub)
        def hstop(out): 
            x = dict(site, after=hook, cause=s.sched['cause'], committed_pair=list(s.paid), committed_prefix=s.n, outstanding_at_stop=out, phase='HostStop', visit=vis)
            if hook != 'before-quote': x['scheduled_stage'] = {'hold': 'after_full_hold', 'commit': 'after_commit'}[hook]
            return x
        if hook == 'before-quote': L['requested'] = L['deficits'] = None; L['pending_loops'] = []; halt('HostStop', hstop([0, 0]), {'cause': s.sched['cause']})
        prim = name in OPS
        if prim: L['primitive'] = {'position_check': 'unreached', 'result_source': 'unreached', 'route': 'unreached'}
        def refuse(phase, axis): halt(phase, dict(site, axis=axis, limiting_scope='serial-root', phase=phase, visit=vis), {'axis': axis})
        fr.append(dict(quote, phase='Quote', requested=[None, None] if cert else [w, None] if kind == 'sized' else [w, c]))
        if kind == 'paired':
            fr.append({'phase': 'PairCheck', 'work_affordable': w <= W, 'construction_affordable': c <= C})
            if w > W or c > C: L['deficits'] = [max(0, w - W), max(0, c - C)]; refuse('PairCheck', 'work' if w > W else 'construction')
        else:
            ok = not cert and w <= W; ck = {'phase': 'WorkCheck', 'affordable': ok}; fr.append(ck)
            if not ok:
                if kind == 'work': L['deficits'] = [w - W, 0]
                else:
                    Dm = imageS(S, C); lo, hi = ends(Dm); names = [x.name for x in ops]; sy = dict(site, operands=names, price_row=prow, profile='a4-pair', visit=vis)
                    ck['size_pass'] = 'unreached'
                    ck['width_evidence'] = {'classification': 'sufficient' if val(hi) == 0 else 'short' if val(lo) > 0 else 'undetermined', 'deficit_image': Dm, 'exact_deficit': only(Dm), 'exact_width': only(S), 'minimum': lo, 'possible_widths': S,
                                            'symbolic_deficit': dict(sy, C=C, expression=f'max(0,{EXPR[name]}-C)')}
                    L['requested'] = [w, only(S)]; L['deficits'] = [None if cert else w - W, only(Dm)]
                    if cert: ck['work_certificate'] = {'available': W, 'power': cert - 1, 'row': 'shl.natural', 'width': cert, 'symbolic_deficit': dict(sy, W=W, expression='a+b+R+T+gamma-W')}; L['requested'] = [None, None]
                refuse('WorkCheck', 'work')
        full = {'phase': 'FullHold', 'pair': [w, c], 'unreserved': [W - w, C - c]}
        if kind == 'sized':
            fr.append({'phase': 'WorkHold', 'pair': [w, 0], 'unreserved': [W - w, C]}); L['holds_reached'].append([w, 0])
            if size is not None: fr.append(dict(size, phase='SizePass', construction=c))
            if c > C:
                fr += [{'phase': 'ConstructionCheck', 'affordable': False, 'deficit': c - C}, {'phase': 'Release', 'pair': [w, 0]}]
                L['holds_released'] = [[w, 0]]; L['deficits'] = [0, c - C]; refuse('ConstructionCheck', 'construction')
            full['replaces'] = [w, 0]
        fr.append(full); L['holds_reached'].append([w, c])
        if hook == 'hold':
            fr += [{'phase': 'HostStop', 'after': 'hold', 'cause': s.sched['cause'], 'outstanding': [w, c]}, {'phase': 'Release', 'pair': [w, c]}]; L['holds_released'] = [[w, c]]
            if prow in ('add', 'sub'): L['primitive']['route'] = 'natural-' + name
            halt('HostStop', hstop([w, c]), {'cause': s.sched['cause']})
        if position: fr.append(dict(position, phase='PositionCheck'))
        st, v, rk, route = stage(); s.n += 1; s.W -= w; s.C -= c; s.paid = [s.paid[0] + w, s.paid[1] + c]; s.latest = [w, c]
        pe = dict(site, activation=act or 1, commit_ordinal=s.n, visit=vis); fr += [dict(st, phase='Stage'), {'phase': 'Commit', 'debit': [w, c], 'paid_event': pe, 'publication': st}]
        L.update(attempted_debit=[w, c], debit_attempted=True, event_debit=[w, c], latest_debit=[w, c], holds_consumed=[[w, c]], committed_prefix_after=s.n, committed_pair=list(s.paid), settled=[s.W, s.C], terminal={'commit': pe}, phase='Commit')
        if prim:
            L['primitive'] = {'position_check': 'unreached', 'result_source': {'kind': rk, 'reference': v.name}, 'route': route}
            if route == 'natural-compare': del L['primitive']['position_check']
        if s.D['selection'] == [d, o, vis]: s.sample = ([w, c], [s.W, s.C])
        if hook == 'commit': halt('Commit', hstop([0, 0]), {'cause': s.sched['cause']})
        s.emit(L); return Ret(v, pe)
    # children of a site, with the open frame
    def kids(s, act, d, o, env, occs, kind, extra):
        out = []; done = []
        for i, x in enumerate(occs, 1):
            f = dict(s.place(d, o), activation=act, position=i, child=x, completed=list(done), **extra)
            if kind == 'c': f['contribution_reads'] = s.reads(out)
            s.frames.append((kind, f)); r = s.ev(act, d, x, env); s.frames.pop(); out.append(r)
            q = {'position': i, 'reference': r.v.name, **({'origin': r.origin} if r.origin else {'paid_event': r.paid})}
            if kind != 'a': q['site'] = s.place(d, x)
            done.append(q)
        return out, done
    def reads(s, rs): return [{'access': 'argument-contribution', 'phase': 'OperandObtained', 'position': i, 'reference': r.v.name, 'contribution': h(r.v)} for i, r in enumerate(rs, 1)]
    def struct(s, act, d, o, tr, **k): s.emit(dict(s.place(d, o), kind='private-structure', start_context=s.ctx, transition=tr, available=[s.W, s.C], committed_prefix=s.n, activation=act, **k))
    def ev(s, act, d, o, env):
        x = s.F[d]['sites'][o]; t = x[0]
        if t == 'literal': v = s.vals[x[1]]; return s.event(act, d, o, t, {'literal': x[1], 'reference': v.name}, 'work', 1, 0, {}, lambda: ({'reference': v.name}, v, 0, 0))
        if t == 'local': v, src = env[x[1]]; return s.event(act, d, o, t, src, 'work', 1, 0, {}, lambda: ({'reference': v.name}, v, 0, 0))
        if t == 'let':
            r = s.ev(act, d, x[1], env); b = f'{d}.{o}'
            src = {'binder': b, 'bound_at_prefix': s.n, 'let_site': s.place(d, o), 'reference': r.v.name, **({'initializer_origin': r.origin} if r.origin else {'initializer_paid_event': r.paid})}
            s.struct(act, d, o, 'let-extension', **src); return s.ev(act, d, x[2], {**env, b: (r.v, dict(src, activation=act))})
        if t == 'case_of': return s.analysis(act, d, o, x, env)
        if t == 'call': return s.call(act, d, o, x, env)
        if t in ('tuple', 'case'):
            occ = children(x); rs, done = s.kids(act, d, o, env, occ, 'c', {'event': t}); src = {'operands': done}
            if t == 'case': src.update(choice=x[1], count=s.cnt[x[1]], alternative=x[2])
            j = len(rs); vs = [r.v for r in rs]
            def stage(): v = V(t, s.name(), f=vs, tag=(x[1], s.cnt[x[1]], x[2]) if t == 'case' else None); return {'header': header(v), 'reference': v.name, 'slots': [q.name for q in vs]}, v, 0, 0
            return s.event(act, d, o, t, src, 'paired', sum(map(h, vs)) + j + 1, j + 1, {'arity': j, 'contribution_reads': s.reads(rs)}, stage)
        op = x[1] if t == 'prim' else t; rs, done = s.kids(act, d, o, env, children(x), 'p', {'event': op}); src = {'operands': done}; vs = [r.v for r in rs]; ops = vs
        hd = []
        for i, v in enumerate(vs, 1):
            q = {'access': 'operand-header', 'contribution': h(v), 'kind': v.k, 'phase': 'Quote', 'position': i, 'reference': v.name}
            if v.k == 'natural': q['width'] = bits(v.n)
            if t == 'length' and v.k == 'tuple': q['arity'] = len(v.f)
            hd.append(q)
        Q = {'operand_headers': hd}; none = s.none; sh = sum(map(h, vs))
        if t in ('length', 'get'):
            acc = []; pos = None; rk, route, v, w, c = 'admitted-none', 'wrong-kind', none, sh + 1, 0
            if t == 'length' and vs[0].k == 'tuple':
                j = len(vs[0].f)
                def stage(): v = V('natural', s.name(), j); return {'accesses': [], 'arity': j, 'reference': v.name, 'result_source': {'kind': 'arity', 'reference': v.name}, 'route': 'tuple', 'width': bits(j)}, v, 0, 0
                return s.event(act, d, o, t, src, 'paired', 1 + bits(j), bits(j), Q, stage)
            if t == 'get' and vs[0].k == 'tuple' and vs[1].k == 'natural':
                i, j = vs[1].n, len(vs[0].f); route = 'out-of-range'
                pos = {'arity': j, 'in_range': i < j, 'index': vs[1].name, 'tuple': vs[0].name, 'accesses': [{'access': 'index-value', 'phase': 'PositionCheck', 'position': 2, 'reference': vs[1].name, 'value': i}] if j and bits(i) <= bits(j) else []}
                if i < j: v = vs[0].f[i]; rk = 'field-slot'; route = 'in-range'; w = 2 + bits(i); acc = [{'access': 'field-slot', 'index': i, 'obtained_reference': v.name, 'phase': 'Stage', 'position': 1, 'reference': vs[0].name}]
            return s.event(act, d, o, t, src, 'work', w, 0, Q, lambda: ({'accesses': acc, 'reference': v.name, 'result_source': {'kind': rk, 'reference': v.name}, 'route': route}, v, 0, 0), position=pos)
        pk = {'add': 'wrong_kind_add_price', 'sub': 'wrong_kind_sub_price', 'compare': 'b8_price'}.get(op, 'e4_price')
        if any(v.k != 'natural' for v in vs):
            route = op + '.wrong-kind' if op in SEVEN else 'wrong-kind'
            Q[pk] = {'R': 0, 'T': 0, 'alpha': sh, 'contributions': list(map(h, vs)), 'gamma': 1, 'route': route}
            return s.event(act, d, o, op, src, 'work', sh + 1, 0, Q, lambda: ({'construction': 0, 'reference': none.name}, none, 'admitted-none', route))
        return s.natural(act, d, o, op, src, Q, pk, vs)
    def natural(s, act, d, o, op, src, Q, pk, vs):
        X, Y = vs; x, y = X.n, Y.n; a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2)); al = a + b; lo = 0 if b == 1 else 2 ** (b - 1) if b <= max(bits(s.W) + 2, bits(a)) else None
        rg = lambda i, f, l, sw: {'first': f, 'last': l, 'position': i, 'reference': vs[i - 1].name, 'sweep': sw}
        col = lambda na, nb: [rg(1, 0, na - 1, 'column'), rg(2, 0, nb - 1, 'column')]
        if op == 'compare':
            same = a == b; w = al + 3 + 4 * p + 1 + (2 * m if same else 0); Q[pk] = {'R': 3, 'T': 4 * p, 'a': a, 'alpha': al, 'b': b, 'gamma': 1 + (2 * m if same else 0), 'm': m, 'p': p, 'route': 'natural-compare'}
            fd = (x ^ y).bit_length() - 1 if x != y else None
            wit = {'digit_ranges': [rg(i, a - 1, fd or 0, 'compare') for i in (1, 2)], 'first_difference': fd, 'method': 'digits'} if same else {'digit_ranges': [], 'method': 'width', 'widths': [a, b]}
            def stage():
                v = V('case', s.name(), f=[s.empty], tag=('order', 3, 0 if x < y else 1 if x == y else 2))
                return {'construction': 2, 'header': header(v), 'order_witness': wit, 'payload_source': {'kind': 'admitted-empty-tuple', 'reference': s.empty.name}, 'reference': v.name, 'slots': [s.empty.name]}, v, 'order-case', 'natural-compare'
            return s.event(act, d, o, op, src, 'paired', w, 2, Q, stage)
        if op == 'divmod':
            cl = {'classification': 'zero' if y == 0 else 'positive', 'method': 'zero-mark' if b == 1 else 'validated-width', 'reference': Y.name}; pr = {'a': a, 'b': b, 'alpha': al, 'p': p, 'divisor_classification': cl}; Q[pk] = pr
            if y == 0:
                pr.update(R=3, T=0, gamma=1, route='divmod.zero'); Z = V('natural', ['canonical', 'natural-zero'])
                def stage():
                    v = V('tuple', s.name(), f=[Z, X])
                    return {'construction': 3, 'header': header(v), 'reference': v.name, 'slots': [Z.name, X.name], 'slot_origins': [{'reference': Z.name, 'source': 'descriptor-canonical-zero'}, {'reference': X.name, 'source': 'obtained-dividend'}]}, v, 'formed-tuple', 'divmod.zero'
                return s.event(act, d, o, op, src, 'paired', al + 4, 3, Q, stage)
            q, r = divmod(x, y); K = max(1, a - b + 1); R = a + 4; short = a < b; B = b + 1; route = 'divmod.short' if short else 'divmod.funded'
            T = 8 * p + (0 if short else B); g = R if short else 2 * B + 2 * K * (3 * B + 1) + 2 * b + 3; pr.update(K=K, L=min(a, b), R=R, T=T, gamma=g, route=route)
            c = 3 + bits(q) + bits(r); wd = {'quotient': bits(q), 'remainder': bits(r)}
            rs = [rg(1, a - 1, 0, 'remainder-emission')] if short else [rg(1, a - 1, 0, 'dividend'), rg(2, b - 1, 0, 'compare')] + ([rg(2, 0, b - 1, 'subtract')] if q else [])
            def stage():
                n1, n2 = V('natural', s.name(), q), V('natural', s.name(), r); v = V('tuple', s.name(), f=[n1, n2])
                ns = [{'binary_digits': bin(z.n)[2:], 'natural': z.n, 'reference': z.name, 'role': ro, 'width': bits(z.n)} for z, ro in ((n1, 'quotient'), (n2, 'remainder'))]
                return {'construction': c, 'digit_ranges': rs, 'header': header(v), 'natural_stages': ns, 'reference': v.name, 'slots': [n1.name, n2.name], 'widths': wd}, v, 'formed-tuple', route
            if short: return s.event(act, d, o, op, src, 'paired', al + R + T + g, c, Q, stage)
            return s.event(act, d, o, op, src, 'sized', al + R + T + g, c, Q, stage, vs, setS(op, a, b, 0), {'digit_ranges': rs, 'widths': wd}, prow=route)
        row = op + '.natural'; pr = {'a': a, 'alpha': al, 'b': b, 'route': row}; cert = None; size = 1
        if op == 'shl' and b >= bits(s.W) + 2: Q[pk] = pr; return s.event(act, d, o, op, src, 'sized', None, None, Q, None, vs, setS(op, a, b, 1), None, cert=b, prow=row)
        if op == 'add': z = x + y; R = m + 1; T = 4 * p; g = 2 * (m + 1); e1 = e2 = col(a, b)
        elif op == 'sub': z = max(0, x - y); R = a; T = 4 * p; g = 2 * (m + 1); e1 = e2 = col(a, b)
        elif op == 'mul': z = x * y; R = a + b; T = 8 * p; g = 2 * (a * b + R); c = bits(z); e1 = col(a, b); e2 = col(min(a, c), min(b, c))
        elif op == 'shl':
            R = a + 2 ** b - 1; p = bits(2 * (R + 2)); T = 4 * p; g = b + 1 + R; z = None if al + R + T + g > s.W else x << y
            e1 = [rg(2, b - 1, 0, 'amount')] + ([rg(1, 0, 0, 'zero-test')] if a == 1 else []); e2 = [rg(1, 0, a - 1, 'copy')] if x else []
        elif op == 'shr':
            near = b <= bits(a); p = bits(2 * (a + 2)); T = 4 * p; R = max(1, a - lo) if near else 1; g = b + R if near else 1; z = x >> y if y < a else 0
            e1 = [rg(2, b - 1, 0, 'amount')]; e2 = [rg(1, y, a - 1, 'copy')] if y < a else []
            if not near: size = None; Q['header_size'] = {'basis': 'headers', 'construction': 1, 'size_pass': 'unreached'}
        else:
            z = {'and': x & y, 'or': x | y, 'xor': x ^ y}[op]; R = t = min(a, b) if op == 'and' else m; T = 4 * p; g = R + 1; c = bits(z)
            e1 = [rg(i, min(t, v) - 1, c - 1, 'column') for i, v in ((1, a), (2, b)) if min(t, v) >= c]; e2 = col(min(c, a), min(c, b))
        w = al + R + T + g; c = bits(z) if z is not None else None
        if op in ('add', 'sub'): Q[f'natural_{op}_price'] = {'R': R, 'T': T, 'left_width': a, 'm': m, 'p': p, 'right_width': b, 'work': w}
        else: Q[pk] = dict(pr, R=R, T=T, gamma=g, p=p)
        def stage(): v = V('natural', s.name(), z); return {'binary_digits': bin(z)[2:], 'digit_ranges': e2, 'natural': z, 'reference': v.name, 'width': c}, v, KIND[op], 'natural-' + op if op in ('add', 'sub') else row
        return s.event(act, d, o, op, src, 'sized', w, c, Q, stage, vs, setS(op, a, b, 0), {'digit_ranges': e1} if size else None, prow=op if op in ('add', 'sub') else row)
    def analysis(s, act, d, o, x, env):
        vis = s.visits[d, o] = s.visits.get((d, o), 0) + 1; ch = [x[2], s.cnt[x[2]]]; four = {'visit': vis, 'choice': ch, 'subject_site': s.place(d, x[1]), 'subject_prefix_before': s.n}
        s.struct(act, d, o, 'analysis-enter', **four)
        try: r = s.ev(act, d, x[1], env)
        except Stop as e: s.struct(act, d, o, 'analysis-subject-cut', stop=e.stop, **four); raise
        v = r.v; org = r.origin or r.paid; acc = [{'access': 'subject-header', 'phase': 'AnalysisSelection', 'reference': v.name}]; env2 = env; body = None; sel = {'kind': 'Q-CaseNone', 'reference': s.none.name}
        if v.k == 'case' and list(v.tag[:2]) == ch:
            for i, (j, b) in enumerate(x[3]):
                if j == v.tag[2]:
                    p = v.f[0]; acc.append({'access': 'payload-reference', 'phase': 'AnalysisSelection', 'reference': v.name, 'obtained_reference': p.name}); bn = f'{d}.{o}.b{i}'
                    bi = {'binder': bn, 'reference': p.name, 'activation': act, 'analysis_site': s.place(d, o), 'analysis_visit': vis, 'branch_position': i, 'bound_at_prefix': s.n, 'subject_reference': v.name, 'subject_origin': org}
                    sel = {'kind': 'branch', 'position': i, 'binding': bi, 'body': s.place(d, b)}; body = b; env2 = {**env, bn: (p, bi)}; break
            else: body = x[4]; sel = {'kind': 'else', 'body': s.place(d, body)}
        s.struct(act, d, o, 'analysis-select', accesses=acc, selection=sel, subject_header=header(v), subject_origin=org, subject_reference=v.name, **four)
        if body is None: return Ret(s.none, r.paid, dict(s.place(d, o), visit=vis, activation=act, origin='Q-CaseNone'))
        return s.ev(act, d, body, env2)
    def call(s, act, d, o, x, env):
        g = x[1]; f = s.F[g]; rs, done = s.kids(act, d, o, env, x[2], 'a', {'target': g})
        ready = [{'position': i, 'reference': r.v.name, 'paid_event': r.paid, **({'origin': r.origin} if r.origin else {})} for i, r in enumerate(rs, 1)]; new = s.act + 1
        binds = [{'binder': f'{g}.{p}', 'bound_by_commit': s.n + 1, 'reference': r.v.name} for p, r in zip(f['parameters'], rs)]
        src = {'target': g, 'child_sites': x[2], 'formals': [f'{g}.{p}' for p in f['parameters']]}
        com = {'visit': s.visits.get((d, o), 0) + 1, 'target': g, 'ready_arguments': ready}
        try: r = s.event(act, d, o, 'call', src, 'work', 1, 0, {'prepayment': ready}, lambda: ({'activation': new, 'bindings': binds, 'definition': g}, s.none, 0, 0))
        except Stop as e:
            if 'rules' in f and 'axis' in e.pub: s.struct(act, d, o, 'rule-selection', phase='WorkCheck', selection='unreached', **com)
            raise
        s.act = new; com.update(callee_activation=new, call_commit_ordinal=s.n, phase='RuleSelection')
        if 'root' in f: s.ev2 = None; q = s.ev(new, g, f['root'], {b['binder']: (z.v, b) for b, z in zip(binds, rs)})
        else:
            rej = []
            for i, ru in enumerate(f['rules']):
                acc = []; sub = []; bad = None; e2 = {}
                for pp, (p, z) in enumerate(zip(ru['patterns'], rs), 1):
                    v = z.v; k = 0
                    def look(a, dep, q, **e): acc.append({'access': a, 'phase': 'RuleSelection', 'parameter_position': pp, 'payload_depth': dep, 'reference': q.name, **e})
                    while True:
                        if p[0] == 'var':
                            row = {'binder': f'{g}.r{i}.{p[1]}', 'reference': v.name, 'rule': i, 'parameter_position': pp, 'payload_depth': k, 'activation': new, 'bound_at_prefix': s.n, 'argument_reference': z.v.name, 'argument_paid_event': z.paid}
                            if z.origin: row['argument_origin'] = z.origin
                            sub.append(row); e2[row['binder']] = (v, row); break
                        look('pattern-header', k, v, header=header(v)); want = (p[1], s.cnt[p[1]], p[2])
                        if v.k != 'case': bad = {'payload_depth': k, 'reason': 'non-case'}; break
                        if v.tag != want: bad = {'payload_depth': k, 'reason': 'different-tag', 'expected': list(want), 'observed': list(v.tag)}; break
                        look('pattern-payload-reference', k, v, obtained_reference=v.f[0].name); v = v.f[0]; k += 1
                        if not p[3]:
                            look('empty-payload-header', k, v, header=header(v))
                            if v.k != 'tuple' or v.f: bad = {'payload_depth': k, 'reason': 'non-empty-payload'}
                            break
                        p = p[3][0]
                    if bad: break
                if not bad: break
                rej.append({'rule': i, 'failing_position': pp, 'accesses': acc, 'discarded_bindings': sub, 'failure': bad})
            else:
                s.struct(act, d, o, 'rule-selection', selection='unmatched', rejected=rej, failure={'definition': g, 'argument_references': [z.v.name for z in rs], 'held': []}, **com); raise Fail(g, [z.v for z in rs])
            s.struct(act, d, o, 'rule-selection', selection='matched', rejected=rej, selected={'rule': i, 'body': s.place(g, ru['body']), 'accesses': acc, 'substitution': sub}, **com)
            q = s.ev(new, g, ru['body'], e2)
        return Ret(q.v, r.paid)
    def run(s):
        D = s.D; en = D['program']['entry']; f = s.F[en]; H = D['offered'][0]; v = s.vals[D['admissions'][H]]; b = f"{en}.{f['parameters'][0]}"; pr = {'later_readable_state': {}, 'public_actions': []}; acc = []
        bind = {'binder': b, 'bound_by_commit': 1, 'reference': v.name}
        def show(v, extra):
            e = dict(extra, phase='Projection', observer=s.obs, reference=v.name)
            if v.k == 'natural': acc.append(dict(e, access='natural-payload')); return
            acc.append(dict(e, access='construction-header'))
            for i, q in enumerate(v.f, 1): acc.append(dict(e, access='construction-slot', position=i, obtained_reference=q.name)); show(q, extra)
        top = lambda v: v.n if v.k == 'natural' else text(v)
        try:
            s.event(None, en, 'entry', 'entry', {'binder': b, 'handle': H, 'reference': v.name}, 'work', 1, 0, {}, lambda: ({'activation': 1, 'bindings': [bind], 'definition': en}, v, 0, 0)); s.act = 1
            r = s.ev(1, en, f['root'], {b: (v, bind)}); pr['result'] = top(r.v); show(r.v, {})
        except Stop as e: pr['stop'] = e.pub
        except Fail as e:
            pr['failure'] = {'held': [], 'payload': {'definition': e.d, 'arguments': [top(v) for v in e.args_]}}
            for i, v in enumerate(e.args_, 1): show(v, {'failure_argument': i})
        if s.obs == 'linked-exact': pr['selected_debit'], pr['available'] = s.sample or ([0, 0], [s.W, s.C])
        s.emit({'kind': 'public-projection', 'projection': pr, 'private_projection_accesses': acc}); return s.out
def evaluate(raw, obs):
    """(exit, text of the record, why)"""
    try:
        D = parse(raw); dec = check_doc(D); G = grounds(D, dec, obs)
        if len(G) > 1: return 2, '', f'{len(G)} grounds'
        if G: return 0, dump(srt({'batch': D['batch'], 'start': D['start'], 'observer': obs, 'kind': 'pre-entry', 'report': G[0]})) + '\n', 'ground'
        screen(D)
    except Bad as e: return 2, '', str(e)
    return 0, ''.join(l + '\n' for l in Run(D, dec, obs).run()), 'run'
if __name__ == '__main__':
    threading.stack_size(512 << 20)
    def main():
        global code; code, out, why = evaluate(sys.stdin.buffer.read(), sys.argv[1]); sys.stdout.buffer.write(out.encode())
        if code: print(why, file=sys.stderr)
    t = threading.Thread(target=main); t.start(); t.join(); sys.exit(code)
