"""Finite grow/rescan calculation for G(n), not a backend table model."""
from fractions import Fraction
from math import isqrt


SIZES = (1, 8, 16, 64)
LOAD = (Fraction(1,2), Fraction(3,4), Fraction(1,1))
LIMIT = 130
RECORD = 65


def limit(c, a):
    return max(1, c * a.numerator // a.denominator)


def analytic(n, initial, fraction):
    seeds = isqrt(n-1) + 3
    c1 = initial
    while seeds+1 > limit(c1, fraction):
        c1 *= 2
    return seeds+n > limit(c1, fraction)


def enumerate_events(n, initial, fraction):
    seeds = isqrt(n-1) + 3
    c, count, occurred = initial, 0, False
    for i in range(seeds+n):
        while count == limit(c, fraction):
            c *= 2
            occurred |= i > seeds
        count += 1
    return occurred


def main():
    print('initial\tload\tminimum_n\tG(65)_resizes_after_first')
    for c in SIZES:
        for a in LOAD:
            yes = []
            for n in range(1, LIMIT+1):
                v = analytic(n, c, a)
                assert v == enumerate_events(n, c, a), (n,c,a)
                if v:
                    yes.append(n)
            assert RECORD in yes
            print(c, a, yes[0], 'yes', sep='\t')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
