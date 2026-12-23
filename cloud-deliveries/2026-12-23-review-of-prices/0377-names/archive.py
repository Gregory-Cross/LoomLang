"""The author's delivered marks of the three checkers: .loom (text) against .json, in the unpacked archive. python archive.py DIR"""
import json, re, sys, os
from names import *
for n in ('prime', 'shortest', 'groups'):
    text = {}; d = None; noelse = set()
    for l in open(os.path.join(sys.argv[1], n + '.loom')):
        m = re.match(r'def ([^( ]+)\(', l); d = m.group(1) if m else d
        if '  # ' not in l: continue
        code, note = l.split('  # ', 1)
        for x in note.strip().split(' | '):
            m = re.match(r'(begin|after-read|select|else|outside|parameters-end) (\S+/\S+|root): (.+)$', x)
            if m:
                text.setdefault((d, m.group(2), m.group(1)), set()).update(m.group(3).split(','))
                if m.group(1) == 'else' and 'else:-' in code: noelse.add((d, m.group(2)))
    J = {(x['definition'], '/'.join(map(str, x['path'])), x['phase']): set(x['names']) for x in json.load(open(os.path.join(sys.argv[1], n + '.json')))['marks']}
    J = {k: v for k, v in J.items() if k[2] != 'entry-live' and v}
    lost = sorted((k, sorted(v - J.get(k, set()))) for k, v in text.items() if v - J.get(k, set()))
    extra = [k for k in J if J[k] - text.get(k, set())]
    print(n, 'marks (name x point): json %d, text %d; lost in json %d, of them begin %d; only in json %d; else marks at an analysis without else: %d points, %d names'
          % (sum(map(len, J.values())), sum(map(len, text.values())), sum(len(v) for _, v in lost), sum(len(v) for k, v in lost if k[2] == 'begin'), len(extra), len(noelse), sum(len(text[k + ('else',)]) for k in noelse)))
    print('   first lost:', lost[0] if lost else None)
print('size: add(s1,s1), s1 = add(s2,s2), ... down to one read of the parameter')
for n in (1, 5, 10, 15):
    S = {'s%d' % i: ['prim', 'add', ['s%d' % (i + 1)] * 2] for i in range(n)}; S['s%d' % n] = ['local', 'f.x']
    P = author({'definitions': {'f': {'parameters': ['x'], 'sites': S, 'root': 's0'}}}, 'text')
    print('   sites %d: read points %d, of them with an end %d' % (n + 1, sum(k[2] == 'read' for k in P), sum(bool(v) for k, v in P.items() if k[2] == 'read')))
