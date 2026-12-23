# 0270 · expected, written before opening the author's scripts, tables and starts

Time (from date): 2026-12-23T04:17:46Z. Read so far: REPORT.md, EDITION.md (E3-a to E3-d), PROGRAM-INPUT.md. INFERENCE unless marked.

## Mathematics
1. Alternative. A solution and a contradiction exclude each other: 0 = yAz = d(yb), d > 0. One of them exists: if b is not in the column space over Q, some rational y kills A and not b; clear denominators. This is the classical rational Fredholm alternative (Kronecker-Capelli in rank form). So it is not new, and I expect the report should cite it.
2. Number bound. Take a nonsingular minor E = A_IJ of size s = rank A. Solution: Cramer on E, d = |det E|. Contradiction: y_r = det E, y_I = -A_rJ adj(E). Every entry is a minor of size s of [A|b], so at most s! M^s. Hadamard gives the sharper s^(s/2) M^s. Expected true. s! M^s grows with s since M >= 1, so min(m,n) may replace the unknown rank.
3. Prices from E3-b: Add u+v+3(M+1)+4p, Sub u+v+u+4p+2(M+1), Compare u+v+4+4p+[u=v]2M. The report's rows agree. With all widths <= B the largest is Add at 5B+3+4b(4B+4), so P(B) is that one. C per event <= max(B,3) if formed tuples have at most 2 fields.
4. Width B = a+k+b(t+1)+2: lanes hold at most t products, the cross add at most t+1. Expected right, with slack 2. The constants up to 5 need B >= 3; B >= 5 always.
5. Activation caps, derived by hand: products mn+m on the solution side, nm+m on the other, so Q = m(n+1). Vectors: m rows, b, z or y: m+2. Vector scans: entries plus m+2 end tests. eqn: input length, length of A, m+2 vector lengths, payload length, at most t equalities: m+5+t. All F_d in the table look like valid caps, also at m = 0 or n = 0. e_d needs the program text.
6. Counting multiplication: L+1 = 2^min(a,k) loop turns. So the price is exponential in the number of digits of the smaller factor. The report must say this in plain words; it appears only in L.
7. Capacity table: to be recomputed from the formulas alone. The claim "largest n certified by this inequality" needs monotony in n: true, all F_d, B and k grow with n.

## Runs
8. START-SOLUTION: truth.1, W 1502, C 101, 360 events. START-CONTRADICTION: truth.1, 2433, 157, 569. Same under both observers. With W and C exact: same end. With W-1: refusal at the last event on work. With C-1: refusal on construction at the last event that constructs, probably the final truth.1. With both: work is named.
9. The larger panel systems (W up to 36043) should fit into the evaluator. False certificates should end in truth.0, malformed ones in truth.0 or none, never in truth.1.

## Meaning
10. truth.1 says: this pool value is well formed and its certificate satisfies its equations. It does not say WHICH alternative holds: both start documents answer truth.1, one for a solvable and one for an unsolvable system. The reader has to look at the certificate's case number in the input. Expected main remark. Also: solution means rational solution, not integral.
11. truth.0 and none say nothing about the system. A cut says nothing.
12. Acceptance should imply a well-formed input if every scan checks length and every signed value. Suspects: the width of the input tuple, the pair (d,z), n when m = 0, extra rows, signed.1(0), y when n = 0.

## What I will check, and how
- Own runner around the reference evaluator. Rebuild the starts with other inputs. W, C, events from the evaluator's own records.
- Own direct check of A z = d b and yA = 0, yb != 0 on all of SYSTEMS, FALSE, SHAPES. Own certificates by fraction-free (Bareiss) elimination and minors, bounds by brute force on small systems.
- Systematic mutation of small accepted inputs (every node replaced by many wrong values) on the evaluator, against my own strict reading of the value contract.
- Own e_d from the program tree, own F_d counts from the evaluator's records, own capacity table.
- Plants: a wrong coefficient, a wrong price, a program without one test must each be noticed.

## Correction, appended 2026-12-23T04:41:05Z
Point 8 was wrong in one place. With both limits one below, the run stops on construction, not on work. The last event that constructs comes one event before the last event of the run, so the construction limit is met first.
