"""Program D: what does the check of a certificate cost, and what Euclid's own way, on the same pairs (of 64 binary digits, then other sizes)? The certificate is found by Python.
usage: euclid.py EVALUATOR"""
import json, random, sys
from statistics import median
import drawn, loom
check, euclid = (json.loads((drawn.HERE / 'programs' / n).read_text()) for n in ('d-divisor.json', 'd-euclid.json'))
def witness(a, b):
    r, s, t, q, steps = a, b, (1, 0), (0, 1), 0
    while s: h = r // s; r, s, t, q, steps = s, r - h * s, q, (t[0] - h * q[0], t[1] - h * q[1]), steps + 1
    u, v = t; return ([a, b, r, 0, u, -v] if u >= 0 >= v else [a, b, r, 1, -u, v]), r, steps
rnd = random.Random(629); f, g = 1, 1
while g < 2 ** 63: f, g = g, f + g
pairs = [('the pair of the delivery', 2 ** 63 + 2, 2 ** 63 + 1), ('neighbours in 1, 1, 2, 3, 5, 8, …', g, f)]
pairs += [('drawn', rnd.randrange(2 ** 63, 2 ** 64), rnd.randrange(2 ** 63, 2 ** 64)) for _ in range(100)]
found = [witness(a, b) for _, a, b in pairs]
x = loom.many(sys.argv[1], check, [w for w, _, _ in found]); y = loom.many(sys.argv[1], euclid, [[a, b, r] for (_, a, b), (_, r, _) in zip(pairs, found)])
assert all(r[0] == '1' for r in x + y)
say = lambda n, s, p, q: print(f'{n:36}| Euclid {s} divisions, {q} work | certificate {p} work | Euclid pays {q / p:.2f} of it')
for i in (0, 1): say(pairs[i][0], found[i][2], x[i][1], y[i][1])
say('100 drawn pairs, in the middle', median(w[2] for w in found[2:]), median(r[1] for r in x[2:]), median(r[1] for r in y[2:]))
print('of the 100, the certificate is cheaper in', sum(p[1] < q[1] for p, q in zip(x[2:], y[2:])))
for size in (4, 8, 16, 32, 256, 1024):
    some = [(rnd.randrange(2 ** (size - 1), 2 ** size), rnd.randrange(2 ** (size - 1), 2 ** size)) for _ in range(30)]
    found = [witness(a, b) for a, b in some]
    x = loom.many(sys.argv[1], check, [w for w, _, _ in found]); y = loom.many(sys.argv[1], euclid, [[a, b, r] for (a, b), (_, r, _) in zip(some, found)])
    assert all(r[0] == '1' for r in x + y)
    say(f'30 drawn pairs of {size} binary digits', median(w[2] for w in found), median(r[1] for r in x), median(r[1] for r in y))
