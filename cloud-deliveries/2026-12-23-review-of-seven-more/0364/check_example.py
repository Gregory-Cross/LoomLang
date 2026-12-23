"""Checks the page's sentences about Loom on the reference evaluator.
Usage: python3 check_example.py <dir holding loomrun.py and the evaluator>
Bound: 35 work grants x 6 construction grants for one program, plus 5 single runs. No search beyond that."""
import sys, json, collections
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
from loomrun import run

def doc(sites, W, C, pool=None, decl=(), offered=2):
    p = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], "v3": 3, "x": offered}
    return {"admissions": {"h0": "x"}, "batch": "R", "builtin_pool": ["e", "none"],
     "context": {"admission": "A0", "admission_map": "M", "build": "B0",
      "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3a-pair"},
      "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
     "declarations": [list(d) for d in decl], "grant": {"C": C, "W": W}, "offered": ["h0"],
     "pool": p, "program": {"definitions": {"d": {"parameters": ["p"], "root": "n0", "sites": sites}}, "entry": "d"},
     "selection": ["d", "n0", 1], "start": "S"}

ADD = {"n0": ["prim", "add", ["n1", "n2"]], "n1": ["local", "d.p"], "n2": ["literal", "v3"]}
TWICE = {"n0": ["let", "a", "b"], "a": ["prim", "add", ["a1", "a2"]], "a1": ["local", "d.p"], "a2": ["literal", "v3"],
         "b": ["prim", "add", ["b1", "b2"]], "b1": ["local", "d.p"], "b2": ["literal", "v3"]}

def model(W, C, add=(29, 3)):
    """entry, local, literal at (1,0) each, then the add; the first unaffordable event ends the run unpaid"""
    w = c = n = 0
    for dw, dc in [(1, 0)] * 3 + [add]:
        if w + dw > W: return ('stop', 'work', [w, c], n)
        if c + dc > C: return ('stop', 'construction', [w, c], n)
        w += dw; c += dc; n += 1
    return ('return', 5, [w, c], n)

def seen(r):
    if r['status'] == 'stop': return ('stop', r['projection']['stop']['axis'], r['paid'], r['commits'])
    return (r['status'], r['result'], r['paid'], r['commits'])

def grid(add):
    bad = 0; kinds = collections.Counter()
    for W in range(35):
        for C in range(6):
            s = SEEN[W, C]; kinds[s[0] + ':' + str(s[1])] += 1; bad += s != model(W, C, add)
    return bad, dict(kinds)

SEEN = {(W, C): seen(run(doc(ADD, W, C))) for W in range(35) for C in range(6)}
for g in [(32, 3), (31, 3), (32, 2)]: print('grant', g, '->', SEEN[g])
print('grid 210, stated prices: (mismatches, outcomes) =', grid((29, 3)))
for f in [(28, 3), (30, 3), (29, 2), (29, 4)]: print('  planted price', f, '-> mismatches', grid(f)[0])
print('equal data formed twice, (100,20):', seen(run(doc(TWICE, 100, 20))), 'expected paid [63, 6]')
print('  same program one construction short, (100,5):', seen(run(doc(TWICE, 100, 5))))
print('exact natural 9007199254740993 + 3:', seen(run(doc(ADD, 1000, 1000, offered=9007199254740993)))[1])
a, b = chr(0xE000), chr(0x10000)
r = run(doc(ADD, 32, 3, decl=[(b, 1), (a, 1)]))
raw = r['raw'].decode(); i, j = raw.find('"%s":' % a), raw.find('"%s":' % b)
print('key order in the record: U+E000 at', i, 'U+10000 at', j, '-> UTF-8 order' if 0 <= i < j else '-> NOT UTF-8 order')
print('  UTF-16 order would put U+10000 first:', b.encode('utf-16-be') < a.encode('utf-16-be'))
print('same start twice, equal bytes:', run(doc(ADD, 32, 3))['raw'] == run(doc(ADD, 32, 3))['raw'], '| record ends in LF:', r['raw'].endswith(b'\n'))
