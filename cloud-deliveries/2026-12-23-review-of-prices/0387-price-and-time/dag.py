"""Question 1. d shared formations of k slots over an input x: price by hand, output size by recurrence, then the run.
A plant (argument `plant`) breaks the sharing-price rule by one, and the size recurrence by one; both must be caught."""
import sys
from lib import *
PLANT = 'plant' in sys.argv


def dag(d, k=2, x=1):
    m = Def('main', ['x'])
    names, body = ['x'], None
    lets = []
    for i in range(d):
        lets.append(m.put(['tuple', [m.read(names[-1]) for _ in range(k)]]))
        names.append(m.put(['let', lets[-1], None]))
    root = m.read(names[-1])
    for let in reversed(names[1:]):
        m.sites[let][2] = root
        root = let
    return start('dag', {'v': x} if x else {}, 'v' if x else 'zero', {'main': m.rooted(root)})


def price(d, k, x):
    W, C, h = 1, 0, bits(x)                # top.entry
    for _ in range(d):
        W += k                             # k local reads
        W += k * h + k + 1                 # tuple.form: s + j + 1, s = k h
        C += k + 1
        h = 1                              # a tuple contributes one
    return [W + 1 + (PLANT and d == 3), C]  # last read


def sizes(d, k, x):
    chars = utf = len(str(x)); acc = 1
    for _ in range(d):
        chars = k * chars + (k - 1) + 2 + (PLANT and d == 3)
        utf = k * utf + (k - 1) + 6        # each bracket is three bytes
        acc = k * acc + k + 1
    return chars, utf, acc


if __name__ != "__main__":
    raise SystemExit
bad = 0
print('k x d observer | W C | text characters, UTF-8 bytes, accesses | record bytes, last line, rest')
for k, x, ds in ((2, 1, range(0, 14)), (2, 0, (3,)), (2, 5, (3, 6)), (2, 2**100, (3,)), (3, 1, range(0, 9)), (4, 1, range(1, 7))):
    for d in ds:
        for obs in ('ordinary', 'linked-exact'):
            r = run(dag(d, k, x), obs)
            p = r['last']['projection']['result']
            got = (len(str(p)), len(str(p).encode()), len(r['last']['private_projection_accesses']))
            ok = r['paid'] == price(d, k, x) and got == sizes(d, k, x)
            bad += not ok
            last = len(r['raw'].splitlines()[-1]) + 1
            if obs == 'ordinary' or d == 3:
                print(k, x if x < 10 else '2^100', d, obs, '|', *r['paid'], '|', *got, '|', r['out'], last, r['out'] - last, '' if ok else 'MISMATCH')
if not PLANT:
    assert all(price(d, 2, 1) == [7 * d + 2, 3 * d] and sizes(d, 2, 1) == (4 * 2**d - 3, 8 * 2**d - 7, 4 * 2**d - 3) for d in range(99))
    assert all(price(d, 2, 2**99) == [7 * d + 200, 3 * d] for d in range(1, 99))
print('mismatches', bad)
