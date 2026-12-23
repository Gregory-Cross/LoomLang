"""axes.py TRIAL : at one event of each kind, all eight ways to be short; planned stops and replay with the recorded peak."""
import sys, json, itertools
sys.dont_write_bytecode = True
import e3; from hand import build, T, two; from alive import Run, big
O = 'option'; N = {'x': 5, 'one': 1, 'zero': 0}
P = {'entry': build({'f': (['x'], 'x')}, N, 'x'), 'call': build({'f': (['x'], ('call', 'g', 'x')), 'g': (['y'], 'y')}, N, 'x'), 'tuple': build({'f': (['x'], T('x', 'x'))}, N, 'x'),
     'case': build({'f': (['x'], ('case', O, 1, 'x'))}, N, 'x'), 'add': build({'f': (['x'], ('add', 'x', 'x'))}, N, 'x'), 'sub': build({'f': (['x'], ('sub', 'x', '#one'))}, N, 'x'),
     'length': build({'f': (['x'], ('length', T('x', 'x')))}, N, 'x'), 'compare': build({'f': (['x'], ('compare', 'x', 'x'))}, N, 'x')}
def main():
    exe = sys.argv[1]; print('row      short of -> what the image reports (deficits in its record)')
    for row, d in P.items():
        r = Run(d).run(); n = next(i for i, e in enumerate(r['events']) if e['row'] == row); e = r['events'][n]
        W, C = sum(x['quote'][0] for x in r['events'][:n + 1]), sum(x['quote'][1] for x in r['events'][:n + 1]); L = e['V'] + e['R'] + e['g']; line = []
        for s in itertools.product((0, 1), repeat=3):
            if s[1] and not e['quote'][1]: continue
            q = {**d, 'W': W - s[0], 'C': C - s[1], 'L': L - s[2]}
            if not any(s): q.update(W=10**6, C=10**6)
            m = Run(q).run(); x = e3.call(exe, e3.start(q), True, q['L']); assert x['end'] == m['outcome'] and x['peak'] == m['peak'], (row, s, x['end'], m['outcome'])
            want = 'work' if s[0] else 'construction' if s[1] else 'live' if s[2] else None
            if want: assert x['end'] == want, (row, s, x['end'], want)
            term = [l for l in x['lines'] if 'terminal' in l and l['terminal'].get('stop')]
            line.append('%s:%s%s' % (''.join(a for a, b in zip('WCL', s) if b) or '-', x['end'], json.dumps(term[-1].get('deficits', term[-1]['terminal']['stop'].get('deficits', '?'))) if term else ''))
        print('%-8s' % row, ' '.join(line))
    x = e3.call(exe, e3.start({**P['add'], 'L': None}), True, 5); stop = [l for l in x['lines'] if 'terminal' in l and l['terminal'].get('stop')][-1]
    print('\na live stop in the record (add, L=5):', json.dumps({k: stop[k] for k in stop if k in ('fragments', 'terminal', 'phase', 'initial', 'requested', 'remaining', 'deficits')}, sort_keys=True))
    print('\nplanned stops at the last formation of [x,x], then again with L = the peak that was reported')
    site = next(k for k, a in P['tuple']['defs']['f']['sites'].items() if a[0] == 'tuple')
    for after in ('before-quote', 'hold', 'commit'):
        doc = e3.start(P['tuple'], schedule={'selection': ['f', site, 1], 'after': after, 'cause': 'planned'}); a = e3.call(exe, doc, True); b = e3.call(exe, doc, True, a['peak'])
        print('%-13s peak %s end %s | again with L=%s: %s %s' % (after, a['peak'], a['end'], a['peak'], b['end'], 'SAME RECORD' if a['sha'] == b['sha'] else 'ANOTHER RECORD'))
    n = same = 0
    from gen import gen
    for i in [*range(0, 60), *range(5000, 5060)]:
        d = gen(i); r = Run(d).run()
        if r['outcome'] not in ('return', 'no-rule'): continue
        q = {**d, 'W': r['paid'][0], 'C': r['paid'][1]}; a, b = e3.call(exe, e3.start(q), True), e3.call(exe, e3.start(q), True, r['peak']); n += 1; same += a['sha'] == b['sha'] and b['peak'] == r['peak']
    print('returns and failures again with exactly their W, C and peak: %d of %d the same record' % (same, n))
big(main)
