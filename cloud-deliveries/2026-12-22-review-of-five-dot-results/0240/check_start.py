"""Own document check (PROGRAM-INPUT.md, E3-a, E3-d) of a start, and flattening for meter.cpp.
usage: check_start.py START.json [--t T] [--out FILE] [--fault NAME]"""
import json, sys, argparse
ap = argparse.ArgumentParser(); ap.add_argument('start'); ap.add_argument('--t', type=int); ap.add_argument('--out'); ap.add_argument('--fault')
a = ap.parse_args()
raw = open(a.start, 'rb').read()
def nodup(ps):
    assert len({k for k, _ in ps}) == len(ps), 'repeated member'
    return dict(ps)
d = json.loads(raw, object_pairs_hook=nodup)
notes = []
if a.t is not None:                     # another offered size; pool gains the natural when absent
    if 'v%d' % a.t not in d['pool']: d['pool']['v%d' % a.t] = a.t
    d['admissions']['h0'] = 'v%d' % a.t
D = d['program']['definitions']
if a.fault == 'scope': D['xorrows']['sites'][D['xorrows']['root']][1] = D['mate']['root']
if a.fault == 'cover': next(s for s in D['flag']['sites'].values() if s[0] == 'case_of')[4] = None
if a.fault == 'b14':   # an analysis as an operand of compare
    S = D['flag']['sites']; r = D['flag']['root']; S[S[r][1]][2][0] = 'zz'; S['zz'] = ['case_of', 'zy', 'bit', [], 'zx']; S['zy'] = ['local', 'flag.u']; S['zx'] = ['literal', 'v0']
TOP = {'batch','start','context','pool','admissions','offered','grant','declarations','builtin_pool','program','selection'}
if a.fault == 'member': d['admission_mode'] = 'program-choice-roots'
errs = []
def need(c, m):
    if not c: errs.append(m)
need(set(d) == TOP, 'top members')
need(set(d['context']) == {'admission','admission_map','build','descriptors','export','program','schedule','scope'}, 'context members')
need(set(d['context']['descriptors']) == {'canonical','hash','profile'}, 'descriptor members')
need((d['context']['export'], d['context']['scope'], d['context']['schedule'], d['context']['descriptors']['profile']) == ('b','serial-root','no-external-interruption','a3b-pair'), 'context values')
need(set(d['grant']) <= {'W','C'}, 'grant'); need(len(d['offered']) == 1 and d['offered'][0] in d['admissions'], 'offer')
need(len(set(map(str, d['pool'].values()))) == len(d['pool']), 'pool content')
need(all(v in d['pool'] for v in d['admissions'].values()), 'admission')
need(raw.endswith(b'\n') and not raw[:-1].count(b'\n') and len(raw) <= 8000000, 'one final LF')
need(b'\\' not in raw, 'escape')
depth = m = 0
for c in raw.decode():
    if c in '[{': depth += 1; m = max(m, depth)
    if c in ']}': depth -= 1
need(m <= 64, 'open containers')
need(not set(d['declarations']) & {'option','order','truth'}, 'built-in redeclared')
need(not any(ch in n for n in d['declarations'] for ch in '.(),\u27e8\u27e9'), 'marks')
CH = {'option': 2, 'order': 3, 'truth': 2, **d['declarations']}
def kids(s):
    h = s[0]
    if h == 'case_of': return [s[1]] + [b for _, b in s[3]] + ([s[4]] if s[4] is not None else [])
    if h in ('local','literal'): return []
    if h in ('let','get'): return s[1:3]
    if h in ('call','prim'): return s[2]
    if h == 'tuple': return s[1]
    if h == 'case': return [s[3]]
    raise SystemExit('node ' + h)
di = {f: i for i, f in enumerate(D)}; pi = {p: i for i, p in enumerate(d['pool'])}; ci = {c: i for i, c in enumerate(sorted(CH))}
flat = []; allsites = 0
for f, df in D.items():
    S = df['sites']; P = df['parameters']; allsites += len(S)
    need(set(df) == {'parameters','sites','root'}, f + ' members')
    need(P and len(set(P)) == len(P) and not set(P) & set(S) and 'entry' not in P and 'entry' not in S, f + ' names')
    need(all(n and '.' not in n for n in [f, *P, *S]), f + ' dots')
    slot = {p: i for i, p in enumerate(P)}; seen = set(); order = list(S); num = {s: i for i, s in enumerate(order)}; row = {}
    def walk(s, env):
        need(s in S, f + ' missing ' + str(s)); need(s not in seen, f + ' shared ' + s)
        if s in seen or s not in S: return
        seen.add(s)
        x = S[s]; h = x[0]
        if h == 'local':
            need(x[1] in env, f'{f}.{s} scope {x[1]}'); row[s] = [0, env.get(x[1], 0)]
        elif h == 'literal':
            need(x[1] in pi, f'{f}.{s} literal'); row[s] = [1, pi.get(x[1], 0)]
        elif h == 'let':
            k = len(slot); slot[s] = k; walk(x[1], env); walk(x[2], {**env, f + '.' + s: k}); row[s] = [2, k, num[x[1]], num[x[2]]]
        elif h == 'case_of':
            walk(x[1], env); need(x[2] in CH, 'choice'); tags = [t for t, _ in x[3]]; n = CH.get(x[2], 0)
            need(len(set(tags)) == len(tags) and all(t < n for t in tags), 'branch numbers')
            need(x[4] is not None or len(tags) == n, f'{f}.{s} uncovered')
            r = [3, ci[x[2]], num[x[1]], len(tags)]
            for i, (t, b) in enumerate(x[3]):
                k = len(slot); slot[f'{s}.b{i}'] = k; walk(b, {**env, f'{f}.{s}.b{i}': k}); r += [t, k, num[b]]
            if x[4] is not None: walk(x[4], env)
            row[s] = r + [num[x[4]] if x[4] is not None else -1]
        else:
            for y in kids(x): walk(y, env)
            if h == 'call': need(x[1] in D and len(D[x[1]]['parameters']) == len(x[2]) > 0, 'arity'); row[s] = [4, di[x[1]], len(x[2])] + [num[y] for y in x[2]]
            if h == 'tuple': row[s] = [5, len(x[1])] + [num[y] for y in x[1]]
            if h == 'case': need(x[1] in CH and x[2] < CH[x[1]], 'constructor'); row[s] = [6, ci[x[1]], x[2], num[x[3]]]
            if h == 'get': row[s] = [7, num[x[1]], num[x[2]]]
            if h == 'prim': need(x[1] in ('add','compare') and len(x[2]) == 2, 'prim'); row[s] = [8 if x[1] == 'add' else 9] + [num[y] for y in x[2]]
            if h in ('get', 'prim'):         # B14: no analysis under add, sub, compare, get, through let bodies
                for y in kids(x):
                    while S[y][0] == 'let': y = S[y][2]
                    need(S[y][0] != 'case_of', f'B14 {f}.{s}')
            if h == 'call':
                for y in x[2]:
                    while S[y][0] == 'let': y = S[y][2]
                    if S[y][0] == 'case_of': notes.append(f'argument is an analysis {f}.{s}')
    walk(df['root'], {f + '.' + p: i for i, p in enumerate(P)})
    need(seen == set(S), f + ' disconnected')
    if len(seen) == len(S): flat.append((f, len(P), len(slot), num[df['root']], [(s, row[s]) for s in order]))
E = d['program']['entry']; need(len(D[E]['parameters']) == 1, 'unary entry')
sel = d['selection']; need(sel[0] in D and sel[1] in D[sel[0]]['sites'] and D[sel[0]]['sites'][sel[1]][0] not in ('let','case_of') and sel[2] > 0, 'selection')
print(a.start.split('/')[-1], 'bytes', len(raw), 'containers', m, 'definitions', len(D), 'sites', allsites, 'errors', errs, 'notes', notes)
if a.out and not errs:
    with open(a.out, 'w') as o:
        o.write(f"{len(d['pool'])} {' '.join(str(v) for v in d['pool'].values())}\n{pi[d['admissions']['h0']]} {di[E]} {ci['option']} {ci['order']} {ci['seq']} {ci['bit']}\n{len(flat)}\n")
        for f, p, n, r, rows in flat:
            o.write(f'{f} {p} {n} {r} {len(rows)}\n')
            for s, x in rows: o.write(f"{s} {len(x)} {' '.join(map(str, x))}\n")
sys.exit(1 if errs else 0)
