"""Turns a program of prog.py's notation into an E3 start document, runs the reference evaluator, reads the
true prices, and compares them with (1) the hand numbers, (2) the study's numbers, (3) the reader's model.
usage: e3run.py EVALUATOR STUDY-FOLDER [fault]"""
import json, subprocess, sys
from prog import *; from tab import M
EV, ST = sys.argv[1:3]; FAULT = len(sys.argv) > 3
def doc(defs, x, W=10**7, C=10**7):
    pool = {'e': ['tuple', []], 'none': ['case','option',2,0,'e']}
    def lab(v):
        if v == (): return 'e'
        if isinstance(v, int): pool['v%d' % v] = v; return 'v%d' % v
        l = 't'+'_'.join(map(lab, v)); pool[l] = ['tuple', [lab(y) for y in v]]; return l
    D = {}
    for f, (ps, body) in defs.items():
        sites = {}; n = [0]
        def go(e, env):
            k = 'n%d' % n[0]; n[0] += 1; sites[k] = None
            if isinstance(e, str): s = ['local', env[e]]
            elif isinstance(e, int) or e == (): s = ['literal', lab(e)]
            elif e[0] == 'let': i = go(e[2], env); s = ['let', i, go(e[3], {**env, e[1]: f+'.'+k})]
            elif e[0] == 'case': u = go(e[1], env); s = ['case_of', u, 'order', [[j, go(b, env)] for j, b in enumerate(e[2:])], None]
            elif e[0] in defs: s = ['call', e[0], [go(a, env) for a in e[1:]]]
            elif e[0] == 'tuple': s = ['tuple', [go(a, env) for a in e[1:]]]
            elif e[0] in ('add','sub','cmp'): s = ['prim', {'cmp':'compare'}.get(e[0], e[0]), [go(a, env) for a in e[1:]]]
            else: s = [e[0], *[go(a, env) for a in e[1:]]]
            sites[k] = s; return k
        D[f] = {'parameters': ps, 'root': go(body, {p: f+'.'+p for p in ps}), 'sites': sites}
    inp = lab(x)
    return {'admissions': {'h0': inp}, 'batch': 'E3', 'builtin_pool': ['e','none'],
      'context': {'admission':'A0','admission_map':'MR','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},
        'export':'b','program':'PR','schedule':'no-external-interruption','scope':'serial-root'},
      'declarations': [], 'grant': {'C': C, 'W': W}, 'offered': ['h0'], 'pool': pool,
      'program': {'definitions': D, 'entry': 'main'}, 'selection': ['main','n0',1], 'start': 'R'}
def run(defs, x, **g):
    b = json.dumps(doc(defs, x, **g)).encode()
    p = subprocess.Popen([EV, 'E3/R', 'ordinary', 'program-stdin', str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(b); p.stdin.close(); paid = res = None; kinds = {}
    for l in p.stdout:                       # streamed, one line at a time
        d = json.loads(l)
        if 'committed_pair' in d: paid = d['committed_pair']
        if d.get('event_debit', [0,0]) != [0,0]:
            q = kinds.setdefault(d['event'], [0,0,0]); q[0] += 1; q[1] += d['event_debit'][0]; q[2] += d['event_debit'][1]
        if d.get('kind') == 'public-projection': res = d['projection']['result']
    err = p.stderr.read().decode()
    if p.wait() or res is None: raise SystemExit('evaluator: '+err[:300])
    return res, tuple(paid), kinds
def show(v): return str(v) if isinstance(v, int) else '⟨'+(','.join(map(show, v)))+'⟩'
def conv(e):                                # the study's program notation -> ours
    k = e[0]
    if k == 'var': return e[1]
    if k == 'lit': return tup(e[1])
    if k == 'let': return ('let', e[1], conv(e[2]), conv(e[3]))
    if k == 'call': return (e[1], *map(conv, e[2:]))
    if k == 'choose': assert e[2] == 'order' and [j for j, _ in e[3]] == [0,1,2]; return ('case', conv(e[1]), *[conv(b) for _, b in e[3]])
    if k == 'table': return ('table', e[1], conv(e[2]), conv(e[3]))
    return ({'compare':'cmp'}.get(k, k), *map(conv, e[1:]))
if __name__ == '__main__':
    bad = 0
    def check(what, got, want):
        global bad; ok = got == want; bad += not ok; print('ok  ' if ok else 'BAD ', what, got, '' if ok else 'wanted %s' % (want,))
    # numbers worked out by hand (HAND.txt) before the first run
    HAND = {'squares': ((928,72),(660,53)), 'poly': ((612,60),(402,46))}
    if FAULT: HAND['squares'] = ((927,72),(660,53))
    print('1. reader\'s own programs'); inp = {'squares': 4, 'poly': ((1,2,3),(4,5)), 'reverse': (3,1,4,1)}
    flatres = {'squares': (0,1,4,9), 'poly': (5,7,3), 'reverse': (1,4,1,3)}
    for t, mk in (('squares',squares),('poly',poly),('reverse',reverse)):
        r, p, k = run(mk('chain'), inp[t]); m = M(mk('chain')); mr = m.run(inp[t])
        check(t+' chain, evaluator = model', (r, p), (show(mr[1]), tuple(m.p)))
        check(t+' chain, value', flat(mr[1]), flatres[t])
        q = M(mk('table')); qr = q.run(inp[t]); check(t+' table, model value', qr[1], flatres[t])
        if t in HAND: check(t+' chain, evaluator = hand', p, HAND[t][0]); check(t+' table, model = hand', tuple(q.p), HAND[t][1])
        print('     table', tuple(q.p), 'chain', p, 'live-cell peak table/chain', q.peak, m.peak)
        cw = sum(k[a][1] for a in ('compare','add')) - sum(w for n,w,c in q.log if n in ('cmp','add'))
        tw = sum(w for n,w,c in q.log if n == 'table.index')
        print('     work of compare+add that only the chain pays:', cw, '; the table pays for its turns:', tw)
    r, p, k = run(written4(), 0)
    # a table is the written row + its bound read + turns; the written4 main has no row call and no x read
    W = 4+6; print('2. from a true E3 run of tuple(cell 0..cell 3):', r, p)
    check('squares table = that + turns(10,6) + bound read + (read x, call row)', (p[0]+W+1+2, p[1]+6), HAND['squares'][1])
    print('3. the study\'s chain programs, all six, on the evaluator; its tables on the reader\'s model')
    want = {(d['task'], d['mode']): tuple(d['paid']) for d in map(json.loads, open(ST+'/PRICE-PREDICTIONS.jsonl'))}
    for t in ('squares','matrix','poly','sieve','reverse','sort'):
        for mode in ('chain','table'):
            d = json.load(open(ST+'/programs/%s-%s.json' % (t, mode)))
            ren = json.loads(json.dumps(d['definitions']).replace('"n0"', '"m"'))    # clashes with this script's site name n0
            defs = {f: (v['params'], conv(v['body'])) for f, v in ren.items()}; x = tup(d['input'])
            m = M(defs); mr = m.run(x)
            if mode == 'chain':
                r, p, _ = run(defs, x); check(t+' chain result evaluator = model', r == show(mr[1]), True)
                check(t+' chain price, evaluator = study', p, want[t, mode]); check(t+' chain model = evaluator', tuple(m.p), p)
            else:
                check(t+' table price, model = study', tuple(m.p), want[t, mode])
                c = M(defs, count_event=True); c.run(x); print('     with the paid count reading:', tuple(c.p))
    print('4. prefix sums, carried chain, n=8'); x = (1,)*8
    r, p, _ = run(P_CARRY, x); m = M(P_CARRY); mr = m.run(x); check('evaluator = model', (r, p), (show(mr[1]), tuple(m.p)))
    print('checks failed:', bad); sys.exit(bad > 0)
