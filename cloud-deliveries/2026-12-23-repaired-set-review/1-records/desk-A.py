#!/usr/bin/env python3
"""Desk program for edition 3 (reader of part 1). Written from EDITION.md, the contract in
descriptor.json and PROGRAM-INPUT.md alone, with the owner's decision on formed names.
usage: desk.py DOCUMENT OBSERVER      prints one JSON answer
Parts: 1 reader, 2 document check, 3 grounds, 4 screen, 5 machine, 6 answers."""
import sys, json, threading
sys.setrecursionlimit(200000)
MARKS = set('.(),\u27e8\u27e9')
BUILTIN = {'option': 2, 'order': 3, 'truth': 2}

# ------------------------------------------------------------------ 1 reader (PI 15, E3-a)
class Refuse(Exception):          # reader refusal: byte = first byte no suffix can mend
    def __init__(s, byte, why): s.byte, s.why = byte, why
class Obj(list):                  # object as ordered list of pairs
    def d(s): return dict(s)
def read(b):
    n = len(b); WS = b' \t\n\r'
    if n > 8000000: raise Refuse(8000000, 'too long')
    def ws(i):
        while i < n and b[i] in WS: i += 1
        return i
    def string(i):                # i after the opening quote; gives (text, index after closing quote)
        s = i
        while True:
            if i >= n: raise Refuse(n, 'text ends in a string')
            c = b[i]
            if c == 0x22: return b[s:i].decode(), i + 1
            if c == 0x5c: raise Refuse(i, 'escape sequence')
            if c < 0x20: raise Refuse(i, 'control byte in a string')
            if c < 0x80: i += 1; continue
            if   0xc2 <= c <= 0xdf: rest = [(0x80, 0xbf)]
            elif c == 0xe0: rest = [(0xa0, 0xbf), (0x80, 0xbf)]
            elif c == 0xed: rest = [(0x80, 0x9f), (0x80, 0xbf)]
            elif 0xe1 <= c <= 0xef: rest = [(0x80, 0xbf)] * 2
            elif c == 0xf0: rest = [(0x90, 0xbf)] + [(0x80, 0xbf)] * 2
            elif 0xf1 <= c <= 0xf3: rest = [(0x80, 0xbf)] * 3
            elif c == 0xf4: rest = [(0x80, 0x8f)] + [(0x80, 0xbf)] * 2
            else: raise Refuse(i, 'byte cannot start a UTF-8 character')
            for lo, hi in rest:
                i += 1
                if i >= n: raise Refuse(n, 'text ends in a character')
                if not lo <= b[i] <= hi: raise Refuse(i, 'byte cannot continue this UTF-8 character')
            i += 1
    def value(i, depth):
        i = ws(i)
        if i >= n: raise Refuse(n, 'text ends where a value is due')
        c = b[i]
        if c == 0x22: return string(i + 1)
        if 0x30 <= c <= 0x39:
            j = i + 1
            if c != 0x30:
                while j < n and 0x30 <= b[j] <= 0x39: j += 1
            elif j < n and 0x30 <= b[j] <= 0x39: raise Refuse(j, 'leading zero')
            t = 0
            t = int(b[i:j]) if j - i < 4000 else bigint(b[i:j])
            return t, j
        if c == 0x6e:
            for k, w in enumerate(b'null'):
                if i + k >= n: raise Refuse(n, 'text ends in null')
                if b[i + k] != w: raise Refuse(i + k, 'not null')
            return None, i + 4
        if c in b'[{':
            if depth == 64: raise Refuse(i, 'container 65 opened')
            depth += 1
            if c == 0x5b:
                out = []; i = ws(i + 1)
                if i < n and b[i] == 0x5d: return out, i + 1
                while True:
                    v, i = value(i, depth); out.append(v); i = ws(i)
                    if i >= n: raise Refuse(n, 'text ends in an array')
                    if b[i] == 0x5d: return out, i + 1
                    if b[i] != 0x2c: raise Refuse(i, 'neither comma nor closing bracket')
                    i += 1
            out = Obj(); seen = set(); i = ws(i + 1)
            if i < n and b[i] == 0x7d: return out, i + 1
            while True:
                i = ws(i)
                if i >= n: raise Refuse(n, 'text ends in an object')
                if b[i] != 0x22: raise Refuse(i, 'a member name is due')
                k, i = string(i + 1)
                if k in seen: raise Refuse(i - 1, 'repeated member name')
                seen.add(k); i = ws(i)
                if i >= n: raise Refuse(n, 'text ends before a colon')
                if b[i] != 0x3a: raise Refuse(i, 'a colon is due')
                v, i = value(i + 1, depth); out.append((k, v)); i = ws(i)
                if i >= n: raise Refuse(n, 'text ends in an object')
                if b[i] == 0x7d: return out, i + 1
                if b[i] != 0x2c: raise Refuse(i, 'neither comma nor closing brace')
                i += 1
        raise Refuse(i, 'byte starts no value')
    v, i = value(0, 0); i = ws(i)
    if i < n: raise Refuse(i, 'bytes after the document')
    return v
def bigint(b):
    try: sys.set_int_max_str_digits(0)
    except AttributeError: pass
    return int(b)

# ------------------------------------------------------------------ 2 document check
class Bad(Exception): pass                       # document error: my own words
def need(c, why):
    if not c: raise Bad(why)
def isnat(x): return isinstance(x, int) and not isinstance(x, bool)
def isstr(x): return isinstance(x, str)
def islist(x): return isinstance(x, list) and not isinstance(x, Obj)
def fixed(o, what, must, may=()):
    need(isinstance(o, Obj), what + ' is no object')
    d = dict(o)
    for k in d: need(k in must or k in may, '%s has a member %s that is not allowed' % (what, k))
    for k in must: need(k in d, '%s lacks the member %s' % (what, k))
    return d
def bits(x): return max(1, x.bit_length())

class Doc: pass
def check(v):
    """E3-a. Gives the resolved document or raises Bad."""
    D = Doc()
    t = fixed(v, 'the document', ('batch', 'start', 'context', 'pool', 'admissions', 'offered', 'grant',
                                  'declarations', 'program', 'selection', 'builtin_pool'))
    need(isstr(t['batch']) and isstr(t['start']), 'batch and start are strings')
    D.batch, D.start = t['batch'], t['start']
    c = fixed(t['context'], 'the context', ('admission', 'admission_map', 'build', 'descriptors', 'export',
                                            'program', 'schedule', 'scope'))
    for k in ('admission', 'admission_map', 'build', 'export', 'program', 'scope'):
        need(isstr(c[k]), 'context.%s is no string' % k)
    ds = fixed(c['descriptors'], 'the descriptors', ('canonical', 'hash', 'profile'))
    for k in ds: need(isstr(ds[k]), 'descriptors.%s is no string' % k)
    need(ds['profile'] in ('a3a-pair', 'a3b-pair'), 'the profile is no name of this edition')
    need(c['export'] == 'b', 'the export is not b'); need(c['scope'] == 'serial-root', 'the scope is not serial-root')
    D.context, D.profile = c, ds['profile']; D.descriptors = ds
    # pool
    need(isinstance(t['pool'], Obj), 'the pool is no object')
    P = D.pool = {}
    for l, e in t['pool']:
        if isnat(e): P[l] = ('n', e); continue
        need(islist(e) and e and isstr(e[0]), 'pool entry %s has no known form' % l)
        if e[0] == 'natural':
            need(len(e) == 3 and isnat(e[1]) and isstr(e[2]), 'pool entry %s: form of a binary natural' % l)
            need(e[1] >= 1, 'a binary natural has no digit'); need(len(e[2]) == e[1], 'width and digits differ')
            need(set(e[2]) <= {'0', '1'}, 'a binary digit is neither 0 nor 1')
            need(e[1] == 1 or e[2][-1] == '1', 'the high digit is zero')
            P[l] = ('n', int(e[2][::-1], 2))
        elif e[0] == 'tuple':
            need(len(e) == 2 and islist(e[1]) and all(map(isstr, e[1])), 'pool entry %s: form of a tuple' % l)
            P[l] = ('t', tuple(e[1]))
        elif e[0] == 'case':
            need(len(e) == 5 and isstr(e[1]) and isnat(e[2]) and isnat(e[3]) and isstr(e[4]), 'pool entry %s: form of a case' % l)
            P[l] = ('c', e[1], e[2], e[3], e[4])
        else: raise Bad('pool entry %s has no known form' % l)
    kids = lambda e: e[1] if e[0] == 't' else (e[4],) if e[0] == 'c' else ()
    D.kids = kids
    for l, e in P.items():
        for k in kids(e): need(k in P, 'pool entry %s names no entry %s' % (l, k))
    key, state = {}, {}
    def content(l):                              # iterative descent for the cycle and content test
        stack = [(l, 0)]
        while stack:
            x, i = stack.pop(); ks = kids(P[x])
            if i == 0:
                if state.get(x) == 2: continue
                state[x] = 1
            if i < len(ks):
                stack.append((x, i + 1)); y = ks[i]
                need(state.get(y) != 1, 'the pool has a cycle')
                if state.get(y) != 2: stack.append((y, 0))
            else: state[x] = 2
    for l in P: content(l)
    byc = {}
    def cid(l):
        if l in key: return key[l]
        e = P[l]
        k = e if e[0] == 'n' else ('t', tuple(cid(x) for x in e[1])) if e[0] == 't' else ('c', e[1], e[2], e[3], cid(e[4]))
        key[l] = byc.setdefault(k, len(byc)); return key[l]
    for l in P:
        before = len(byc); cid(l)
    seen = {}
    for l in P:
        need(key[l] not in seen, 'pool entries %s and %s hold one value' % (seen.get(key[l]), l)); seen[key[l]] = l
    # admissions, offered, grant, declarations, builtin_pool, selection
    need(isinstance(t['admissions'], Obj), 'admissions is no object')
    D.adm = dict(t['admissions'])
    for h, l in D.adm.items(): need(isstr(l) and l in P, 'handle %s maps to no entry' % h)
    need(islist(t['offered']) and all(map(isstr, t['offered'])), 'offered is no list of handles')
    need(len(t['offered']) == 1, 'not one offered handle'); D.offered = t['offered']
    D.grant = fixed(t['grant'], 'the grant', (), ('W', 'C'))
    for k in D.grant: need(isnat(D.grant[k]), 'grant %s is no natural' % k)
    dc = t['declarations']
    if isinstance(dc, Obj): dc = [list(p) for p in dc]
    need(islist(dc), 'declarations are neither object nor list')
    for p in dc:
        need(islist(p) and len(p) == 2 and isstr(p[0]) and isnat(p[1]), 'a declaration is no pair of name and count')
        need(not set(p[0]) & MARKS, 'choice name %s holds a mark of the printed form' % p[0])
    D.decl = dc
    need(islist(t['builtin_pool']) and all(isstr(l) and l in P for l in t['builtin_pool']), 'builtin_pool names no entry')
    D.bpool = t['builtin_pool']
    def triple(s, what):
        need(islist(s) and len(s) == 3 and isstr(s[0]) and isstr(s[1]) and isnat(s[2]), what + ' is no triple of two strings and a natural')
    triple(t['selection'], 'the selection'); D.sel = t['selection']
    # program
    p = fixed(t['program'], 'the program', ('entry', 'definitions'))
    need(isstr(p['entry']) and isinstance(p['definitions'], Obj), 'entry or definitions have a wrong form')
    D.entry = p['entry']; D.defs = {}
    name = lambda s, w: (need(s != '', w + ' is empty'), need('.' not in s, w + ' holds a dot'))
    for f, o in p['definitions']:
        name(f, 'a definition key')
        o = fixed(o, 'definition ' + f, ('parameters', 'sites'), ('root', 'rules'))
        need(('root' in o) != ('rules' in o), 'definition %s has not exactly one of root and rules' % f)
        need(islist(o['parameters']) and all(map(isstr, o['parameters'])), 'the parameters are no list of names')
        for x in o['parameters']: name(x, 'a parameter'); need(x != 'entry', 'a parameter is named entry')
        need(len(set(o['parameters'])) == len(o['parameters']), 'two parameters have one name')
        need(isinstance(o['sites'], Obj), 'sites is no object')
        d = Doc(); d.params, d.sites, d.root, d.rules = o['parameters'], {}, o.get('root'), None
        for s, nd in o['sites']:
            name(s, 'a site key'); need(s != 'entry', 'a site is named entry')
            need(s not in d.params, 'a parameter has the name of a site'); d.sites[s] = node(nd)
        if 'root' in o: need(isstr(d.root), 'the root is no name')
        else:
            need(islist(o['rules']), 'rules is no list'); d.rules = []
            for r in o['rules']:
                r = fixed(r, 'a rule', ('patterns', 'body'))
                need(islist(r['patterns']) and isstr(r['body']), 'a rule has a wrong form')
                d.rules.append(([pattern(q) for q in r['patterns']], r['body']))
        D.defs[f] = d
    need(D.entry in D.defs, 'the entry is no definition')
    e = D.defs[D.entry]; need(e.rules is None, 'the entry has rules'); need(len(e.params) == 1, 'the entry has not one parameter')
    for f, d in D.defs.items():
        used = set()
        def walk(s, scope):
            need(s in d.sites, 'site %s.%s is not written' % (f, s)); need(s not in used, 'site %s.%s has two parents' % (f, s))
            used.add(s); nd = d.sites[s]; k = nd[0]
            if k == 'local':
                hit = [b for b in scope if bname(f, b) == nd[1]]
                need(len(hit) > 0, 'local %s.%s: no binder %s in scope' % (f, s, nd[1])); need(len(hit) < 2, 'local %s.%s: two binders in scope' % (f, s))
                d.res[s] = hit[0]
            elif k == 'literal': need(nd[1] in P, 'literal %s.%s names no pool entry' % (f, s))
            elif k == 'let': walk(nd[1], scope); walk(nd[2], scope + [('let', s)])
            elif k == 'call':
                need(nd[1] in D.defs, 'call %s.%s names no definition' % (f, s)); need(len(nd[2]) >= 1, 'a call has no argument')
                need(len(nd[2]) == len(D.defs[nd[1]].params), 'call %s.%s has a wrong number of arguments' % (f, s))
                for a in nd[2]: walk(a, scope)
            elif k == 'tuple':
                for a in nd[1]: walk(a, scope)
            elif k == 'case': walk(nd[3], scope)
            elif k == 'case_of':
                walk(nd[1], scope)
                for i, (j, bd) in enumerate(nd[3]): walk(bd, scope + [('arm', s, i)])
                if nd[4] is not None: walk(nd[4], scope)
            elif k == 'prim':
                walk(nd[2][0], scope)
                if nd[2][1] != nd[2][0]: walk(nd[2][1], scope)
            elif k == 'length': walk(nd[1], scope)
            elif k == 'get': walk(nd[1], scope); walk(nd[2], scope)
        d.res = {}
        if d.rules is None: walk(d.root, [('par', x) for x in d.params])
        else:
            for i, (ps, body) in enumerate(d.rules):
                vs = []
                for q in ps:
                    while q[0] == 'con' and q[3]: q = q[3][0]
                    if q[0] == 'var' and ('var', i, q[1]) not in vs: vs.append(('var', i, q[1]))
                walk(body, vs)
        need(used == set(d.sites), 'definition %s has a site on no path' % f)
    # schedule
    s = c['schedule']; D.sched = None
    if isstr(s): need(s == 'no-external-interruption', 'unknown schedule')
    else:
        s = fixed(s, 'the schedule', ('selection', 'after', 'cause')); triple(s['selection'], 'the target of the stop')
        need(isstr(s['cause']), 'the cause is no string'); need(s['after'] in ('before-quote', 'hold', 'commit'), 'unknown boundary')
        need(s['selection'][2] >= 1, 'the stop names visit zero')
        need(target(D, s['selection']) == 'priced', 'the stop names no priced site'); D.sched = s
    walks(D)
    return D
def bname(f, b):
    return {'par': lambda: f + '.' + b[1], 'let': lambda: f + '.' + b[1], 'arm': lambda: '%s.%s.b%d' % (f, b[1], b[2]),
            'var': lambda: '%s.r%d.%s' % (f, b[1], b[2])}[b[0]]()
def node(x):
    need(islist(x) and x and isstr(x[0]), 'a site has no known form'); k, a = x[0], x[1:]
    L = lambda y: islist(y) and all(map(isstr, y))
    ok = {'local': lambda: len(a) == 1 and isstr(a[0]), 'literal': lambda: len(a) == 1 and isstr(a[0]),
          'let': lambda: len(a) == 2 and L(a), 'call': lambda: len(a) == 2 and isstr(a[0]) and L(a[1]),
          'tuple': lambda: len(a) == 1 and L(a[0]), 'case': lambda: len(a) == 3 and isstr(a[0]) and isnat(a[1]) and isstr(a[2]),
          'case_of': lambda: len(a) == 4 and isstr(a[0]) and isstr(a[1]) and islist(a[2]) and all(islist(b) and len(b) == 2 and isnat(b[0]) and isstr(b[1]) for b in a[2]) and (a[3] is None or isstr(a[3])),
          'prim': lambda: len(a) == 2 and a[0] in ('add', 'sub', 'compare') and L(a[1]) and len(a[1]) == 2,
          'length': lambda: len(a) == 1 and isstr(a[0]), 'get': lambda: len(a) == 2 and L(a)}
    need(k in ok, 'a site has the unknown form %s' % k); need(ok[k](), 'a site of form %s has wrong parts' % k)
    return x
def pattern(q):
    need(islist(q) and q, 'a pattern has no known form')
    if q[0] == 'var':
        need(len(q) == 2 and isstr(q[1]), 'a variable pattern has a wrong form'); need(q[1] != '', 'a pattern variable is empty')
        need('.' not in q[1], 'a pattern variable holds a dot'); return q
    need(q[0] == 'con' and len(q) == 4 and isstr(q[1]) and isnat(q[2]) and islist(q[3]) and len(q[3]) <= 1, 'a pattern has a wrong form')
    for y in q[3]: pattern(y)
    return q
def target(D, s):
    f, o = s[0], s[1]
    if f not in D.defs: return 'unknown'
    if o == 'entry': return 'priced' if f == D.entry else 'structural'
    if o not in D.defs[f].sites: return 'unknown'
    return 'structural' if D.defs[f].sites[o][0] in ('let', 'case_of') else 'priced'

# ------------------------------------------------------------------ 3 walks and grounds (E3-d, contract 34-38)
LIMIT = 100000
def walks(D):
    """Bounds of the three walks. A breach is a document error."""
    size = {}
    def sz(l):
        if l not in size: size[l] = 1 + sum(sz(k) for k in D.kids(D.pool[l]))
        return size[l]
    n = sum(sz(D.adm[h]) for h in D.offered if h in D.adm)
    n += sum(sz(nd[1]) for d in D.defs.values() for nd in d.sites.values() if nd[0] == 'literal')
    need(n <= LIMIT, 'the walk of offered and literal roots passes 100000 visits')
    fresh = set(); st = list(D.bpool)
    while st:
        l = st.pop()
        if l not in fresh: fresh.add(l); st += D.kids(D.pool[l])
    need(len(fresh) <= LIMIT, 'the walk of reserved roots passes 100000 labels')
    D.resolve = resolver(D); g = {}
    def gr(l):
        if l not in g: g[l] = len(casefaults(D, l)) + sum(gr(k) for k in D.kids(D.pool[l]))
        return g[l]
    D.rg = sum(gr(l) for l in D.bpool)
    need(D.rg <= LIMIT, 'the reserved roots have more than 100000 grounds')
def resolver(D):
    """name -> count, 'missing' or 'ambiguous'"""
    cnt = {}
    for n, c in [(k, v) for k, v in BUILTIN.items()] + [tuple(p) for p in D.decl]: cnt.setdefault(n, []).append(c)
    return lambda n: 'missing' if n not in cnt else cnt[n][0] if len(cnt[n]) == 1 else 'ambiguous'
def casefaults(D, l):
    e = D.pool[l]; out = []
    if e[0] != 'c': return out
    r = D.resolve(e[1])
    if r == 'missing' or (r != 'ambiguous' and r != e[2]): out.append('choice-descriptor-outside-program')
    if e[3] >= e[2]: out.append('root-case-number-out-of-range')
    return out
def grounds(D, observer):
    """list of (category, cause, locus, extras). Long lists are cut only in number of paths (<= 300000)."""
    G = []; add = lambda *a: G.append(a)
    if 'W' not in D.grant or 'C' not in D.grant:
        add('configuration', 'missing-required-grant', {'kind': 'export', 'export': D.context['export']}, {})
    if observer == 'linked-exact':
        loc = {'kind': 'selection', 'selection': D.sel}
        if D.sel[2] == 0: add('configuration', 'visit-zero', loc, {})
        t = target(D, D.sel)
        if t == 'unknown': add('configuration', 'unknown-occurrence', loc, {})
        if t == 'structural': add('admission', 'structural-selection', loc, {})
    if D.offered[0] not in D.adm:
        add('admission', 'unadmitted-handle', {'kind': 'handle', 'admission_map': D.context['admission_map'], 'offered': D.offered}, {})
    seen = set()
    for i, (n, _) in enumerate(D.decl):
        loc = {'kind': 'declaration', 'declaration_position': i}
        if n in BUILTIN: add('admission', 'built-in-choice-redeclared', loc, {'choice': n})
        if n in seen: add('admission', 'duplicate-choice-declaration', loc, {'choice': n})
        seen.add(n)
    def root(l, loc):
        st = [[l]]
        while st:
            p = st.pop(); e = D.pool[p[-1]]
            for cause in casefaults(D, p[-1]):
                add('admission', cause, loc, {'alternative': e[3], 'catalogue_reference': p[-1], 'choice': e[1], 'count': e[2], 'path': p})
            for k in reversed(D.kids(e)): st.append(p + [k])
    for h in D.offered:
        if h in D.adm: root(D.adm[h], {'kind': 'input', 'handle': h, 'reference': D.adm[h]})
    for f, d in D.defs.items():
        for s, nd in d.sites.items():
            if nd[0] == 'literal': root(nd[1], {'kind': 'literal', 'definition': f, 'occurrence': s, 'reference': nd[1], 'site': f + '.' + s})
    for l in D.bpool: root(l, {'kind': 'builtin', 'reference': l})
    for f, d in D.defs.items():
        for s, nd in d.sites.items():
            occ = {'kind': 'occurrence', 'definition': f, 'occurrence': s}
            if nd[0] == 'case':
                r = D.resolve(nd[1]); con = {'kind': 'constructor', 'definition': f, 'occurrence': s}
                if r == 'missing': add('admission', 'undeclared-choice', con, {'choice': nd[1], 'alternative': nd[2]})
                elif r != 'ambiguous' and nd[2] >= r: add('admission', 'case-number-out-of-range', con, {'choice': nd[1], 'alternative': nd[2], 'count': r})
            if nd[0] == 'case_of':
                if D.profile == 'a3a-pair': add('profile', 'missing-operation-row', occ, {'operation': 'analysis', 'profile': D.profile})
                r = D.resolve(nd[2]); known = isinstance(r, int); num = set()
                if r == 'missing': add('admission', 'undeclared-analysis-choice', occ, {'choice': nd[2]})
                for i, (j, _) in enumerate(nd[3]):
                    x = {'choice': nd[2], 'position': i, 'alternative': j}
                    if known: x['count'] = r
                    if j in num: add('admission', 'duplicate-branch-number', occ, x)
                    num.add(j)
                    if known and j >= r: add('admission', 'branch-number-out-of-range', occ, x)
                if known and nd[4] is None and len([j for j in num if j < r]) < r: add('admission', 'incomplete-case-coverage', occ, {})
        if d.rules is None: continue
        if D.profile == 'a3a-pair': add('profile', 'missing-operation-row', {'kind': 'definition', 'definition': f}, {'operation': 'rule-selection', 'profile': D.profile})
        if not d.rules: add('admission', 'empty-rule-definition', {'kind': 'definition', 'definition': f}, {})
        for i, (ps, _) in enumerate(d.rules):
            hd = {'kind': 'rule-head', 'definition': f, 'rule': i}; vs = set()
            if len(ps) != len(d.params): add('admission', 'rule-head-arity', hd, {'expected': len(d.params), 'observed': len(ps)})
            for pos, q in enumerate(ps, 1):
                dep = 0
                while True:
                    loc = dict(hd, parameter_position=pos, payload_depth=dep)
                    if q[0] == 'var':
                        if q[1] in vs: add('admission', 'duplicate-pattern-variable', loc, {'variable': q[1]})
                        vs.add(q[1]); break
                    r = D.resolve(q[1])
                    if r == 'missing': add('admission', 'undeclared-pattern-choice', loc, {'choice': q[1]})
                    elif r != 'ambiguous' and q[2] >= r: add('admission', 'pattern-alternative-out-of-range', loc, {'choice': q[1], 'alternative': q[2], 'count': r})
                    if not q[3]: break
                    q = q[3][0]; dep += 1
    return G

# ------------------------------------------------------------------ 4 screen (B14)
def allvar(ps): return all(q[0] == 'var' for q in ps)
def screen(D):
    todo, done = [D.entry], set()
    while todo:
        f = todo.pop()
        if f in done: continue
        done.add(f); d = D.defs[f]
        roots = [d.root] if d.rules is None else []
        for ps, b in d.rules or []:
            roots.append(b)
            if allvar(ps): break
        def peel(s):
            while d.sites[s][0] == 'let': s = d.sites[s][2]
            return d.sites[s][0] == 'case_of'
        while roots:
            nd = d.sites[roots.pop()]; k = nd[0]
            ops = nd[2] if k == 'prim' else nd[1:] if k in ('length', 'get') else []
            for o in ops:
                if peel(o): raise Bad('an operand of a primitive ends in an analysis')
            roots += list(ops) if ops else {'let': lambda: nd[1:], 'call': lambda: nd[2], 'tuple': lambda: nd[1], 'case': lambda: [nd[3]],
                'case_of': lambda: [nd[1]] + [b for _, b in nd[3]] + ([nd[4]] if nd[4] is not None else [])}.get(k, lambda: [])()
            if k == 'call': todo.append(nd[1])

# ------------------------------------------------------------------ 5 machine
class End(Exception): pass
class Val:                       # an obtained value
    __slots__ = ('ref', 'v', 'paid', 'origin', 'bare')
    def __init__(s, ref, v, paid=None, origin=None, bare=False): s.ref, s.v, s.paid, s.origin, s.bare = ref, v, paid, origin, bare
# contents: ('n',x) ('t',(Val...)) ('c',name,count,j,Val)   (Val without origin)
def h(x): return bits(x.v[1]) if x.v[0] == 'n' else 1
def text(x):
    v = x.v
    if v[0] == 'n': return str(v[1])
    if v[0] == 't': return '\u27e8' + ','.join(text(y) for y in v[1]) + '\u27e9'
    return '%s.%d(%s)' % (v[1], v[3], text(v[4]))
def shown(x): return x.v[1] if x.v[0] == 'n' else text(x)
def accesses(x, out):            # E3-e: the projection's accesses follow the text
    if x.v[0] == 'n': out.append(('natural-payload', x, None)); return out
    out.append(('construction-header', x, None))
    for i, y in enumerate(x.v[1] if x.v[0] == 't' else [x.v[4]]): out.append(('construction-slot', x, i, y)); accesses(y, out)
    return out
class Machine:
    def __init__(M, D, observer):
        M.D, M.observer = D, observer
        M.W, M.C = D.grant['W'], D.grant['C']; M.n = 0; M.paid = [0, 0]; M.act = 0; M.formed = 0
        M.visits, M.avisits = {}, {}; M.lines = []; M.sample = None; M.open = []; M.frames = []; M.end = None; M.last = None
        M.install()
    # names -------------------------------------------------------- A07, E3-c, owner's decision
    def install(M):
        D = M.D; M.vals = {}
        rooted = set(); st = [D.adm[D.offered[0]]] + [nd[1] for d in D.defs.values() for nd in d.sites.values() if nd[0] == 'literal'] + list(D.bpool)
        while st:
            l = st.pop()
            if l not in rooted: rooted.add(l); st += D.kids(D.pool[l])
        def val(l):
            if l in M.vals: return M.vals[l]
            e = D.pool[l]
            v = e if e[0] == 'n' else ('t', tuple(val(k) for k in e[1])) if e[0] == 't' else ('c', e[1], e[2], e[3], val(e[4]))
            M.vals[l] = Val(['canonical', 'natural-zero'] if e == ('n', 0) else l, v); return M.vals[l]
        M.czero = any(e == ('n', 0) for e in D.pool.values())
        M.empty = M.none = None
        for l in rooted:
            if D.pool[l] == ('t', ()): M.empty = val(l)
        if M.empty is None: M.empty = Val(['builtin', 'empty-tuple'], ('t', ()))
        for l in rooted:
            e = D.pool[l]
            if e[:4] == ('c', 'option', 2, 0) and D.pool[e[4]] == ('t', ()): M.none = val(l)
        if M.none is None: M.none = Val(['builtin', 'none'], ('c', 'option', 2, 0, M.empty))
        M.lit = val
    def form(M, v): M.formed += 1; return Val(['formed', M.formed], v)
    # one priced event --------------------------------------------- E3-b, A09, A12, B08
    def event(M, f, occ, act, kind, quote, effect, natural=None, pair=False, info=None, post=None):
        """quote() -> (w,c) after the before-quote boundary; natural=(sizes, measure) for add and sub;
        effect() builds the result under full hold. Gives the paid event."""
        D = M.D; site = f + '.' + occ; vis = M.visits[site] = M.visits.get(site, 0) + 1
        F = {'line': 'event', 'kind': kind, 'definition': f, 'occurrence': occ, 'site': site, 'visit': vis, 'activation': act,
             'committed_prefix': M.n, 'committed_pair': list(M.paid), 'available_before': [M.W, M.C], 'frames': M.snap(),
             'last_commit': M.last, 'info': info() if info else {}}
        hook = D.sched['after'] if D.sched and D.sched['selection'] == [f, occ, vis] else None
        def stop(ph, **k):
            s = {'phase': ph, 'site': site, 'definition': f, 'occurrence': occ, 'visit': vis, 'committed_prefix': M.n, 'committed_pair': list(M.paid)}; s.update(k); return s
        if hook == 'before-quote':
            F.update(fragments=[], requested=None, stop=stop('HostStop', after=hook, cause=D.sched['cause'], outstanding_at_stop=[0, 0]), debit=[0, 0], available_after=[M.W, M.C])
            M.lines.append(F); M.finish('interruption', D.sched['cause'], F)
        w, c = quote(); fr = [['Quote', [w, None if natural else c]]]; F['fragments'] = fr
        def refuse(phase, req, defi, axis):
            F.update(requested=req, deficits=defi, debit=[0, 0], available_after=[M.W, M.C], axis=axis, stop=stop(phase, axis=axis, deficits=defi, requested=req))
            M.lines.append(F)
            if kind == 'call' and D.defs[info_target(D, f, occ)].rules is not None: M.unreached(F)
            M.finish('cut', axis, F)
        if natural:
            sizes, measure = natural
            if w > M.W:
                ds = sorted({max(0, s - M.C) for s in sizes}); F['sizes'] = [min(sizes), max(sizes)]; F['deficit_sizes'] = ds
                fr.append(['WorkCheck', False])
                refuse('WorkCheck', [w, sizes[0] if len(sizes) == 1 else None], [w - M.W, ds[0] if len(ds) == 1 else None], 'work')
            fr += [['WorkCheck', True], ['WorkHold', [w, 0]]]; c = measure(); F['requested'] = [w, c]; fr.append(['SizePass', c])
            if c > M.C:
                fr += [['ConstructionCheck', [0, c - M.C]], ['Release', [w, 0]]]
                refuse('ConstructionCheck', [w, c], [0, c - M.C], 'construction')
            fr.append(['FullHold', [w, c], 'replaces'])
        else:
            nm = 'PairCheck' if pair else 'WorkCheck'; ok = w <= M.W and c <= M.C; fr.append([nm, ok])
            if not ok: refuse(nm, [w, c], [max(0, w - M.W), max(0, c - M.C)], 'work' if w > M.W else 'construction')
            fr.append(['FullHold', [w, c]])
        F['requested'] = [w, c]
        if hook == 'hold':
            fr += [['HostStop'], ['Release', [w, c]]]
            F.update(debit=[0, 0], available_after=[M.W, M.C], stop=stop('HostStop', after=hook, cause=D.sched['cause'], scheduled_stage='after_full_hold', outstanding_at_stop=[w, c]))
            M.lines.append(F); M.finish('interruption', D.sched['cause'], F)
        r = effect(F); M.W -= w; M.C -= c; M.n += 1; M.paid[0] += w; M.paid[1] += c
        fr += [['Stage'], ['Commit']]
        ev = {'definition': f, 'occurrence': occ, 'site': site, 'visit': vis, 'activation': act, 'ordinal': M.n}
        F.update(debit=[w, c], available_after=[M.W, M.C], commit=M.n, result=r.ref if r else None)
        M.last = {'ordinal': M.n, 'debit': [w, c]}
        if D.sel == [f, occ, vis]: M.sample = ([w, c], [M.W, M.C])
        if hook == 'commit':
            F['stop'] = stop('HostStop', after=hook, cause=D.sched['cause'], scheduled_stage='after_commit', outstanding_at_stop=[0, 0])
        if post: post(F, ev)
        M.lines.append(F)
        if hook == 'commit': M.finish('interruption', D.sched['cause'], F)
        return Val(r.ref, r.v, ev) if r else ev
    def snap(M):
        return [{'stack': x['stack'], 'site': x['site'], 'activation': x['activation'], 'position': x['position'], 'child': x['child'],
                 'done': [M.child(y) for y in x['done']]} for x in M.frames]
    def child(M, y): return {'reference': y.ref, 'paid': y.paid, 'origin': y.origin, 'bare': y.bare, 'h': h(y)}
    def finish(M, how, what, F):
        for s in reversed(M.open):
            M.lines.append(dict(s, line='structure', transition='analysis-subject-cut', available=[M.W, M.C], committed_prefix=M.n, stop=F['stop']))
        M.end = (how, what); raise End()
    def operands(M, stack, f, s, act, env, kids):
        fr = {'stack': stack, 'site': f + '.' + s, 'activation': act, 'position': 0, 'child': None, 'done': []}; M.frames.append(fr)
        for i, k in enumerate(kids): fr['position'], fr['child'] = i, k; fr['done'].append(M.ev(f, k, act, env))
        M.frames.pop(); return fr['done']
    def line(M, tr, f, s, act, **k):
        M.lines.append(dict({'line': 'structure', 'transition': tr, 'available': [M.W, M.C], 'committed_prefix': M.n, 'activation': act,
                             'definition': f, 'occurrence': s, 'site': f + '.' + s}, **k))
    # expressions --------------------------------------------------
    def ev(M, f, s, act, env):
        D = M.D; d = D.defs[f]; nd = d.sites[s]; k = nd[0]; E = lambda *a, **q: M.event(f, s, act, *a, **q)
        if k == 'local':
            b = env[d.res[s]]
            return E('local', lambda: (1, 0), lambda F: b['val'], info=lambda: {'binder': bname(f, d.res[s]), 'bound': {q: b[q] for q in b if q != 'val'}, 'reference': b['val'].ref})
        if k == 'literal': return E('literal', lambda: (1, 0), lambda F: M.lit(nd[1]), info=lambda: {'reference': M.lit(nd[1]).ref})
        if k == 'let':
            x = M.ev(f, nd[1], act, env); y = {'initializer_origin': x.origin} if x.bare else {'initializer_paid_event': x.paid}
            M.line('let-extension', f, s, act, binder=f + '.' + s, bound_at_prefix=M.n, let_site=f + '.' + s, reference=x.ref, **y)
            return M.ev(f, nd[2], act, dict(env, **{}) | {('let', s): {'val': x, 'bound_at_prefix': M.n}})
        if k == 'tuple':
            xs = M.operands('formation', f, s, act, env, nd[1])
            return E('tuple', lambda: (sum(map(h, xs)) + len(xs) + 1, len(xs) + 1), lambda F: M.form(('t', tuple(xs))), pair=True, info=lambda: {'fields': [M.child(x) for x in xs]})
        if k == 'case':
            x, = M.operands('formation', f, s, act, env, [nd[3]])
            return E('case', lambda: (h(x) + 2, 2), lambda F: M.form(('c', nd[1], D.resolve(nd[1]), nd[2], x)), pair=True, info=lambda: {'choice': nd[1], 'alternative': nd[2], 'payload': M.child(x)})
        if k == 'prim': return M.prim(f, s, act, env, nd, E)
        if k == 'length':
            x, = M.operands('primitive', f, s, act, env, [nd[1]]); inf = lambda: {'operands': [M.child(x)]}
            if x.v[0] == 't': j = len(x.v[1]); return E('length', lambda: (1 + bits(j), bits(j)), lambda F: M.form(('n', j)), pair=True, info=inf)
            return E('length', lambda: (h(x) + 1, 0), lambda F: M.none, info=lambda: dict(inf(), wrong=True))
        if k == 'get':
            x, i = M.operands('primitive', f, s, act, env, nd[1:]); inf = lambda: {'operands': [M.child(x), M.child(i)]}
            if x.v[0] == 't' and i.v[0] == 'n':
                n = i.v[1]; q = len(x.v[1])
                return E('get', lambda: (2 + bits(n), 0), lambda F: x.v[1][n] if n < q else M.none, info=lambda: dict(inf(), inside=n < q))
            return E('get', lambda: (h(x) + h(i) + 1, 0), lambda F: M.none, info=lambda: dict(inf(), wrong=True))
        if k == 'case_of': return M.analysis(f, s, act, env, nd)
        if k == 'call': return M.call(f, s, act, env, nd, E)
    def prim(M, f, s, act, env, nd, E):
        op = nd[1]; x, y = M.operands('primitive', f, s, act, env, nd[2]); inf = lambda: {'operands': [M.child(x), M.child(y)]}
        if x.v[0] != 'n' or y.v[0] != 'n':
            return E(op, lambda: (h(x) + h(y) + 1, 0), lambda F: M.none, info=lambda: dict(inf(), wrong=True))
        p, q = x.v[1], y.v[1]; a, b = bits(p), bits(q); m = max(a, b); t = 4 * bits(2 * (a + b + 2))
        if op == 'compare':
            w = a + b + 3 + t + 1 + (2 * m if a == b else 0); o = 0 if p < q else 1 if p == q else 2
            scan = []
            if a == b:
                for i in range(m - 1, -1, -1):
                    scan.append(i)
                    if (p >> i & 1) != (q >> i & 1): break
            return E(op, lambda: (w, 2), lambda F: M.form(('c', 'order', 3, o, M.empty)), pair=True, info=lambda: dict(inf(), scan=scan, relation=['less', 'equal', 'greater'][o]))
        if op == 'add':
            r = p + q; w = a + b + (m + 1) + t + 2 * (m + 1); S = [a + 1] if a == b >= 2 else [m, m + 1]
        else:
            r = max(p - q, 0); w = a + b + a + t + 2 * (m + 1)
            S = [1] if a < b else list(range(1, max(1, a - 1) + 1)) if a == b else list(range(1, a + 1)) if a == b + 1 else [a - 1, a]
        assert bits(r) in S
        return E(op, lambda: (w, None), lambda F: M.form(('n', r)), natural=(S, lambda: bits(r)), info=inf)
    def analysis(M, f, s, act, env, nd):
        site = f + '.' + s; vis = M.avisits[site] = M.avisits.get(site, 0) + 1
        base = {'visit': vis, 'choice': [nd[2], M.D.resolve(nd[2])], 'subject_site': f + '.' + nd[1], 'subject_prefix_before': M.n}
        M.line('analysis-enter', f, s, act, **base)
        M.open.append(dict(base, activation=act, definition=f, occurrence=s, site=site)); x = M.ev(f, nd[1], act, env); M.open.pop()
        head = x.v[0] if x.v[0] != 'c' else ['c', x.v[1], x.v[2], x.v[3]]; same = x.v[0] == 'c' and x.v[1] == nd[2]
        k = dict(base, subject_reference=x.ref, subject=M.child(x), subject_header=head)
        if not same:
            org = {'kind': 'Q-CaseNone', 'site': site, 'visit': vis, 'activation': act}
            M.line('analysis-select', f, s, act, selection={'kind': 'Q-CaseNone', 'reference': M.none.ref}, slot=False, **k)
            return Val(M.none.ref, M.none.v, x.paid, org, True)
        for i, (j, body) in enumerate(nd[3]):
            if j == x.v[3]:
                pl = x.v[4]; bd = '%s.b%d' % (site, i)
                M.line('analysis-select', f, s, act, selection={'kind': 'branch', 'position': i, 'binding': {'binder': bd, 'reference': pl.ref}, 'body': f + '.' + body}, slot=True, **k)
                return M.ev(f, body, act, dict(env) | {('arm', s, i): {'val': pl, 'bound_at_prefix': M.n}})
        M.line('analysis-select', f, s, act, selection={'kind': 'else', 'body': f + '.' + nd[4]}, slot=False, **k)
        return M.ev(f, nd[4], act, env)
    def call(M, f, s, act, env, nd, E):
        g = nd[1]; d = M.D.defs[g]; xs = M.operands('argument', f, s, act, env, nd[2]); M.ready = xs; new = {}
        for x in xs: assert x.paid is not None                 # each position has an earlier paid event
        def effect(F): M.act += 1; new['a'] = M.act; F['callee_activation'] = M.act; return None
        ev = E('call', lambda: (1, 0), effect, info=lambda: {'target': g, 'arguments': [M.child(x) for x in xs]})
        a, n = new['a'], M.n
        if d.rules is None:
            r = M.ev(g, d.root, a, {('par', p): {'val': x, 'bound_by_commit': n} for p, x in zip(d.params, xs)})
        else: r = M.ev(g, *M.match(f, s, act, g, d, xs, a, n, ev))
        return Val(r.ref, r.v, ev, r.origin if r.bare else None, r.bare)
    def unreached(M, F):
        f, s = F['definition'], F['occurrence']; g = info_target(M.D, f, s)
        M.line('rule-selection', f, s, F['activation'], visit=F['visit'], target=g, phase='WorkCheck', ready_arguments=[M.child(x) for x in M.ready], selection='unreached')
    def match(M, f, s, act, g, d, xs, a, n, ev):
        rejected = []; k = dict(visit=ev['visit'], target=g, phase='RuleSelection', ready_arguments=[M.child(x) for x in xs], callee_activation=a, call_commit_ordinal=n)
        for i, (ps, body) in enumerate(d.rules):
            acc, binds, fail = [], [], None
            for pos, (q, x) in enumerate(zip(ps, xs), 1):
                v, dep = x, 0
                while fail is None:
                    if q[0] == 'var': binds.append({'binder': '%s.r%d.%s' % (g, i, q[1]), 'key': ('var', i, q[1]), 'val': v, 'position': pos, 'depth': dep, 'argument': x}); break
                    acc.append(['header', pos, dep, v.ref])
                    if v.v[0] != 'c': fail = {'reason': 'non-case', 'payload_depth': dep, 'position': pos}; break
                    if (v.v[1], v.v[3]) != (q[1], q[2]): fail = {'reason': 'different-tag', 'payload_depth': dep, 'position': pos, 'expected': [q[1], q[2]], 'observed': [v.v[1], v.v[3]]}; break
                    acc.append(['slot', pos, dep, v.ref, v.v[4].ref]); v = v.v[4]; dep += 1
                    if not q[3]:
                        acc.append(['header', pos, dep, v.ref])
                        if v.v != ('t', ()): fail = {'reason': 'non-empty-payload', 'payload_depth': dep, 'position': pos}
                        break
                    q = q[3][0]
                if fail: break
            pub = [{'binder': b['binder'], 'reference': b['val'].ref, 'position': b['position'], 'depth': b['depth'], 'argument': M.child(b['argument'])} for b in binds]
            if fail: rejected.append({'rule': i, 'failing_position': fail['position'], 'accesses': acc, 'discarded_bindings': pub, 'failure': {q: fail[q] for q in fail if q != 'position'}}); continue
            M.line('rule-selection', f, s, act, selection='matched', rejected=rejected, selected={'rule': i, 'body': g + '.' + body, 'accesses': acc, 'substitution': pub}, **k)
            return body, a, {b['key']: {'val': b['val'], 'bound_at_prefix': M.n} for b in binds}
        M.line('rule-selection', f, s, act, selection='unmatched', rejected=rejected, failure={'definition': g, 'argument_references': [x.ref for x in xs], 'held': []}, **k)
        M.end = ('failure', (g, xs)); raise End()
    def go(M):
        D = M.D; x = M.lit(D.adm[D.offered[0]]); f = D.entry; p = D.defs[f].params[0]
        try:
            def effect(F): M.act = 1; F['callee_activation'] = 1; return None
            M.event(f, 'entry', None, 'entry', lambda: (1, 0), effect, info=lambda: {'reference': x.ref, 'binder': f + '.' + p})
            M.end = ('return', M.ev(f, D.defs[f].root, 1, {('par', p): {'val': x, 'bound_by_commit': 1}}))
        except End: pass
        return M
def info_target(D, f, s): return D.defs[f].sites[s][1]
def manifest(D):
    cov = {f: 'all-variable-head' if any(allvar(ps) for ps, _ in d.rules) else 'coverage-unestablished' for f, d in D.defs.items() if d.rules is not None}
    return {'head_coverage': cov, 'possible_effects': ['unmatched-call'] if 'coverage-unestablished' in cov.values() else []}

# ------------------------------------------------------------------ 6 answers
def dump(o): return json.dumps(sortkeys(o), ensure_ascii=False, separators=(',', ':')) + '\n'
def sortkeys(o):
    if isinstance(o, dict): return {k: sortkeys(o[k]) for k in sorted(o, key=lambda s: s.encode())}
    if isinstance(o, (list, tuple)): return [sortkeys(x) for x in o]
    return o
def projection(M):
    how, w = M.end; acc = []; p = {'public_actions': [], 'later_readable_state': {}}
    if how == 'return': p['result'] = shown(w); acc = [[a[0], a[1].ref] + ([a[2], a[3].ref] if a[2] is not None else []) for a in accesses(w, [])]
    if how == 'cut': p['stop'] = {'axis': w}
    if how == 'interruption': p['stop'] = {'cause': w}
    if how == 'failure':
        p['failure'] = {'held': [], 'payload': {'definition': w[0], 'arguments': [shown(x) for x in w[1]]}}
        acc = [[a[0], a[1].ref] + ([a[2], a[3].ref] if a[2] is not None else []) + [{'failure_argument': i}] for i, x in enumerate(w[1], 1) for a in accesses(x, [])]
    if M.observer == 'linked-exact':
        s = M.sample or ([0, 0], [M.W, M.C]); p['selected_debit'], p['available'] = s
    return p, acc
def start_context(M):
    D = M.D; c = dict(D.context); c['descriptors'] = D.descriptors
    if D.sched: c['schedule'] = D.sched
    c.update(offered=D.offered, selection=D.sel, entry=D.entry, grant=D.grant, admitted_input=M.lit(D.adm[D.offered[0]]).ref,
             choices=dict(BUILTIN, **{n: k for n, k in D.decl}))
    if M.czero: c['canonical_zero'] = ['canonical', 'natural-zero']
    if D.profile == 'a3b-pair': c['meaning_manifest'] = manifest(D)
    return c
def answer(raw, observer):
    try: v = read(raw)
    except Refuse as e: return {'ending': 'refusal', 'exit': 2, 'stage': 'reader', 'byte': e.byte, 'reason': e.why}, None
    try: D = check(v)
    except Bad as e: return {'ending': 'refusal', 'exit': 2, 'stage': 'document', 'reason': str(e)}, None
    G = grounds(D, observer)
    if len(G) > 1: return {'ending': 'refusal', 'exit': 2, 'stage': 'grounds', 'count': len(G), 'reason': 'several grounds'}, None
    if G:
        cat, cause, loc, ex = G[0]
        rep = dict({'category': cat, 'cause': cause, 'detail': cause, 'phase': 'pre-entry', 'subject': {'kind': 'program', 'program': D.context['program']}, 'locus': loc}, **ex)
        return {'ending': 'report', 'exit': 0, 'cause': cause, 'line': dump({'batch': D.batch, 'start': D.start, 'observer': observer, 'kind': 'pre-entry', 'report': rep})}, None
    try: screen(D)
    except Bad as e: return {'ending': 'refusal', 'exit': 2, 'stage': 'screen', 'reason': str(e)}, None
    M = Machine(D, observer).go(); p, acc = projection(M)
    a = {'ending': {'interruption': 'stop'}.get(M.end[0], M.end[0]), 'exit': 0, 'lines': len(M.lines) + 1, 'projection': p, 'projection_accesses': acc,
         'start_context': start_context(M), 'facts': M.lines, 'commits': M.n, 'paid': M.paid, 'available': [M.W, M.C], 'formed': M.formed}
    return a, M
def main():
    a, _ = answer(open(sys.argv[1], 'rb').read(), sys.argv[2]); print(json.dumps(a, ensure_ascii=False))
if __name__ == '__main__':
    threading.stack_size(512 * 1024 * 1024); t = threading.Thread(target=main); t.start(); t.join()
