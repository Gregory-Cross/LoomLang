"""second.py RESULTS.jsonl: the digits of dot/0444 against my own integers (no fractions, no series of theirs).
pi: Chudnovsky with a lower and an upper end; ln 2: 18 atanh(1/26) - 2 atanh(1/4801) + 8 atanh(1/8749); e: one integer over m!;
roots: isqrt at the decimal scale. mpmath is a third source. Also counts the terms, which predicts the width of each interval."""
import sys, json; from math import isqrt, factorial; import mpmath
G = 10**40
def pi(d):   # partial sums of Chudnovsky's alternating series bracket 1/pi
    T = 10**d*G; X = T*T; a = s = 0; lo = hi = None; k = 0; root = isqrt(10005*X)       # root <= sqrt(10005)*T < root+1
    num = 0; sums = []
    for k in range(d//14 + 6): sums.append(((-1)**k*factorial(6*k)*(13591409 + 545140134*k), factorial(3*k)*factorial(k)**3*640320**(3*k)))
    from fractions import Fraction as F
    A = sum(F(*x) for x in sums[:-1]); B = A + F(*sums[-1]); lo, hi = sorted((A, B))   # 1/pi = 12/640320^1.5 * sum
    # pi = 426880*sqrt(10005)/sum
    return F(426880*root, T)/hi, F(426880*(root+1), T)/lo
def ln2(d):
    T = 10**d*G; tot_lo = tot_hi = 0
    for c, q in ((18, 26), (-2, 4801), (8, 8749)):
        l = n = 0; k = 0; p = q
        while T//(p*(2*k+1)): l += T//(p*(2*k+1)); n += 1; k += 1; p *= q*q
        lo, hi = l, l + n + 2
        tot_lo += c*lo if c > 0 else c*hi; tot_hi += c*hi if c > 0 else c*lo
    return tot_lo, tot_hi, T
def e(d):
    m = 1
    while factorial(m) < 10**(d+40): m += 1
    P = sum(factorial(m)//factorial(k) for k in range(m+1)); Q = factorial(m); return P, P + 1, Q      # tail < 1/(m*m!) <= 1/m!
def mine(kind, d):
    D = 10**d
    if kind == 'sqrt2': return isqrt(2*D*D),
    if kind == 'phi': return (D + isqrt(5*D*D))//2,
    if kind == 'pi': a, b = pi(d); return int(a*D), int(b*D)
    a, b, T = ln2(d) if kind == 'log2' else e(d); return a*D//T, b*D//T
if __name__ == '__main__':
    mpmath.mp.dps = 260; m = dict(sqrt2=mpmath.sqrt(2), phi=(1+mpmath.sqrt(5))/2, pi=mpmath.pi, log2=mpmath.log(2), e=mpmath.e); bad = n = 0
    plant = 'plant' in sys.argv
    for r in map(json.loads, open(sys.argv[1])):
        k, d = r['kind'], r['digits']
        if k not in m or r['status'] != 'RETURN': continue
        fl, l, h, x, y = r['result']; x += plant; w = mine(k, d); third = int(mpmath.floor(m[k]*10**d)); S = 2**(4*(d+12)); n += 1
        ok = len(set(w)) == 1 and w[0] == x == y == third; bad += not ok
        cnt = lambda q: sum(1 for j in range(1, 4*d+100, 2) if j*q**j <= S)
        pred = {'pi': 16*(cnt(5)+2) + 4*(cnt(239)+2), 'log2': 2*(cnt(3)+2), 'e': sum(1 for j in range(1, 400) if factorial(j-1) <= S) + 2}.get(k, 1)
        nxt = str(int(mpmath.floor(m[k]*10**(d+6))))[-6:]
        if d == 100 or not ok: print(f"{k:6} {d} {'equal' if ok else 'DIFFERENT'}; width {h-l}, predicted from the number of terms {pred}; next six digits {nxt}{' (rounding to nearest would change the last place)' if nxt[0] >= '5' else ''}")
        assert h - l == pred
    print('values', n, 'different', bad)
