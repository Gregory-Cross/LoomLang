"""Twin of 16-proth-prime. The conditions of `check` and `gate` are all computed and joined with `&`, as in Loom."""

def mmul(a, b, n):
    return divmod(a * b, n)[1]

def powbin(a, e, n, r):
    while True:
        if e <= 0:
            return r
        if e == 1:
            return mmul(r, a, n)
        half = e >> 1
        if (e & 1) > 0:
            a, r = mmul(a, a, n), mmul(r, a, n)
        else:
            a = mmul(a, a, n)
        e = half

def power(a, e, n):
    return powbin(a, e, n, 1)

def strong(n, a):
    return power(a, (n - 1) >> 1, n) == n - 1

def gate(n, k, e, a, F):
    if (0 < e) & ((0 < k) & (((k & 1) == 1) & ((k < F) & ((n == k * F + 1) & ((0 < a) & (a < n)))))):
        return strong(n, a)
    return 0

def verify(n, k, e, a):
    return gate(n, k, e, a, 1 << e)

def check(x):
    if (len(x) == 4) & ((x[0] == x[0]) & ((x[1] == x[1]) & ((x[2] == x[2]) & (x[3] == x[3])))):
        return verify(x[0], x[1], x[2], x[3])
    return 0

def run(x):
    return int(check(x))

if __name__ == '__main__':
    import twin
    twin.main(globals(), __file__)
