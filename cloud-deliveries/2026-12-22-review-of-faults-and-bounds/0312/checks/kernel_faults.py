"""kernel_faults.py DELIVERY REF N: one fault at a time in a COPY of the delivered shared kernel bounds.py; who notices?
 checker    delivered checker with the same faulty kernel, on the certificates made with it
 own        own small checker on those certificates
 runs       a member of the domain whose concrete run lies outside the certified row (N random programs, all members)
 author     among the author's 121 selected starts (all 100 hand starts are there), how many have an evaluator price or width outside the certified bounds"""
import sys, os, json, shutil, tempfile, random, glob, importlib
import own, gen, native, author
from shapes import pick, members
DEL, REF, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
FAULTS = [('none', '', ''),
 ('1 compare: upper end without the equal-width term when widths may differ', 'if same_possible else 0', 'if same_certain else 0'),
 ('2 sub: result low end takes the low end of y', 'max(0,a[1]-b[2])', 'max(0,a[1]-b[1])'),
 ('3 get: index that may pass the end, none forgotten', 'if i[2]>=j:', 'if a>b:'),
 ('4 analysis: foreign subject runs else instead of none', "if v[0]!='c' or v[1]!=n[2]:outs.append(ok(NONE));continue", "if v[0]!='c' or v[1]!=n[2]:outs.append(child(n[4]) if n[4] is not None else ok(NONE));continue"),
 ('5 head c.j with no child matches any payload for sure', 'may=EMPTY[0] in s[3];must=s[3]==EMPTY', 'may=True;must=True'),
 ('6 a head that may match is taken as sure', 'if must:break', 'if may:break'),
 ('7 tuple: upper end uses low widths of the fields', 'hi=sum(x[1] for x in hs)', 'hi=sum(x[0] for x in hs)'),
 ('8 failure price of a later argument lost', 'fs=join(fs,plus(p,O[2]))', 'fs=join(fs,O[2])')]
docs = [json.load(open(f)) for f in sorted(glob.glob(DEL+'/selected-docs/*.json'))]; seen = [native.native(REF, d) for d in docs]
work = []
for i in range(50000, 50000+n):
    doc, fam = gen.make(i); D = pick(i, fam, random.Random(i), 60)
    if D is None: continue
    runs = []
    for v in members(D):
        s = own.Run(doc)
        try: x = s.call('d', [v]); runs.append((x, tuple(s.p)))
        except own.Unmatched: runs.append((None, tuple(s.p)))
    work.append((doc, D, runs))
src = open(DEL+'/bounds.py').read(); print('programs', len(work), 'concrete runs', sum(len(w[2]) for w in work)); print('%-76s %8s %8s %8s %8s' % ('fault in the shared kernel', 'checker', 'own', 'runs', 'author'))
for name, a, b in FAULTS:
    t = tempfile.mkdtemp(); assert name == 'none' or src.count(a) == 1, name
    open(t+'/bounds.py', 'w').write(src.replace(a, b) if a else src)
    for f in ('calculator.py', 'checker.py'): shutil.copy(DEL+'/'+f, t)
    for m in ('bounds', 'calculator', 'checker'): sys.modules.pop(m, None)
    sys.path.insert(0, t); importlib.invalidate_caches(); import bounds as B, calculator as C, checker as K; sys.path.pop(0); assert B.__file__.startswith(t) and K.Engine is B.Engine
    th = lambda D: B.dom(*(s if s[0] == 'n' else ('t', tuple(map(th, s[1]))) if s[0] == 't' else ('c', s[1], s[2], th(s[3])) for s in D)); no = ow = ru = au = 0
    for doc, D, runs in work:
        c = C.certify(doc, 'd', (th(D),)); no += not K.check(doc, c, 'd', (th(D),)); T = author.table(c); ow += not own.verify(doc, T, 'd', (D,)); R, S, X = T['d', (D,)][1]
        ru += any((S if x is not None else X) is None or not author.inside(p, S if x is not None else X) or x is not None and not own.member(x, R) for x, p in runs)
    for d, q in zip(docs, seen):
        c = C.certify(d); no += not K.check(d, c); b = c['bounds']; w = b['result_width']; au += not author.inside(q[1], b['prefix']) or q[0] == 'return' and not (w and w[0] <= q[2] <= w[1])
    print('%-76s %8d %8d %8d %8d' % (name, no, ow, ru, au)); shutil.rmtree(t)
