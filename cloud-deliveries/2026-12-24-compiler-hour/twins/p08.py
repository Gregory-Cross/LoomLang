"""Twin of 08-prime-proof-tree. Edition 3 has no product: products and powers go by doubling, as there."""

def addmod(a, b, n):
    s = a + b
    if s < n:
        return s
    elif s == n:
        return 0
    return s - n

def mulstep(x, y, p):
    pp = p + p
    if pp > y:
        return y - p, x
    r = mulstep(x + x, y, pp)
    rest = r[0]
    if rest < p:
        return r
    return rest - p, r[1] + x

def mul(a, b):
    if a == 0:
        return 0
    if b == 0:
        return 0
    if a == 1:
        return b
    if b == 1:
        return a
    if a < b:
        return mulstep(b, a, 1)[1]
    return mulstep(a, b, 1)[1]

def mmstep(x, y, p, n):
    pp = p + p
    if pp > y:
        return y - p, x
    r = mmstep(addmod(x, x, n), y, pp, n)
    rest = r[0]
    if rest < p:
        return r
    return rest - p, addmod(r[1], x, n)

def mmul(a, b, n):
    if a == 0:
        return 0
    if b == 0:
        return 0
    if a == 1:
        return b
    if b == 1:
        return a
    if a < b:
        return mmstep(b, a, 1, n)[1]
    return mmstep(a, b, 1, n)[1]

def powstep(g, e, p, n):
    pp = p + p
    if pp > e:
        return e - p, g
    r = powstep(mmul(g, g, n), e, pp, n)
    rest = r[0]
    if rest < p:
        return r
    return rest - p, mmul(r[1], g, n)

def power(g, e, n):
    if e == 0:
        return 1
    if e == 1:
        return g
    if e == 2:
        return mmul(g, g, n)
    return powstep(g, e, 1, n)[1]

def prod(lim, acc, q, k):
    while True:
        if k == 0:
            return acc
        acc = mul(acc, q)
        if acc > lim:
            return 0
        k = k - 1

def rows(n, lim, g, fs, i, prev, acc, count):
    while True:
        if i < count:
            row = fs[i]
            if len(row) == 4:
                q, k, t, cert = row
                if q >= 0:
                    if k >= 0:
                        if t >= 0:
                            if q > prev:
                                if q < n:
                                    if k > 0:
                                        if k <= lim:
                                            if t > 0:
                                                if t <= lim:
                                                    if mul(q, t) == lim:
                                                        if prime(q, cert):
                                                            if power(g, t, n) != 1:
                                                                acc = prod(lim, acc, q, k)
                                                                if acc > 0:
                                                                    i = i + 1
                                                                    prev = q
                                                                    continue
            return False
        elif i == count:
            return acc == lim
        return False

def prime(n, cert):
    if n >= 0:
        if n > 1:
            kind, c = cert
            if not kind:
                if n == 2:
                    return len(c) == 0
                return False
            if n > 2:
                if len(c) == 2:
                    g, fs = c
                    if g >= 0:
                        if g > 1:
                            if g < n:
                                count = len(fs)
                                if count >= 0:
                                    if count > 0:
                                        lim = n - 1
                                        if rows(n, lim, g, fs, 0, 1, 1, count):
                                            return power(g, lim, n) == 1
    return False

def check(x):
    if len(x) == 2:
        n, (claim, c) = x
        if n >= 0:
            if not claim:
                if prime(n, c):
                    return 'prime.0(⟨⟩)'
            elif claim == 1:
                if n > 1:
                    if len(c) == 2:
                        a, b = c
                        if a >= 0:
                            if b >= 0:
                                if a > 1:
                                    if b > 1:
                                        if a < n:
                                            if b < n:
                                                if mul(a, b) == n:
                                                    return 'composite.0(⟨⟩)'
            else:
                if len(c) == 0:
                    return 'unknown.0(⟨⟩)'
    return 'truth.0(⟨⟩)'

run = check

if __name__ == '__main__':
    import twin
    twin.main(globals(), __file__)
