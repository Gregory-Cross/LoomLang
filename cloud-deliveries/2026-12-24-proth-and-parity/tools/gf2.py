"""Binary equations: a finder by elimination, and random systems.
A row is a number: bit j (j < n) is the coefficient of x_j, bit n the right side.
    find(n, rows)  -> (0, w): w a solution, bit j the value of x_j
                   -> (1, w): w chooses rows, bit i for row i, whose sum is the equation 0 = 1
    python3 gf2.py N M SEED KIND    one input [n, rows, kind, w] for the program; KIND sat or unsat"""
import json, random, sys

def find(n, rows):
    piv = {}                                    # pivot column -> (row, which input rows were added into it)
    for i, r in enumerate(rows):
        used = 1 << i
        for c in sorted(piv, reverse=True):
            if r >> c & 1:
                r ^= piv[c][0]; used ^= piv[c][1]
        low = r & ((1 << n) - 1)
        if low == 0:
            if r >> n & 1:
                return 1, used                  # these rows add up to 0 = 1
            continue
        c = low.bit_length() - 1
        for d in piv:                           # keep the pivot column clear in the others
            if piv[d][0] >> c & 1:
                piv[d] = (piv[d][0] ^ r, piv[d][1] ^ used)
        piv[c] = (r, used)
    w = 0
    for c, (r, _) in piv.items():               # free unknowns 0; each pivot row then fixes its unknown
        w |= (r >> n & 1) << c
    return 0, w

def check(n, rows, kind, w):                    # the mathematics, directly, for testing the finder
    if kind == 0:
        return w < 2 ** n and all(bin(r & w & ((1 << n) - 1)).count("1") % 2 == r >> n & 1 for r in rows)
    acc = 0
    for i, r in enumerate(rows):
        if w >> i & 1: acc ^= r
    return w < 2 ** len(rows) and acc == 1 << n

def system(n, m, seed, kind):
    rnd = random.Random(seed)
    x = rnd.getrandbits(n)
    rows = []
    for _ in range(m):
        c = rnd.getrandbits(n)
        rows.append(c | (bin(c & x).count("1") % 2) << n)
    if kind == "unsat":                         # replace the last row by a sum of others with the right side flipped
        acc = 0
        for i in range(m - 1):
            if rnd.getrandbits(1): acc ^= rows[i]
        rows[-1] = acc ^ (1 << n)
    return rows

if __name__ == "__main__":
    n, m, seed, kind = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    rows = system(n, m, seed, kind)
    k, w = find(n, rows)
    assert check(n, rows, k, w) and k == (kind == "unsat")
    print(json.dumps([n, rows, k, w]))
