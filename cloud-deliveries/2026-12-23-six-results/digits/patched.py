"""patched.py PATCHED_CHECKER_DIR PATCHED_CANDIDATE_DIR STARTS IMAGE: the two code patches at work, and what they cost."""
import sys, json, pathlib, types; H = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(H)); sys.path.insert(1, sys.argv[1])
import checker, ev; from mini import Prog, show
src = open(sys.argv[2] + '/candidate.py').read(); a = src.index('PARENT='); b = src.index('from checker import'); M = {}; exec(compile(src[:a] + src[b:], 'candidate', 'exec'), M)
for k, v in (('check_sqrt2', [0, 10**100, 0, 1]), ('pi', [0, 1000]), ('sqrt2', [0, 1000]), ('check_sqrt2', [4096, 1000, 5792, 5793])):
    d = M['make'](k).document(v, 'x'); d['batch'] = 'P'; c, o, e, t = ev.run(sys.argv[4], d); print(k, v[0], '->', show(Prog(d).run()), 'evaluator', ev.last(o)['projection'].get('result') if c == 0 else e)
for k, d0 in (('sqrt2', 25), ('pi', 25), ('check_sqrt2', 100)):
    old = json.load(open(f'{sys.argv[3]}/{k}{d0}.json')); r0 = checker.Model(old).run()
    new = M['make'](k).document([2**(4*(d0+12)), 10**d0] + ([r0['result'][1], r0['result'][2]] if 'check' in k else []), 'x'); r = checker.Model(new).run()
    print(k, d0, 'same answer', r['result'] == r0['result'], 'extra W', r['W'] - r0['W'], 'extra C', r['C'] - r0['C'], 'extra events', r['events'] - r0['events'])
P = checker.Program('a4-pair'); P.matrix(64)
try: checker.Program('a4-pair').matrix(65); print('65 built')
except ValueError as x: print('N=64 is built, N=65 refused:', x)
