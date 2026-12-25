# Whole-number reason why every nonsquare d has a Pell certificate

**INFERENCE.** Let s be the unique whole number with s²<d<(s+1)².
It exists for every nonsquare natural d, and s≥1. Set (m,z,a)=(0,1,s);
the first convergent is (p,q)=(s,1), with previous (r,t)=(1,0).

Each step computes
    M=z*a-m,  Z=(d-M²)/z,  A=(s+M) div Z,
    (p,q,r,t) ← (A*p+r, A*q+t,p,q).
All divisions in Z are exact. The row to record is (M,Z,A).
The current bounds are 0≤m≤s, 1≤z≤s+m, a≥1,
az≤s+m<(a+1)z, and z divides d−m². They hold at zero.
Indeed az≥m (if z>m use a≥1; if z≤m use the strict floor bound),
M≤s, M≥0, and z divides d−M² since M≡−m modulo z.
Thus Z>0. The floor bound gives z≥s+1−M. If Z≥s+1+M,
then zZ≥(s+1)²−M²>d−M², impossible. Hence Z≤s+M.
Taking A by integer division restores all the bounds.

In addition every positive-index row is reduced: M+Z>s.
This follows from z≤M+m≤M+s, since za=M+m and a≥1.
If Z≤s−M, then zZ≤(s+M)(s−M)<d−M², a contradiction.
Therefore 1≤M≤s (M=0 would violate Z≤s+M and M+Z>s).
A positive row with Z=1 must have M=s and A=2s.

There are at most N=2s² pairs (M,Z) in the rectangle
1≤M≤s, 1≤Z≤2s; A is determined by the pair.
The N+1 positive-index pairs cannot all be different.
The successor of a reduced pair is injective on these reached rows:
from (M,Z), recover the previous z from z Z=d−M².
The previous a is uniquely (s+M) div z, since m+M=za,
m≤s and m+z>s. Then previous m=za−M.
Consequently a repeat at i<j, i≥1, can be moved backwards until
state 1 repeats at index j−i+1. Its two predecessors (state 0
and state j−i) have z=1 by z Z=d−M² (both share the same
M,Z>0). State j−i is a positive-index row, so equals (s,1,2s).
Take the first positive index L with z=1: L≤j−i≤N.
All preceding positive rows have z>1. This is precisely the
one full period requested by the program; the next row after
(s,1,2s) is the first row again.

With convergents numbered i=0,1,…, the integral determinant
p_i*t_i−r_i*q_i=(-1)^(i+1) alternates, and the integral identity
p_i²−d q_i²=(-1)^(i+1) z_(i+1) follows by substituting the two
convergent recurrences into the base identities. At i=L−1 it is
+1 if L is even and −1 otherwise. In the odd case the integer
pair (2p²+1,2pq) has norm +1; it is also the convergent at
i=2L−1. No earlier index can have +1: before L the next
denominator is >1; if L odd the first endpoint has −1, and
the same interior denominators repeat in the second period.
The existing integer continued-fraction minimality argument
says every positive norm-one solution is a convergent, and
the denominators (and numerators) do not decrease, so this
first hit is the least. This is a separate theorem, not a
search that checks all smaller whole numbers.

**SOURCE.** The recurrence and its bounds and norm identities
are in LoomE3/Programs/Pell.lean (floorInvariant, floorExact,
normSign, solutionIndex, firstHit_minimal); the period endpoint,
parity, answer and leastness are in Shelf/Pell/Period.lean
(dataRepeat, indexNorm, firstIndex, answerIndex, acceptedSmallest,
checkedAnswerSmallest). The new step is the finite pair/injective
predecessor return proof and construction of the actual checked
rows. No real numbers, floating point, rational approximation
or assumption that the continued fraction has already repeated
is needed.

**Program evidence.** Offer (d,x,y,0,s,period) where period
contains rows 1 through L exactly once, and (x,y) is the
answer above. The input's mode 0 means +1. The existing
conditional theorem for the program checks exactly this
row predicate and answer, so the constructed rows establish
existence of a positive allowance and a normal yes, once
the actual source acceptance join is checked.
