"""rt.py AUTHORDIR RECDIR [maxbytes [minbytes]]: author's codec against the reviewer's, on every stream; sizes; planted faults."""
import sys, json, random, zlib
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode = True
sys.path[:0] = [sys.argv[1], str(Path(__file__).parent)]
import encode as A, decode as D, sr1own as O
rec, cap = Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 400000
low = int(sys.argv[4]) if len(sys.argv) > 4 else 0; heads = 0
c = Counter(); grow = []; tot = [0, 0, 0]; seen = {}; F = Counter(); small = None
rc = json.loads((rec/'rc.json').read_text())
for t in sorted(rc):
    start, old = (rec/(t+'.start')).read_bytes(), (rec/(t+'.rec')).read_bytes()
    if len(old) > cap or len(old) < low: c['skipped by size'] += 1; continue
    h = A.head(start); assert h == O.head(start), t
    short = A.wire(h); heads += len(short); h2 = D.readhead(short); back = b''; z = 0
    for raw in old.splitlines(True):
        s = A.line(raw, h); assert s == O.enc(raw, h), ('writers differ', t)
        assert D.decode(s, h2) == raw == O.dec(s, h2), ('inverse', t)
        back += D.decode(s, h2); short += s; c['lines'] += 1; c[json.loads(s)[0]] += 1
        z += len(O.B(zlib.compress(raw, 9))) + 3
        if c['lines'] % 7 == 0 and len(raw) < 20000:
            for n, kw in (('min 9', dict(MIN=9)), ('distance 4096', dict(DIST=4096)), ('tie to copy', dict(tiehead=False)), ('length 63', dict(LEN=63))):
                F[n] += O.enc(raw, h, **kw) != s
            e = json.loads(s)
            if e[0] == 'c' and any(x[0] == 'b' and x[1] > 1 for x in e[1] if type(x) is list):
                for x in e[1]:
                    if type(x) is list and x[0] == 'b' and x[1] > 1: x[1] -= 1; break
                try: F['distance less one, own reader'] += O.dec(O.J(e), h) != raw
                except Exception: pass
                try: D.decode(O.J(e), h); F['distance less one, author reader accepts ANOTHER record'] += 1
                except ValueError: F['distance less one, author reader refuses'] += 1
    assert back == old
    k = (short,); assert seen.setdefault(short, (start, old)) == (start, old), 'collision'
    c['streams'] += 1; c['zero-record streams'] += not old
    tot[0] += len(old); tot[1] += len(short); tot[2] += z + len(O.J(h[:2]))
    if old and len(short) >= len(old): grow.append((len(old), len(short), t))
print(dict(c)); print('old, SR1, per-line deflate in base64 with the start once:', tot, 'of SR1 heads', heads)
print('streams that grow:', len(grow), 'smallest', sorted(grow)[:2]); print('planted faults seen (count of differing lines):', dict(F))
