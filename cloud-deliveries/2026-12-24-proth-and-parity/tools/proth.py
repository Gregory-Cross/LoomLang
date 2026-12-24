"""Proth primes n = k*2^e + 1 (k odd, k < 2^e) of a given number of digits, a witness a,
and, for the same n, a certificate tree in the input form of program 08.
    python3 proth.py DIGITS            prints one JSON line: digits, n, k, e, a, input for A, input for 08"""
import json, sys

def mr(n):                                   # Miller-Rabin with 40 fixed bases: only to pick n, the programs decide
    if n < 2: return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in range(2, 42):
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

def factor(m):                               # trial division; k is small here
    f, p = {}, 2
    while p * p <= m:
        while m % p == 0: f[p] = f.get(p, 0) + 1; m //= p
        p += 1
    if m > 1: f[m] = f.get(m, 0) + 1
    return f

def tree(n, fs=None):                        # the certificate of program 08 (examples/08-prime-proof-tree/README.md)
    if n == 2: return {"leaf": True}
    fs = fs or factor(n - 1)
    g = next(g for g in range(2, n) if all(pow(g, (n - 1) // q, n) != 1 for q in fs))
    return {"g": g, "factors": [{"q": q, "k": k, "t": (n - 1) // q, "proof": tree(q)} for q, k in sorted(fs.items())]}

def find(digits, start):
    """The first odd k >= start, and for it each e with n of the given digits, such that n = k*2^e+1 is prime."""
    k = start | 1
    while True:
        for e in range(1, 4 * digits):
            n = k * 2 ** e + 1
            if len(str(n)) > digits: break
            if len(str(n)) == digits and k < 2 ** e and mr(n):
                a = next(a for a in range(3, n) if pow(a, (n - 1) // 2, n) == n - 1)
                return n, k, e, a
        k += 2

if __name__ == "__main__":
    d = int(sys.argv[1])
    n, k, e, a = find(d, start=10 ** (d // 5) + 1)    # k of about a fifth of the digits, by rule, not by hand
    fs = factor(k); fs[2] = fs.get(2, 0) + e
    print(json.dumps({"digits": d, "n": n, "k": k, "e": e, "a": a, "A": [n, k, e, a],
                      "lucas": {"question": {"n": n, "claim": "prime"}, "evidence": {"proof": tree(n, fs)}}}))
