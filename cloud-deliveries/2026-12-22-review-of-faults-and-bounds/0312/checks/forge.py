"""forge.py DELIVERY REF: forged certificates, odd documents and expensive documents against the delivered checker (called on purpose)."""
import sys, json, copy, time, subprocess, os, tempfile
import own, gen, native, author
DEL, REF = sys.argv[1:3]; B, C, K = author.load(DEL); J = lambda x: json.loads(json.dumps(x))
def base(defs, v=3, decl=None, **kw):
    s = gen.Doc(__import__('random').Random(0)); s.defs = defs; labels = {x: s.label(x) for x in (0, 1, 2, 3, 7)}
    d, _ = gen.wrap(s, v, 'X'); t = json.dumps(d)
    for x in labels: t = t.replace('"#%d"' % x, '"%s"' % labels[x])
    d = json.loads(t); d.update(kw); return d
CH = lambda n: ('c', 'c', 0, gen.U) if n == 0 else ('c', 'c', 1, CH(n-1))
main = lambda f='f': {'parameters': ['p'], 'root': 'r', 'sites': {'a': ['local', 'd.p'], 'r': ['call', f, ['a']]}}
rec = {'parameters': ['x'], 'rules': [{'patterns': [['con', 'c', 0, []]], 'body': 'z'}, {'patterns': [['con', 'c', 1, [['var', 'y']]]], 'body': 'q'}],
       'sites': {'z': ['literal', '#0'], 'y': ['local', 'f.r1.y'], 'k': ['call', 'f', ['y']], 'o': ['literal', '#1'], 'q': ['prim', 'add', ['k', 'o']]}}
doc = base({'d': main(), 'f': rec}, CH(3)); cert = J(C.certify(doc)); native_run = native.native(REF, doc)
print('subject: a counted chain of 3, evaluator', native_run, 'delivered', cert['bounds']['prefix'], 'accepted', K.check(doc, cert))
def t(name, f, d=doc, c=cert):
    x = J(c)
    try: y = f(x); x = x if y is None else y
    except Exception as e: print('  build', name, e); return
    try: r = K.check(d, x)
    except BaseException as e: r = 'raises '+type(e).__name__
    print('%-9s %s' % ({True: 'ACCEPTED', False: 'refused'}.get(r, r), name))
R = lambda c: sorted(c['table'], key=lambda r: r['rank'])
def up(c, k, dv, end): c['bounds']['prefix'][end][k] += dv; c['bounds']['ideal'][end][k] += dv; c['bounds']['return'][end][k] += dv
def allrows(c, dv):
    for r in c['table']: r['summary'][1][1][0] += dv
    up(c, 0, dv, 1)
print('--- numbers'); 
for k, n in enumerate('WCN'):
    t('upper %s lowered by 1, top only' % n, lambda c: up(c, k, -1, 1)); t('lower %s raised by 1, top only' % n, lambda c: up(c, k, 1, 0))
t('upper W lowered by 1 in every row and the top', lambda c: allrows(c, -1)); t('upper W raised by 1 everywhere (true, looser)', lambda c: allrows(c, 1))
t('result interval widened in the base row', lambda c: R(c)[0]['summary'][0][0].__setitem__(2, 1)); t('result width 1 too small', lambda c: c['bounds'].__setitem__('result_width', [1, 1]))
t('failure interval invented', lambda c: R(c)[0]['summary'].__setitem__(2, [[0, 0, 0], [0, 0, 0]]))
print('--- rows')
t('a row missing', lambda c: c.__setitem__('table', R(c)[1:])); t('empty table', lambda c: c.__setitem__('table', [])); t('root row missing', lambda c: c.__setitem__('table', R(c)[:-1]))
t('row of f renamed d', lambda c: R(c)[0].__setitem__('definition', 'd')); t('duplicate row', lambda c: c['table'].append(R(c)[0])); 
own_dom = B.dom(('c', 'c', 0, B.EMPTY), ('n', 9, 9)); t('unused true row added', lambda c: c['table'].append(max(J(C.certify(doc, 'f', (own_dom,)))['table'], key=lambda r: r['rank'])))
t('root domain changed (chain of 2)', lambda c: c.__setitem__('args', J(C.certify(base({'d': main(), 'f': rec}, CH(2))))['args']))
t('whole certificate of the chain of 2', lambda c: J(C.certify(base({'d': main(), 'f': rec}, CH(2))))); t('extra key in a row', lambda c: R(c)[0].__setitem__('note', 1))
t('extra key at the top: "proved":"price is 0"', lambda c: c.__setitem__('proved', 'price is 0')); t('two rows in reverse order', lambda c: c.__setitem__('table', R(c)[::-1]))
print('--- ranks')
def ranks(f): return lambda c: [r.__setitem__('rank', f(r['rank'])) for r in list(c['table'])] and None
for n, f in (('all 0', lambda k: 0), ('reversed', lambda k: 9-k), ('true/false for 1/0', lambda k: bool(k) if k < 2 else k), ('strings', str), ('floats', float), ('k+0.5', lambda k: k+.5), ('NaN', lambda k: float('nan')), ('null', lambda k: None),
             ('-1 lowest', lambda k: k-1), ('gaps: 7k', lambda k: 7*k), ('4096 at most', lambda k: k+4092), ('huge 10^30', lambda k: k+10**30)): t(n, ranks(f))
loop = base({'d': main('e'), 'e': {'parameters': ['x'], 'root': 'k', 'sites': {'a': ['local', 'e.x'], 'k': ['call', 'e', ['a']]}}}, 3)
A = [['n', 2, 3]]; row = lambda d, k, w: {'definition': d, 'args': [A], 'rank': k, 'summary': [[['n', 2, 3]], [[w, 0, w], [w, 0, w]], None]}
for n, tb in (('self loop, one row', [row('e', 0, 2), row('d', 1, 4)]), ('self loop, two rows of e', [row('e', 0, 2), row('e', 1, 4), row('d', 2, 6)])):
    t('endless program: '+n, lambda c: {'definition': 'd', 'args': [A], 'table': tb, 'bounds': {}}, loop)
print('--- values equal to the right ones but not of their kind')
t('true for 1 in a summary', lambda c: R(c)[0]['summary'][1][0].__setitem__(0, True)); t('1.0 for 1 in the bounds', lambda c: c['bounds']['prefix'][0].__setitem__(1, float(c['bounds']['prefix'][0][1])))
t('funded: 1', lambda c: c['bounds'].__setitem__('funded', 1))
for x in ('UNKNOWN', None, [], {}, 0): t('certificate is %r' % (x,), lambda c: x if x is not None else [None])
try: print('check(doc, None) ->', K.check(doc, None))
except BaseException as e: print('check(doc, None) raises', type(e).__name__)
print('--- the calculator on an endless program:', end=' ')
try: C.certify(loop); print('a table')
except B.Unknown as e: print('raises Unknown(%s)' % e)
print('--- command line: the same certificate with a repeated member name'); T = tempfile.mkdtemp(); w = lambda n, s: (open(T+'/'+n, 'w').write(s), T+'/'+n)[1]
cli = lambda dd, cc, cmd='check': (lambda p: (p.returncode, p.stdout.strip(), p.stderr.strip()[-90:]))(subprocess.run([sys.executable, '-B', DEL+'/certify.py', cmd, dd, cc], capture_output=True, text=True, timeout=100))
D0 = w('d.json', json.dumps(doc)); print(' bounds twice, false one first:', cli(D0, w('c.json', '{"bounds":{"prefix":[[0,0,0],[1,0,1]]},'+json.dumps(cert)[1:])))
print(' not JSON:', cli(D0, w('c.json', 'UNKNOWN'))); print(' make on the endless program:', cli(w('l.json', json.dumps(loop)), T+'/none.json', 'make'), 'file written:', os.path.exists(T+'/none.json'))
print('--- starts the evaluator gives no paid event, certified by the delivery alone?')
def both(name, d, obs='ordinary'):
    n = native.native(REF, d, obs)
    try: c = C.certify(d); r = 'checker %s, claims W,C,N in %s' % (K.check(d, c), c['bounds']['prefix'])
    except BaseException as e: r = type(e).__name__+' '+str(e)
    print(' %-42s evaluator %s %s | %s' % (name, n[0], str(n[2])[:75], r))
P = lambda **s: {'d': {'parameters': ['p'], 'root': 'r', 'sites': s}}
ok = P(r=['local', 'd.p']); both('selection structural, linked-exact', base(P(r=['let', 'a', 'b'], a=['local', 'd.p'], b=['local', 'd.r']), selection=['d', 'r', 1]), 'linked-exact')
x = base({'d': main(), 'f': rec}, CH(1)); x['context']['descriptors']['profile'] = 'a3a-pair'; both('a rule under a3a-pair', x)
x = base({'d': {**ok['d']}}, ('c', 'q', 0, gen.U)) if 'q' in gen.CH else None
both('undeclared choice formed', base(P(r=['case', 'zz', 9, 'a'], a=['local', 'd.p'])))
both('B14: add of an analysis', base(P(r=['prim', 'add', ['c', 'c']], c=['case_of', 'a', 'option', [], 'b'], a=['local', 'd.p'], b=['literal', '#1'])))
both('a site on no path from the root', base(P(r=['local', 'd.p'], u=['literal', '#1']))); both('a site used twice in a tuple', base(P(r=['tuple', ['a', 'a']], a=['local', 'd.p'])))
both('entry with parameter named entry', base({'d': {'parameters': ['entry'], 'root': 'r', 'sites': {'r': ['local', 'd.entry']}}}))
x = base({'d': {'parameters': ['p'], 'root': 'r', 'sites': {'r': ['call', 'f', ['a']], 'a': ['local', 'd.p']}}, 'f': {'parameters': ['p'], 'rules': [{'patterns': [['var', 'b0']], 'body': 'r0'}],
    'sites': {'r0': ['case_of', 's', 'option', [[1, 'l']], 'm'], 's': ['literal', 'k9'], 'l': ['local', 'f.r0.b0'], 'm': ['local', 'f.r0.b0']}}}); x['pool'].update(k9=['case', 'option', 2, 1, 'k0']); both('name f.r0.b0 means two binders', x)
x = base(ok); x['pool']['k77'] = 3; both('two pool labels for one value', x)
print('--- a function with a domain given by hand (caller vouches for it): impossible domains')
one = base(P(r=['prim', 'add', ['a', 'b']], a=['local', 'd.p'], b=['literal', '#1']))
for n, D in (('interval 5..2', (('n', 5, 2),)), ('negative -9..-1', (('n', -9, -1),)), ('empty domain', ()), ('0..1.5', (('n', 0, 1.5),)), ('unknown kind', (('z', 0),)), ('case option.7', (('c', 'option', 7, B.EMPTY),))):
    try: c = C.certify(one, 'd', (D,)); print(' %-18s checker %s, body price if it returns %s' % (n, K.check(one, c, 'd', (D,)), c['bounds']['body'][1]))
    except BaseException as e: print(' %-18s calculator raises %s(%s)' % (n, type(e).__name__, e))
print('--- the certificate names no document'); other = base({'d': main(), 'f': rec}, CH(3)); other['start'] = 'Y'; other['context']['program'] = 'P2'; t('same rules, other start and program name', lambda c: None, other)
other = J(doc); other['program']['definitions']['f']['sites']['o'] = ['literal', other['program']['definitions']['f']['sites']['z'][1]]; t('one literal changed 1 -> 0', lambda c: None, other)
print('--- slack: heads that together cover the domain, no single one sure'); lt = {'patterns': [['con', 'order', 0, []]], 'body': 'z0'}
three = base({'d': {'parameters': ['p'], 'root': 'r', 'sites': {'r': ['call', 'f', ['c']], 'c': ['prim', 'compare', ['a', 'b']], 'a': ['local', 'd.p'], 'b': ['literal', '#1']}},
    'f': {'parameters': ['x'], 'rules': [{'patterns': [['con', 'order', j, []]], 'body': 'z%d' % j} for j in range(3)], 'sites': {'z%d' % j: ['literal', '#0'] for j in range(3)}}}, 1)
c = C.certify(three); print(' evaluator', native.native(REF, three), 'delivered', c['bounds']['prefix'], 'unmatched claimed possible at', c['bounds']['failure'])
print('--- cost: a small admitted start, the evaluator, the checker')
def wide(n):                                 # let x1=<p,p> in let x2=<x1,x1> in ... 0
    s = {'z': ['literal', '#0']}
    for i in range(n): b = ['local', 'd.p' if i == 0 else 'd.l%d' % (i-1)]; s.update({'a%d' % i: b, 'b%d' % i: b, 't%d' % i: ['tuple', ['a%d' % i, 'b%d' % i]], 'l%d' % i: ['let', 't%d' % i, 'l%d' % (i+1) if i+1 < n else 'z']})
    return base({'d': {'parameters': ['p'], 'root': 'l0', 'sites': s}})
def cost(name, d):
    a = time.time(); n = native.native(REF, d); e = time.time()-a; f = w('w.json', json.dumps(d)); a = time.time()
    try: q = cli(f, T+'/w.cert', 'make')
    except subprocess.TimeoutExpired: q = 'no answer in 100 s'
    print(' %-26s %6d bytes, evaluator %s %.2f s; certify.py make %s %.1f s, certificate %s bytes' % (name, os.path.getsize(f), n[:2], e, q, time.time()-a, os.path.getsize(T+'/w.cert') if os.path.exists(T+'/w.cert') else 'no'))
    if os.path.exists(T+'/w.cert'): os.remove(T+'/w.cert')
for n in (8, 14, 18, 22, 26): cost('%d lets that pair up' % n, wide(n))
for n in (30, 60, 90, 119): cost('chain of %d' % n, base({'d': main(), 'f': rec}, CH(n)))
def ownwide(n): a = time.time(); d = wide(n); T_, r = own.make(d); return own.verify(d, T_, 'd', own.start_domain(d)), own.bound(d, r)[0][1], round(time.time()-a, 3)
print(' own kernel and checker on 26 and 60 such lets (accepted, upper W,C,N, seconds):', ownwide(26), ownwide(60))
