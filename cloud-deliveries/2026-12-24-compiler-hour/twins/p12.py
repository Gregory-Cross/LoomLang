"""Twin of 12-irreducible-polynomial. A polynomial is a linked list (coefficient, rest), () at its end.
A coefficient is a pair, as in the Loom program: (0, m) is m and (1, m) is -m-1."""

def size(a):
    if not a[0]:
        return a[1]
    return a[1] + 1

def mixed(x, y):
    if x <= y:
        return 1, y - x
    return 0, x - y - 1

def zadd(a, b):
    if not a[0]:
        if not b[0]:
            return 0, a[1] + b[1]
        return mixed(a[1], b[1])
    if not b[0]:
        return mixed(b[1], a[1])
    return 1, a[1] + b[1] + 1

def zeq(a, b):
    if not a[0]:
        if not b[0]:
            return a[1] == b[1]
        return False
    if not b[0]:
        return False
    return b[1] == a[1]

def ladder(n, step, w):
    if step <= n:
        q, r = ladder(n, step + step, w + w)
        if step <= r:
            return q + w, r - step
        return q, r
    return 0, n

def nmul(a, b):
    if a == 0:
        return 0
    if b == 0:
        return 0
    return ladder(b, 1, a)[0]

def mulmix(x, y):
    if x == 0:
        return 0, 0
    return 1, nmul(x, y + 1) - 1

def zmul(a, b):
    if not a[0]:
        if not b[0]:
            return 0, nmul(a[1], b[1])
        return mulmix(a[1], b[1])
    if not b[0]:
        return mulmix(b[1], a[1])
    return 0, nmul(a[1] + 1, b[1] + 1)

def rem(n, d):
    if d <= n:
        r = rem(n, d + d)
        if d <= r:
            return r - d
        return r
    return n

def valid(a):
    if len(a) == 0:
        return True
    if len(a) == 2:
        if a[0][1] == a[0][1]:
            if valid(a[1]):
                if len(a[1]) == 0:
                    return not size(a[0]) == 0
                return True
    return False

def length(a):
    if len(a) == 0:
        return 0
    return 1 + length(a[1])

def top(a):
    while True:
        if len(a[1]) == 0:
            return a[0]
        a = a[1]

def monic(a):
    if valid(a):
        if len(a) == 0:
            return False
        if len(a[1]) == 0:
            return False
        return zeq(top(a), (0, 1))
    return False

def cons(a, b):
    if len(b) == 0:
        if size(a) == 0:
            return ()
    return a, b

def add(a, b):
    if len(a) == 0:
        return b
    if len(b) == 0:
        return a
    return cons(zadd(a[0], b[0]), add(a[1], b[1]))

def scale(a, b):
    if len(a) == 0:
        return ()
    if size(b) == 0:
        return ()
    return zmul(a[0], b), scale(a[1], b)

def mul(a, b):
    if len(a) == 0:
        return ()
    if len(b) == 0:
        return ()
    return add(scale(b, a[0]), cons((0, 0), mul(a[1], b)))

def eq(a, b):
    while True:
        if len(a) == 0:
            return len(b) == 0
        if len(b) == 0:
            return False
        if zeq(a[0], b[0]):
            a = a[1]
            b = b[1]
        else:
            return False

def shift(a):
    if len(a) == 0:
        return ()
    return add(cons(a[0], ()), mul(((0, 1), ((0, 1), ())), shift(a[1])))

def prime(p):
    if p == 2:
        return True
    if p == 3:
        return True
    if p == 5:
        return True
    return p == 3 + 4

def remint(a, p):
    r = rem(size(a), p)
    if not a[0]:
        return r
    if r == 0:
        return 0
    return p - r

def eisenlower(a, p):
    while True:
        if len(a[1]) == 0:
            return True
        if remint(a[0], p) == 0:
            a = a[1]
        else:
            return False

def eisen(f, p, s):
    if prime(p):
        if s == 0 or s == 1:
            if s == 0:
                g = f
            else:
                g = shift(f)
            if eisenlower(g, p):
                return not remint(g[0], nmul(p, p)) == 0
    return False

def res(a, p):
    if len(a) == 0:
        return ()
    return remint(a[0], p), res(a[1], p)

def nlist_eq(a, b):
    while True:
        if len(a) == 0:
            return len(b) == 0
        if len(b) == 0:
            return False
        if a[0] == b[0]:
            a = a[1]
            b = b[1]
        else:
            return False

def resvalid(a, p):
    if len(a) == 0:
        return True
    if len(a) == 2:
        if a[0] < p:
            return resvalid(a[1], p)
    return False

def natpoly(a):
    if len(a) == 0:
        return ()
    return (0, a[0]), natpoly(a[1])

def zeros(k):
    if k == 0:
        return ()
    return 0, zeros(k - 1)

def nonzero(a):
    while True:
        if len(a) == 0:
            return False
        if a[0] == 0:
            a = a[1]
        else:
            return True

def addmod(a, b, p):
    s = a + b
    if s < p:
        return s
    return s - p

def submod(a, b, p):
    if a < b:
        return a + p - b
    return a - b

def mmul(a, b, p):
    if b == 0:
        return 0
    return addmod(a, mmul(a, b - 1, p), p)

def step(r, d, t, c, p):
    if len(d) == 0:
        return ()
    return submod(c, mmul(t, d[0], p), p), step(r[1], d[1], t, r[0], p)

def fieldrem(f, d, p, k):
    if len(f) == 0:
        return zeros(k)
    r = fieldrem(f[1], d, p, k)
    return step(r, d, top(r), f[0], p)

def enum(f, p, k, n, d):
    if n == k:
        return nonzero(fieldrem(f, d, p, k))
    return digits(f, p, k, n, d, 0)

def digits(f, p, k, n, d, i):
    while True:
        if i == p:
            return True
        if enum(f, p, k, n + 1, (i, d)):
            i = i + 1
        else:
            return False

def irdegrees(f, p, n, k):
    while True:
        if k + k <= n:
            if enum(f, p, k, 0, ()):
                k = k + 1
            else:
                return False
        else:
            return True

def irred(f, p):
    if len(f) == 0:
        return False
    if len(f[1]) == 0:
        return False
    if resvalid(f, p):
        if top(f) == 1:
            return irdegrees(f, p, length(f) - 1, 1)
    return False

def factorsok(a, p):
    while True:
        if len(a) == 0:
            return True
        if len(a) == 2:
            if irred(a[0], p):
                a = a[1]
                continue
        return False

def factorprod(a):
    if len(a) == 0:
        return (0, 1), ()
    return mul(natpoly(a[0]), factorprod(a[1]))

def rowok(f, r):
    if len(r) == 2:
        p, fs = r
        if prime(p):
            if len(fs) == 0:
                return False
            if factorsok(fs, p):
                return nlist_eq(res(f, p), res(factorprod(fs), p))
    return False

def rowsok(f, s):
    while True:
        if len(s) == 0:
            return True
        if len(s) == 2:
            if rowok(f, s[0]):
                s = s[1]
                continue
        return False

def subset(a, k):
    while True:
        if k == 0:
            return True
        if len(a) == 0:
            return False
        s = length(a[0]) - 1
        if subset(a[1], k):
            return True
        if s <= k:
            a = a[1]
            k = k - s
        else:
            return False

def allallow(s, k):
    while True:
        if len(s) == 0:
            return True
        if subset(s[0][1], k):
            s = s[1]
        else:
            return False

def exclude(s, n, k):
    while True:
        if k + k <= n:
            if allallow(s, k):
                return False
            k = k + 1
        else:
            return True

def modular(f, s):
    if length(f) < 4 + 4:
        if len(s) == 0:
            return False
        if rowsok(f, s):
            return exclude(s, length(f) - 1, 1)
    return False

def main(x):
    if len(x) == 2:
        f, (claim, c) = x
        if monic(f):
            if not claim:
                if len(c) == 2:
                    if monic(c[0]):
                        if monic(c[1]):
                            if eq(f, mul(c[0], c[1])):
                                return 'answer.0(⟨⟩)'
            elif claim == 1:
                if len(c) == 2:
                    if eisen(f, c[0], c[1]):
                        return 'answer.1(⟨⟩)'
            else:
                if modular(f, c):
                    return 'answer.2(⟨⟩)'
    return '0'

run = main

if __name__ == '__main__':
    import twin
    twin.main(globals(), __file__)
