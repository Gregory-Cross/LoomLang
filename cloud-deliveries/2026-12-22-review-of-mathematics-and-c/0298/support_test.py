"""Second look at support.py by direct measurement. usage: python3 -B support_test.py [LARGEST_N=20]
1. Every layer is really put round 25 random words; the change of inv, maj, descents and cycle type is measured and compared with the law.
2. A witness for every partition of n <= LARGEST_N is judged by functions written here (cycle type from traces of powers).
3. Plants: the forgotten change of inv in growth, a wrong word, and a core without one of its needed steps must be seen."""
import random, sys
from collections import Counter
import support as s
def stat(w): return sum(1 for j in range(len(w)) for i in range(j) if w[i] > w[j]), sum(j for j in range(1, len(w)) if w[j] < w[j-1]), sum(w[j] < w[j-1] for j in range(1, len(w)))
def cycles(w):   # number of points with period exactly k, by iterating the map
    c = Counter()
    for v in range(len(w)):
        u = w[v]; k = 1
        while u != v: u = w[u]; k += 1
        c[k] += 1
    return tuple(sorted(k for k, m in c.items() for _ in range(m // k)))
def outer_length(w):   # length of the cycle through 0 if it also holds the greatest label
    u = w[0]; k = 1; top = u == len(w)-1
    while u != 0: u = w[u]; k += 1; top |= u == len(w)-1
    return k if top else None
def laws(plant=False):
    rnd = random.Random(298); wrong = tests = 0
    for name, (moves, L) in s.ops(plant).items():
        for (a, A, C, de), lay in moves.items():
            n = 0
            while n < 25:
                N = rnd.randint(1, 12); t = list(range(N)); rnd.shuffle(t); k = outer_length(t)
                if name == "+4" and (k is None or N < 2): continue
                n += 1; i, m, d = stat(t); w = s.apply(lay, tuple(t)); I, M, E = stat(w); tests += 1
                want = Counter(cycles(t)); 
                if name == "+4": want[k] -= 1; want[k+4] += 1
                else: want.update(name)
                wrong += not (I - M == i - m + A*N - a*d + C and E == d + de and Counter(cycles(w)) == +want and (len(name) > 1 or name == (3,) or outer_length(w)))
    return tests, wrong
def parts(n, top=None):
    top = top or n
    if n == 0: yield ()
    for p in range(min(n, top), 0, -1):
        for q in parts(n-p, p): yield q + (p,)
if __name__ == "__main__":
    print("layers measured, wrong:", laws(), "| plant (tests, wrong):", laws(True), flush=True)
    o = s.ops(); count = bad = 0
    for n in range(1, (int(sys.argv[1]) if len(sys.argv) > 1 else 20) + 1):
        for lam in parts(n):
            w = s.witness(lam, o); count += 1
            if w is None: bad += 1; print("no witness", lam); continue
            i, m, _ = stat(w); bad += not (i == m and cycles(w) == lam and len(w) == n)
    print("partitions", count, "bad", bad); w = list(s.witness((3, 4, 5), o)); w[0], w[1] = w[1], w[0]
    print("planted wrong word seen:", stat(w)[0] != stat(w)[1] or cycles(w) != (3, 4, 5))
