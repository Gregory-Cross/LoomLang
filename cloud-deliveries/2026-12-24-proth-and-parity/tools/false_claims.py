"""Random right, false and damaged inputs for both programs; each yes is checked against the mathematics,
and each right certificate must get its yes.
    python3 false_claims.py MEASURE_PY PROTH_PROGRAM ROWS_PROGRAM COUNT"""
import json, random, subprocess, sys, tempfile
M, PA, PB, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
def run(prog, data):
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False) as f: json.dump(data, f)
    return json.loads(subprocess.run([sys.executable, M, prog, f.name, '--W', '10000000', '--C', '1000000', '--kind', 'value',
                                      '--profile', 'a4-pair'], capture_output=True, text=True).stdout)['ending_line']
prime = lambda n: n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))
r = random.Random(20261224); bad = yes = missed = 0
for t in range(N):                                  # A: right ones, and each field damaged in turn
    e = r.randrange(1, 7); k = r.randrange(1, 2 ** e, 2); n = k * 2 ** e + 1; a = r.randrange(1, n)
    x = [n, k, e, a]
    if t % 3: x[r.randrange(4)] += r.choice([-1, 1, 2])
    if t % 7 == 0: x = r.choice([[n, k, e], [n, k, e, a, 1], [n, [k], e, a], 5])
    end = run(PA, x)
    right = x == [n, k, e, a] and prime(n) and pow(a, (n - 1) // 2, n) == n - 1
    missed += right and end != 'Result: 1'
    if end == 'Result: 1':
        yes += 1; n1, k1, e1, a1 = x
        bad += not (prime(n1) and n1 == k1 * 2 ** e1 + 1 and k1 % 2 == 1 and k1 < 2 ** e1 and 0 < a1 < n1 and pow(a1, (n1 - 1) // 2, n1) == n1 - 1)
    elif end != 'Result: 0': bad += 1               # A answers 1 or 0, nothing else
print(f'A: {N} inputs, {yes} yes, wrong {bad}, right ones without yes {missed}')
bad = yes = missed = 0
for t in range(N):                                  # B: random systems and random w, both kinds, some rows too wide
    n = r.randrange(0, 4); m = r.randrange(0, 4); rows = [r.getrandbits(n + 1 + (t % 5 == 0)) for _ in range(m)]
    kind = r.randrange(2); w = r.getrandbits(n if kind == 0 else m) if (n if kind == 0 else m) else 0
    end = run(PB, [n, rows, kind, w])
    sols = [x for x in range(2 ** n) if all(bin(q & x & (2 ** n - 1)).count('1') % 2 == q >> n & 1 for q in rows)]
    valid = all(q < 2 ** (n + 1) for q in rows)
    acc = 0
    for i, q in enumerate(rows):
        if w >> i & 1: acc ^= q
    missed += valid and ((kind == 0 and w in sols) or (kind == 1 and acc == 1 << n)) and 'linear' not in end
    if end == 'Result: linear.0(⟨⟩)': yes += 1; bad += not (valid and kind == 0 and w in sols)
    elif end == 'Result: linear.1(⟨⟩)': yes += 1; bad += not (valid and kind == 1 and not sols)
print(f'B: {N} inputs, {yes} yes, wrong {bad}, right ones without yes {missed}')
