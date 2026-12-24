"""Twin of 19-primes-below, the program for edition 4: the whole list is one long number."""

def repeat(v, span, n):
    while True:
        if span < n:
            v = v | v << span
            span = span + span
        else:
            return v

def strike(p, sq, n, a):
    return a ^ a & repeat(1, p, n - sq) << sq

def sieve(p, n, a):
    while True:
        sq = p * p
        if sq < n:
            q = p + 1
            if a & 1 << p == 0:
                pass
            else:
                a = strike(p, sq, n, a)
            p = q
        else:
            return a

def fold(a, h, n):
    while True:
        if h < n:
            m = repeat((1 << h) - 1, h + h, n)
            a = (a & m) + (a >> h & m)
            h = h + h
        else:
            return a

def count(n):
    if n > 2:
        return fold(sieve(2, n, (1 << n) - 4), 1, n)
    return 0

run = count

if __name__ == '__main__':
    import twin
    twin.main(globals(), __file__)
