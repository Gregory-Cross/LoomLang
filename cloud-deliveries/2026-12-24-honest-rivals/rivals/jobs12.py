"""The twelve jobs: data at size n, answers, and the input in each form. No program here."""
import random, math
from loomkit import Case
from rivals import chain, bitsof, linked, tree
def word(n): return sum(1 << i for i in range(n) if (n - 1 - i) % 2 == 0)        # alternating, top digit 1
def data(job, n):
    return {"gcd": (3*n+1, n), "powmod": (3, n, 17), "isqrt": n*n+n, "digits10": 137*n+9, "ones": (word(n), n), "parity": (word(n), n), "testset": (word(n), n//2, n),
            "member": (sorted({*range(0, n, 2), n-1}), n-1, n), "reverse": [i % 7 + 1 for i in range(n)], "max": [(3*i+1) % n for i in range(n)],
            "dot": ([i % 7 + 1 for i in range(n)], [i % 5 + 1 for i in range(n)]), "lex": (word(n) & ~1, word(n) | 1, n)}[job]
def rnd(job, r):
    k = r.choice([1, 2, 3, 5, 8]); n = r.choice([4, 8, 16]); w = r.getrandbits(n); v = lambda: r.getrandbits(r.choice([1, 2, 4, 7]))
    if job == "powmod": m = r.randrange(2, 60); return (r.randrange(m), r.choice([0, 1, 2, 3, r.randrange(20)]), m)
    if job == "dot": xs = [v() for _ in range(k)]; return (xs, [v() for _ in xs])
    if job == "lex": return (w, r.choice([w, w ^ 1, w ^ 1 << n-1, r.getrandbits(n)]), n)
    if job == "member": s = r.sample(range(n), r.randrange(1, n)); return (s, r.randrange(n), n)
    return {"gcd": lambda: (r.randrange(1, 200), r.randrange(1, 200)), "isqrt": lambda: r.choice([r.randrange(20), r.randrange(3000)]), "digits10": lambda: r.choice([r.randrange(1, 12), r.randrange(1, 100000)]),
            "ones": lambda: (w, n), "parity": lambda: (w, n), "testset": lambda: (w, r.randrange(n), n), "reverse": lambda: [v() for _ in range(k)], "max": lambda: [v() for _ in range(k)]}[job]()
def answer(job, d):
    if job == "gcd": return math.gcd(*d)
    if job == "powmod": return pow(*d)
    if job == "isqrt": return math.isqrt(d)
    if job == "digits10": return linked([int(c) for c in reversed(str(d))])
    if job == "ones": return d[0].bit_count()
    if job == "parity": return d[0].bit_count() & 1
    if job == "testset": return (d[0] >> d[1] & 1, d[0] | 1 << d[1])
    if job == "member": return int(d[1] in d[0])
    if job == "reverse": return linked(d[::-1])
    if job == "max": return max(d)
    if job == "dot": return sum(x*y for x, y in zip(*d))
    if job == "lex": return (d[0] > d[1]) - (d[0] < d[1]) + 1
lo, hi = lambda x, k=None: chain(bitsof(x, k)), lambda x, k=None: chain(bitsof(x, k)[::-1])
def form(job, f, d):
    """the input value for a form; None if this job has no such form"""
    if job in ("ones", "parity"): return {"chain": lambda: lo(*d), "num+": lambda: (d[0], d[1] // 2), "tup": lambda: tuple(bitsof(*d))}[f]()
    if job == "powmod": return d if f == "num" else hi(d[1]) if f == "chain-e" else (lo(d[0]), hi(d[1]), lo(d[2]))
    if job == "gcd": return d if f == "num" else (lo(d[0]), lo(d[1]))
    if job == "isqrt": return d if f == "num" else hi(d, max(2, d.bit_length() + d.bit_length() % 2))
    if job == "digits10": return d if f == "num" else hi(d)
    if job == "testset" and f == "tup": return (tuple(bitsof(d[0], d[2])), d[1])
    if job == "testset": return d[:2] if f == "num" else (tree(bitsof(d[0], d[2])), hi(d[1], (d[2]-1).bit_length()))
    if job == "member": s, q, n = d; return {"bitmap": lambda: (tuple(int(i in s) for i in range(n)), q), "linked": lambda: (linked(s), q), "num": lambda: (sum(1 << i for i in s), q), "tup": lambda: (tuple(s), q)}[f]()
    if job in ("reverse", "max"): return tuple(d) if f == "tup" else linked(d)
    if job == "dot": return {"linked+chain": lambda: (linked(d[0]), linked([lo(y) for y in d[1]])), "linked2": lambda: (linked(d[0]), linked(d[1])), "tup": lambda: (tuple(d[0]), tuple(d[1]))}[f]()
    if job == "lex" and f == "tup": return tuple(tuple(bitsof(x, d[2])[::-1]) for x in d[:2])
    if job == "lex": return d[:2] if f == "num" else (hi(d[0], d[2]), hi(d[1], d[2]))
def show(v):
    if type(v) is int: return str(v)
    if type(v) is Case: return f"{v.name}.{v.index}({show(v.content)})"
    return "⟨" + ",".join(map(show, v)) + "⟩"
def reader(job, name):   # an answer in another form is turned back before it is compared
    def back(d):
        a = answer(job, d)
        if job == "testset" and name == "a tree, one path new": return (a[0], tree(bitsof(a[1], d[2])))
        return a
    return back
