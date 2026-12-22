"""Bounded value-only model; no implementation integration or fault simulations."""
import random

B = 1 << 32


def words(n):
    result = []
    while n:
        n, limb = divmod(n, B)
        result.append(limb)
    return result or [0]


def value(xs):
    val = 0
    for x in reversed(xs):
        assert 0 <= x < B
        val = B * val + x
    return val


def canonical(xs):
    assert xs
    return len(xs) == 1 or xs[-1] != 0


def norm(xs):
    while len(xs) > 1 and xs[-1] == 0:
        xs.pop()
    return xs


def school(xs, ys):
    result = [0] * (len(xs) + len(ys))
    for i, x in enumerate(xs):
        carry = 0
        for j, y in enumerate(ys):
            v = result[i+j] + x*y + carry
            assert 0 <= v < B*B
            carry, result[i+j] = divmod(v, B)
        assert result[i+len(ys)] == 0
        result[i+len(ys)] = carry
    return norm(result)


def binary_prefix(n, d):
    assert d > 0
    q, r, prefix = 0, 0, 0
    rounds, subtracts = 0, 0
    for bit in reversed(range(width(n))):
        x = (n >> bit) & 1
        prefix = 2*prefix + x
        candidate = 2*r + x
        assert 0 <= candidate < 2*d
        choose = int(candidate >= d)
        r = candidate - (d if choose else 0)
        q = 2*q + choose
        rounds += 1
        subtracts += choose
        assert prefix == q*d + r and 0 <= r < d
    return q, r, rounds, subtracts


def one_word(xs, d):
    assert 0 < d < B
    r, out = 0, []
    for x in reversed(xs):
        combined = r*B + x
        assert 0 <= combined < B*B
        z, r = divmod(combined, d)
        assert 0 <= z < B and 0 <= r < d
        out.append(z)
    return value(norm(list(reversed(out)))), r


def width(n):
    return max(1, n.bit_length())


def check(panel, pairs):
    counts = dict(pairs=0, mul=0, positive_div=0, zero_div=0,
                  one_word_div=0, short=0, funded_arm=0,
                  bit_rounds=0, subtraction_branches=0, exact_mul_enclosure=0)
    for n, d in pairs:
        counts['pairs'] += 1
        xs, ys = words(n), words(d)
        assert canonical(xs) and canonical(ys)
        assert value(xs) == n and value(ys) == d
        zs = school(xs, ys)
        assert canonical(zs) and len(zs) <= len(xs) + len(ys)
        xy = value(zs)
        assert xy == n*d
        counts['mul'] += 1
        a, b = width(n), width(d)
        m = max(a,b)
        p = width(2*(a+b+2))
        R = a+b
        w = a+b+R+8*p+2*(a*b+R)
        S = {1,m} if min(a,b)==1 else {a+b-1,a+b}
        c = width(xy)
        assert c in S and 1 <= c <= R and w > 0
        counts['exact_mul_enclosure'] += len(S)==1
        for C in (0, max(0,c-1), c):
            D = {max(0,s-C) for s in S}
            assert max(0,c-C) in D
        if d==0:
            counts['zero_div'] += 1
            # Page's separate result convention, not Python's division by zero.
            assert (0,n) == (0,value(xs)) and a+b+4>0
            continue
        counts['positive_div'] += 1
        q,r,rounds,subtracts = binary_prefix(n,d)
        assert (q,r)==divmod(n,d)
        counts['bit_rounds'] += rounds
        counts['subtraction_branches'] += subtracts
        if d<B:
            counts['one_word_div'] += 1
            assert one_word(xs,d)==(q,r)
        K,L=max(1,a-b+1),min(a,b)
        R=3+K+L
        c=3+width(q)+width(r)
        assert 5 <= c <= R
        if a<b:
            counts['short'] += 1
            w=a+b+R+8*p+2*R
            assert q==0 and r==n and c==a+4
        else:
            counts['funded_arm'] += 1
            w=a+b+R+(b+1+8*p)+8*a*(b+1)+2*R
            lo, hi = (a+4,a+4) if b==1 else (5,R)
            assert lo<=c<=hi
            for C in (0,max(0,c-1),c):
                assert max(0,lo-C)<=max(0,c-C)<=max(0,hi-C)
        assert w>0
    print(panel,counts)


if __name__ == '__main__':
    check('exhaustive-small',((n,d) for n in range(64) for d in range(64)))
    rand = random.Random(24320261222)
    def pair():
        a,b=rand.randint(1,96),rand.randint(1,96)
        return rand.getrandbits(a),rand.getrandbits(b)
    check('seeded-regular',(pair() for _ in range(512)))
    print('OK healthy values only; estimate corrections: not measured')
