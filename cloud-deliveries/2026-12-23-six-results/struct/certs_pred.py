"""certs_pred.py: the four invariants, written from the words of PROOFS.md lines 6-9; no price, no program."""
N = lambda x: type(x) is int; T = lambda x, j: type(x) is tuple and len(x) == j
def lst(x):
    while x != ():
        if not T(x, 2): return False
        x = x[1]
    return True
def isq(x): return T(x, 2) and lst(x[0]) and lst(x[1]) and not (x[0] == () and x[1] != ())
def spine(h):  # true rank from the shape alone
    r = 0
    while h: r += 1; h = h[3]
    return r
def keys(h, i): return [] if h == () else keys(h[i], i) + [h[0]] + keys(h[i + 1], i)
def shape(h, j, i): return h == () or T(h, j) and shape(h[i], j, i) and shape(h[i + 1], j, i)
def ish(h):
    def f(h): return h == () or N(h[0]) and N(h[1]) and h[1] == spine(h) and spine(h[2]) >= spine(h[3]) and all(k >= h[0] for k in keys(h[2], 2) + keys(h[3], 2)) and f(h[2]) and f(h[3])
    return shape(h, 4, 2) and all(map(N, keys(h, 2))) and f(h)
def tall(h): return 0 if h == () else 1 + max(tall(h[3]), tall(h[4]))
def ism(h):
    if not shape(h, 5, 3): return False
    k = keys(h, 3)
    def f(h): return h == () or N(h[2]) and h[2] == tall(h) and abs(tall(h[3]) - tall(h[4])) <= 1 and f(h[3]) and f(h[4])
    return all(map(N, k)) and all(a < b for a, b in zip(k, k[1:])) and f(h)
def iss(h): return ism(h) and all(v == 1 and N(v) for v in vals(h))
def vals(h): return [] if h == () else vals(h[3]) + [h[1]] + vals(h[4])
