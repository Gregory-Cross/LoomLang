"""Twin of 18-sorting-network. The wires are a linked list (row of digits, rest), () at its end."""

def repeat(v, span, N):
    while True:
        if span < N:
            v = v | v << span
            span = span + span
        else:
            return v

def column(h, N):
    return repeat(((1 << h) - 1) << h, h + h, N)

def build(n, N, cols):
    while True:
        if n == 0:
            return cols
        n = n - 1
        cols = column(1 << n, N), cols

def at(cols, i):
    while True:
        if i == 0:
            return cols[0]
        cols = cols[1]
        i = i - 1

def put(cols, i, v):
    if i == 0:
        return v, cols[1]
    return cols[0], put(cols[1], i - 1, v)

def step(cols, i, j):
    a = at(cols, i)
    b = at(cols, j)
    return put(put(cols, i, a & b), j, a | b)

def valid(n, net, s, k):
    while True:
        if k == s:
            return True
        c = net[k]
        if len(c) == 2:
            i, j = c
            if i < j:
                if j < n:
                    k = k + 1
                    continue
        return False

def apply(cols, net, s, k):
    while True:
        if k == s:
            return cols
        c = net[k]
        cols = step(cols, c[0], c[1])
        k = k + 1

def bad(cols, n, mask, v):
    while True:
        if n < 2:
            return v
        a = cols[0]
        b = cols[1][0]
        cols = cols[1]
        n = n - 1
        v = v | a & (mask ^ b)

def find(mask, span, lo):
    while True:
        if span == 1:
            return lo
        half = span >> 1
        low = mask & (1 << half) - 1
        if low == 0:
            mask = mask >> half
            span = half
            lo = lo + half
        else:
            mask = low
            span = half

def answer(mask, N):
    if mask == 0:
        return 'sorting.0(⟨⟩)'
    return f'sorting.1({find(mask, N, 0)})'

def sorts(n, net, s):
    N = 1 << n
    cols = apply(build(n, N, ()), net, s, 0)
    return answer(bad(cols, n, (1 << N) - 1, 0), N)

def check(x):
    if len(x) == 2:
        n, net = x
        s = len(net)
        if n == n:
            if s == s:
                if valid(n, net, s, 0):
                    return sorts(n, net, s)
    return 'truth.0(⟨⟩)'

run = check

if __name__ == '__main__':
    import twin
    twin.main(globals(), __file__)
