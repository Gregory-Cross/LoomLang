"""The formulas and side claims of DIVISION-PRICE.md at every pair of widths up to 700, in exact integers."""
bits = lambda v: max(1, v.bit_length()); n = 0; worst = 0; least = None
for a in range(1, 701):
    for b in range(1, a + 1):
        B, K, p, R = b + 1, a - b + 1, bits(2 * (a + b + 2)), a + 4; N = 2*B + 2*K*(3*B + 1) + 2*b + 3; T = B + 8*p; w = a + b + R + T + N; old = 8*a*(b + 1) + 2*R
        assert N == 6*K*B + 2*K + 4*B + 1 and R == 3 + K + b and w == 2*(a + b) + 5 + 8*p + N
        assert old - N == 2*K*B + 8*B*B - 18*B + 3 > 0 and 2*(B + a*(3*B + 1) + b) + 3 == N + 2*(b - 1)*(3*b + 4)
        for v in (K - 1, max(b, 2), a - 1, K, b, R, 13, 11): assert v < 2**p
        assert p >= 4 and 23*w <= 64*N and (23*w == 64*N) == (a == 1) and 19*w <= 64*(N - 2*K*B)
        assert w - N <= 4*(a + b) + 33 and N - 5*(a + b) - 13 == 3*(2*B - 1)*(K - 1)
        n += 1
print("formulas:", n, "pairs of widths, no difference")
for a, b in ((32, 32), (33, 32), (64, 1), (64, 32), (64, 64), (65, 64), (128, 1), (128, 64), (128, 128), (129, 128)):
    B, K, p = b + 1, a - b + 1, bits(2*(a + b + 2)); N = 6*K*B + 2*K + 4*B + 1; print("a=%d b=%d K=%d p=%d gamma=%d w=%d" % (a, b, K, p, N, 2*(a + b) + 5 + 8*p + N))
