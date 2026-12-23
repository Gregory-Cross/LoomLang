"""Is ONE test of the estimate enough in the division of a4_nat.c? All steps in small bases: every divisor D of N words with highest word
>= B/2, every remainder s < D, every next word u. The estimate g is capped at B-1, tested once, and at most one D is added back."""
import sys
def step(B, N, D, s, u, tests=1):
    q = (s * B + u) // D; w = lambda v, i: v // B ** i % B
    e, f = w(D, N - 1), w(D, N - 2); M = s * B + u
    t, t1, t2 = w(M, N), w(M, N - 1), w(M, N - 2)
    assert t <= e
    g = B - 1 if t == e else (t * B + t1) // e
    assert q <= g <= q + 2; r = t * B + t1 - g * e; assert 0 <= r
    first = g - q
    for _ in range(tests):
        if r < B and g * f > r * B + t2: g -= 1; r += e
    assert q <= g <= q + 1, "estimate"
    return first, g - q
n = [0, 0, 0]; back = 0
for B, N in ((2, 2), (4, 2), (8, 2), (16, 2), (2, 3), (4, 3), (8, 3), (2, 4), (4, 4)):
    for D in range(B ** N // 2, B ** N):
        for s in range(D):
            for u in range(B):
                f, l = step(B, N, D, s, u); n[f] += 1; back += l
print("steps", sum(n), "estimate too large by 0,1,2 before the test:", n, "added back after it:", back)
try:
    for D in range(32, 64):
        for s in range(D):
            for u in range(8): step(8, 2, D, s, u, 0)
    print("plant (no test): NOT NOTICED"); sys.exit(1)
except AssertionError as x: print("plant (no test): noticed:", x)
