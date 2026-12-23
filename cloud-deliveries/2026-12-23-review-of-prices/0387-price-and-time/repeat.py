"""Question 3. Three of the author's points, their starts rebuilt here from the tables' description with the author's
labels, so the record bytes can be compared exactly. usage: repeat.py AUTHOR_FOLDER [plant]"""
import base64, gzip, hashlib, sys
from pathlib import Path
from lib import *
home = Path(sys.argv[1]); PLANT = 'plant' in sys.argv
theirs = {}
for l in gzip.decompress(base64.b64decode(''.join((home / 'MEASURE-00.gz.b64').read_text().split()))).splitlines():
    z = json.loads(l); theirs[z['family'], z['n']] = z


def finish(name, pool, x, defs, decl=()):
    d = start(name, {}, x, defs, decl, (10**7, 10**7))
    d['batch'] = 'DOT0387'
    d['pool'] = {'zero': 0, 'one': 1, 'empty': ['tuple', []], **pool}
    return d


def dag(d):
    s = {'out': ['local', 'main.l%d' % (d - 1)]}
    for i in range(d):
        b = 'main.l%d' % (i - 1) if i else 'main.x'
        s['v%da' % i] = s['v%db' % i] = ['local', b]
        s['t%d' % i] = ['tuple', ['v%da' % i, 'v%db' % i]]
        s['l%d' % i] = ['let', 't%d' % i, 'l%d' % (i + 1) if i < d - 1 else 'out']
    return finish('dag-%d' % d, {}, 'one', {'main': {'parameters': ['x'], 'root': 'l0', 'sites': s}}), [7 * d + 2, 3 * d]


def arity(k):
    s = {'a%d' % i: ['local', 'main.x'] for i in range(k)}
    s['r'] = ['call', 'helper', ['a%d' % i for i in range(k)]]
    h = {'parameters': ['p%d' % i for i in range(k)], 'root': 'body', 'sites': {'body': ['local', 'helper.p0']}}
    return finish('call-arity-%d' % k, {}, 'one', {'main': {'parameters': ['x'], 'root': 'r', 'sites': s}, 'helper': h}), [k + 3, 0]


def rules(k):
    m = {'parameters': ['x'], 'root': 'r', 'sites': {'arg': ['local', 'main.x'], 'r': ['call', 'helper', ['arg']]}}
    h = {'parameters': ['p'], 'rules': [{'patterns': [['con', 'tag', i, []]], 'body': 'b%d' % i} for i in range(k)],
         'sites': {'b%d' % i: ['literal', 'one'] for i in range(k)}}
    return finish('rules-%d' % k, {'arg': ['case', 'tag', k, k - 1, 'empty']}, 'arg', {'main': m, 'helper': h}, [('tag', k)]), [4, 0]


def tuple_(k):
    s = {'v%d' % i: ['local', 'main.x'] for i in range(k)}
    s['r'] = ['tuple', ['v%d' % i for i in range(k)]]
    return finish('wide-tuple-%d' % k, {}, 'one', {'main': {'parameters': ['x'], 'root': 'r', 'sites': s}}), [3 * k + 2, k + 1]


import lib
real = subprocess.run
subprocess_run = lambda a, **k: real([a[0], a[1].replace('R0387', 'DOT0387'), *a[2:]], **k)
lib.subprocess.run = subprocess_run
bad = 0
print('family n | W C | bytes here, theirs, same SHA-256 | user CPU ms here, their wall ms (old)')
for f, make, ns in (('dag', dag, (1, 4, 8, 12)), ('call-arity', arity, (8, 32, 128, 512)), ('rules', rules, (16, 64, 256, 1024)),
                    ('wide-tuple', tuple_, (8, 32, 128, 512))):
    for n in ns:
        doc, want = make(n)
        if PLANT: doc['context']['build'] = 'C'
        r = fastest(doc, 3 if n < 512 or f == 'rules' else 1)
        t = [z for z in theirs[f, n]['runs'] if z['arm'] == 'old' and not z['warmup']]
        done = t[0]['status'] == 'complete'
        same = hashlib.sha256(r['raw']).hexdigest() == t[0]['sha256']
        bad += r['paid'] != want or (done and not same)
        print(f, n, '|', *r['paid'], '|', r['out'], t[0]['bytes'] if done else 'capped', same if done else '-', '|',
              round(1000 * r['cpu'], 1), round(1000 * sorted(z['wall_s'] for z in t)[1], 1), flush=True)
print('mismatches', bad)
