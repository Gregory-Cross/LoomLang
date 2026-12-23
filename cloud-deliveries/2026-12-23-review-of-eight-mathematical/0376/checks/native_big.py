"""The forms the author never finished on the reference evaluator, streamed. usage: native_big.py AUTHOR key... (D6 E6 E7 E8 An-8 An-16 An-22)
Compares result, work, construction, events with the author's recorded prediction and with the own evaluator."""
import time
from lib import *
forms = json.load(open(AUTHOR + '/FORMS.json'))
pred = {}
for f in ('restored/PREDICTIONS.jsonl', 'SCALE-NATIVE.jsonl'):
    for l in open(AUTHOR + '/' + f): r = json.loads(l); pred[r['key']] = r
P = machine()
for key in sys.argv[2:]:
    t = time.time(); r = pred[key]; v = unpack(r['input']); assert valid(v) == r['expected'] == decide(matrix(v)) if v[0] < 13 else valid(v) == r['expected']
    a = P.run(v); a = (a[0], show(a[1]), *a[2:]); want = ('result', r['result'], r['W'], r['C'], r['E'])
    b = native(start(PROG, POOL, DECL, v, r['W'], r['C']), timeout=3000)
    c = native(start(PROG, POOL, DECL, v, r['W'] - 1, r['C']), timeout=3000) if v[0] < 9 else None
    print(key, 'author', want, 'own', a == want, 'native', tuple(b) == want, b, 'one work less:', c and c[0], f'{time.time()-t:.0f}s', flush=True)
