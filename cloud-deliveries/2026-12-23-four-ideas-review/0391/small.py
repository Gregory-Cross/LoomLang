"""Question 3: is the table ever longer than I + C bytes? Smallest cases of two families, then the real run.
Usage: small.py EVALUATOR STUDY_DIR"""
import itertools, json, sys
import own, real
A = [chr(c) for c in range(33, 127) if chr(c) not in '"\\eoz']
def back(k):      # k naturals and one tuple over them in the pool; the entry reads it: price 2 / 0
    names = list(itertools.islice(itertools.chain(A, map("".join, itertools.product(A, A))), k))
    pool = {n: i + 1 for i, n in enumerate(names)}; pool["zz"] = ["tuple", names]
    return real.start("k", {"r": ["local", "d.p"]}, pool, "zz")
def size(doc): return len(json.dumps(doc, separators=(",", ":")).encode())
def back_table(k): return len(own.table({**{i: ("n", str(i + 1)) for i in range(k)}, k: ("t", list(range(k)))}, [k]))
k = next(k for k in range(1, 5000) if back_table(k) > size(back(k)))
L, S, C, W, I, today, _ = real.judge("back%d" % k, back(k)); print("table %d > start %d, price %d/%d; one fewer: %d <= %d" % (L, I, W, C, back_table(k - 1), size(back(k - 1))))
assert L > I + C and L == back_table(k)
def fam(d, j):
    doc = real.start("s", {"r": ["call", "l", ["a", "b"]], "a": real.lit("k"), "b": real.lit("one")}, {"k": d, "one": 1}, extra={"l": {"parameters": ["k", "x"], "root": "r", "sites": real.loop(j)}}.items())
    return 25 + d + sum(7 + j + j * len(str(i)) for i in range(d)) + len(str(d)), size(doc) + d * (j + 3) + 2 + sum(max(1, x.bit_length()) for x in range(d))
d, j = min(((d, j) for d in range(1, 80) for j in range(1, 80) if fam(d, j)[0] > fam(d, j)[1]), key=lambda p: p[0] * p[1])
print("forming family: smallest d*j with table > I + C is d=%d j=%d: %d > %d" % ((d, j) + fam(d, j))); real.sharp(d, j)
for e in (6, 12, 50, 200):   # exact by the formula checked above, for large d
    d = 10 ** e; j = (e * 10 // 3) ** 2; import math
    ids = sum(9 * 10 ** (i - 1) * i for i in range(1, e + 1)) + 1   # digits of 0..10^e-1
    lead = j * ids + d * (8 + j); lo = d * (j + 3); print("d=10^%d j=%d: table/(S log10 S) = %.3f (S from C with digits of k)" % (e, j, lead / ((lo + d * math.ceil(e * 3.33)) * (e + math.log10(j)))))
n = "n" * 2000; doc = real.doubling(100); q = doc["program"]["definitions"]["l"]["sites"]   # a loop that wraps in one long-named choice
doc["start"] = "names"; doc["declarations"] = [[n, 1]]; q["t"] = ["case", n, 0, "t0"]; del q["t1"]
r = real.judge("names", doc); print("the names of the 100 bodies hold %d bytes; I + C = %d" % (100 * len(n), r[4] + r[2]))
print("planted: with a bound of I + C the first case is", "caught" if L > I + C else "NOT caught")
