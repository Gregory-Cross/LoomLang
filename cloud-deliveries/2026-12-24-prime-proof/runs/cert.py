"""Certificates for program 08, as Lean values. usage: python3 -I cert.py N ... (primes only; factors by trial division)"""
import sys
def factor(m):
    r, p = [], 2
    while p * p <= m:
        k = 0
        while m % p == 0:
            m //= p; k += 1
        if k: r.append((p, k))
        p += 1
    return r + ([(m, 1)] if m > 1 else [])
def cert(n):
    if n == 2:
        return ".case ⟨\"pcert\", 2⟩ 0 .empty"
    f = factor(n - 1)
    g = next(g for g in range(2, n) if pow(g, n - 1, n) == 1 and all(pow(g, (n - 1) // q, n) != 1 for q, _ in f))
    rows = ", ".join(f".tuple [.nat {q}, .nat {k}, .nat {(n - 1) // q}, {cert(q)}]" for q, k in f)
    return f".case ⟨\"pcert\", 2⟩ 1 (.tuple [.nat {g}, .tuple [{rows}]])"
if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(cert(int(a)))
