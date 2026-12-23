# My own table of division, written before the study's laws were opened

Rule I start from (owner's decision): for b not 0, the one pair (q, r) with
a = q*b + r and 0 <= r < |b|. For b = 0 the pair is (0, a).

Let |a| = Q*|b| + R in naturals, 0 <= R < |b|.

| a | b | R | q | r | example |
|---|---|---|---|---|---|
| >= 0 | > 0 | any | Q | R | 7/3 = (2, 1) |
| >= 0 | < 0 | any | -Q | R | 7/-3 = (-2, 1) |
| < 0 | > 0 | 0 | -Q | 0 | -6/3 = (-2, 0) |
| < 0 | > 0 | > 0 | -(Q+1) | b - R | -7/3 = (-3, 2) |
| < 0 | < 0 | 0 | Q | 0 | -6/-3 = (2, 0) |
| < 0 | < 0 | > 0 | Q+1 | abs(b) - R | -7/-3 = (3, 2) |
| 0 | not 0 | 0 | 0 (the plain zero) | 0 | 0/-3 = (0, 0) |
| >= 0 | 0 | - | 0 | a | 7/0 = (0, 7) |
| < 0 | 0 | - | 0 | a, **negative** | -7/0 = (0, -7) |

Small quotients: 1/-3 = (0, 1), where -Q is -0 and must be the plain zero; -1/3 = (-1, 2); -1/-3 = (1, 2).

The clash: the last row has a negative remainder. "Never negative" can only be
meant for b not 0. With b = 0 the identity a = q*b + r forces r = a for every q,
so a non-negative remainder there would break a = q*b + r. Keeping (0, a) and
the identity is the only reading that keeps both decisions; the sort of the
remainder must then be a signed integer and not a natural.

---
Added after opening the study: LAWS.md lines 5-11 give the same answer in every row
(its B-s, -k-1 and k+1 are my abs(b)-R, -(Q+1) and Q+1), and its last row is (0, a) for a of
any sign. The reader's twenty rows in reader/HAND.md agree as well. No difference.
