"""Own lister, written from DEFINITION.md alone (before lister.py was opened). A tree is a nested tuple with de Bruijn levels.
usage: enum0383.py            prints recurrence and listed counts, sizes 1..5; size 6 by streaming
The four closed one-site forms are NOT named in DEFINITION.md (it names five labels but T_b(1)=4+b); my reading is in CLOSED."""
import sys
from functools import lru_cache
CLOSED = [("lit", "0"), ("lit", "1"), ("lit", "2"), ("lit", "e")]   # a guess; see EXPECTED.md
UNARY = [lambda x: ("tuple", x), lambda x: ("length", x), lambda x: ("case", 0, x), lambda x: ("case", 1, x)] + \
        [lambda x, o=o: ("rep", o, x) for o in ("add", "sub", "compare")]
BINARY = [lambda x, y, o=o: ("prim", o, x, y) for o in ("add", "sub", "compare")] + [lambda x, y: ("get", x, y), lambda x, y: ("tuple", x, y)]
@lru_cache(None)
def T(b, n):
    if n < 1: return 0
    if n == 1: return 4 + b
    return 7 * T(b, n-1) + sum(5*T(b, i)*T(b, n-1-i) + T(b, i)*T(b+1, n-1-i) for i in range(1, n-1)) + \
        sum(T(b, i)*T(b+1, j)*(2*T(b, n-1-i-j) + T(b+1, n-1-i-j)) for i in range(1, n-2) for j in range(1, n-1-i))
def A(n): return T(1, n) + 2*T(1, n-2) + T(1, n-3)
memo = {}
def trees(b, n):
    if n < 1: return []
    if (b, n) not in memo: memo[b, n] = list(gen(b, n))
    return memo[b, n]
def gen(b, n):
    if n < 1: return
    if n == 1:
        yield from CLOSED
        for v in range(b): yield ("var", v)
        return
    for x in trees(b, n-1):
        for f in UNARY: yield f(x)
    for i in range(1, n-1):
        for x in trees(b, i):
            for y in trees(b, n-1-i):
                for f in BINARY: yield f(x, y)
            for y in trees(b+1, n-1-i): yield ("let", x, y)
    for i in range(1, n-2):
        for j in range(1, n-1-i):
            k = n-1-i-j
            for q in trees(b, i):
                for a in trees(b+1, j):
                    for z in trees(b, k): yield ("of", q, ((0, a),), z); yield ("of", q, ((1, a),), z)
                    for z in trees(b+1, k): yield ("of", q, ((0, a), (1, z)), None)
def core(n):
    for t in gen(1, n): yield ("main", t)
    for t in gen(1, n-2): yield ("plain", t); yield ("rule1", t)
    for t in gen(1, n-3): yield ("rule2", t)
if __name__ == "__main__":
    for n in range(1, 7):
        if n < 6: l = list(core(n)); print(n, "recurrence", A(n), "listed", len(l), "distinct", len(set(l)))
        else: print(n, "recurrence", A(n), "streamed", sum(1 for _ in core(n)))
