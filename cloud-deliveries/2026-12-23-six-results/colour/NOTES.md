# Review of 0419, colourings without sums (with its corrected table in 0426)

Verdict: **PASS WITH NITS**. No wrong certificate is accepted; the statements are right and known. Patch for the texts: `fix.diff`.

## The claim
- SOURCE, the contributor (REPORT.md:1): "all eight lower certificates checked; both small impossibilities checked, Schur3 by complete cut composition"; REPORT.md:3: "No novel Schur or van der Waerden value, no general solver".
- INFERENCE, mine: for fixed n, r (and l), a generated program answers `color_result.0` exactly on the tuples that are r-colourings of 1..n without a+b=c in one colour (a=b counts), or without l equally spaced numbers in one colour; a second one answers `truth.1` only if there is no such colouring. With the given inputs: S(1..5) >= 1, 4, 13, 44, 160; W(2,3) > 8, W(2,4) > 34, W(2,5) > 177; S(3) <= 13; W(2,3) <= 9.
- The claim is not larger than what is shown. The upper bounds S(4), S(5), W(2,4), W(2,5) are cited, and called so (REPORT.md:13).

## Known mathematics
- S(r) is the largest n that can be coloured (1, 4, 13, 44, 160; Schur, Baumert, Exoo, Heule); other authors count the least n that cannot (2, 5, 14, 45, 161). W(r,l) is the least n that forces: 9, 35, 178. So S and W are off by one against each other; REPORT.md:13 says it. Weak Schur numbers (a<b; 2, 8, 23, 66) do not occur in the delivery.
- Nothing new, and none is claimed.
- My own search (`values.c`, all colourings up to the names of the colours): S(1..4) = 1, 4, 13, 44; weak 2, 8, 23; W(2,3) = 9, W(2,4) = 35, W(3,3) = 27. S(5) <= 160 and W(2,5) <= 178: not verified (a try at W(2,5) was stopped after some minutes, no answer).

## The proofs
- Lower (PROOFS.md:5-7): right. The hypothesis that works: the program's list of index tuples is the full list. n, r and that list are in the program, not in the input. The list is made by the generator; I read it back from the generated programs: length, ranges and patterns are exactly right in all 50 starts (8 different programs); one pattern block removed is noticed (`check.py`).
- Upper (PROOFS.md:11): right. "Number 1 has colour 0" is justified: the colours may be renamed and the pattern test does not see names. What is checked inside the program: the root is (0); each branch has depth < n and exactly r children; each child is the parent plus its own branch number; a leaf's three positions are in 1..depth, satisfy a+b=c (a=b allowed) or a<b<c, a+c=2b, and have one colour. No hypothesis missing; r >= 1 is used and stated.
- The 65 parts (UPPER-RESCUE.md:3): each program contains its own prefixes as literals; that the 167 prefixes cover everything is checked **outside** the programs. My check: no prefix extends another, and the measures 3^(14-length) add up to 3^13. A dropped prefix is seen. The count 167 = 2*83+1 alone would not show it.
- That is history now: the whole tree ran to the end in 0426, and here too (below), so S(3) <= 13 hangs on one run.
- Short programs (reflection, period; PROOFS.md:15): right. But the S5 part programs ask for 80 fields and the number 160 stands nowhere in them; "160" is only in the generator's map. Covered for all 6+3 parts by my check (2160 and 956 patterns, one input in all). The whole S5 and W5 programs do contain n and all patterns, and they ran.

## Wrong and right certificates
- INFERENCE plus finite check: `search.py` goes through all inputs that the upper program can tell apart (every field: number 0..n+2 or not a number; every tuple: length 0..max(3,r,n)+1 or no tuple), node by node with the children's result put in. 13 cases: Schur (n,r) = (1..2,1), (2..6,2), (4,3); steps (2..3,1), (4..6,2). Accepted exactly where the statement is true, and for every prefix. Four planted faults (prefix not compared, new colour not compared, sum not checked, depth < n+1) each give an accepted wrong certificate. The program for n=14 and that for n=13 differ in one literal, so the size is really in it.
- Lower program: all tuples for 15 small cases (lengths 0..n+1, colours 0..r and a wrong kind): 61389 inputs, 69 accepted, all four answers occur, all equal to my checker.
- S3 and W3 trees with random changes: 550, program = my checker (20 stay right and are accepted).
- On the evaluator, 43 of my own (`runs.txt`): e.g. S3 tree for n=13, W3 tree for n=8, first child twice, swapped children, leaf (0,1,1), empty prefix, S3 colouring wrapped or as classes, first field (0) instead of 0, last field 2^70, a batch with one part short or twice: all refused.
- RIGHT but refused (harmless, state the form): a tree with the colours renamed (root (1)); a leaf 9,5,1 (falling steps); colours named 1..3; classes instead of a tuple. A leaf b,a,c with a+b=c is accepted.
- Out of the stated range: n=0 accepts (), r=0 accepts a root without children (both statements true); l=4 for Schur gives a program that the evaluator refuses, so l=3 there is a hypothesis of the generator, not named in PROOFS.md.

## Runs on the evaluator of main (seed 20261223)
- 16 of the 58 whole runs: start bytes, answer, W, C, paid events and **record digest** equal to the table of 0426. The same with starts of my own building (other names, pool, key) and with my own interpreter `lang.py`: answer and price equal.
- 8 of the 75 part runs: start digest, answer, W, C, events equal; the record differs, since 0419 used an older evaluator (for example 24314417 bytes here, 24322378 there). Not a fault: REPORT.md:7 says so, and 0426 reran only the whole ones. A planted W+1 is seen.
- The three long ones, streamed (`big.txt`): S3-upper W 3347747 C 246078, record 2092873408 bytes; S5 403809 / 15726; W5 355043 / 14034. All digests equal to 0426.
- NOT RUN: the other 39 whole and 67 part runs. All 48 inputs of CERTIFICATES.json were judged by my checker: as claimed. All 75 file digests of OUTPUT_BINDINGS.json hold.

## Prices
- The bound W, C of PROOFS.md:22-23 is **true for all n, r, l >= 3**, not only measured. INFERENCE: each comparison costs at most Q(t), each indexed read 4+B, and the parts add up as written; equality at n=1, r=1 (70 = 70). It is claimed for in-range inputs, so also for refused ones: a refusal adds at most ceil(log2 M) literals `no`; that is <= 2B, while the first two patterns have indices of width 1 or a rest unpaid, which leaves at least 4(B-1) >= 2B for n >= 2. Tried on 3096 colourings, n <= 90, r <= 40: none above.
- PROOFS.md:24 "at most parent depth+1 comparisons" is **wrong by a factor 2**: `prefixeq` compares i with m, then the fields, so 2m+1 for depth m (measured 3, 5, 11, 27 for m = 1, 2, 5, 13). The O-bound after it stays true.
- Sums of the parts (3193598/235369/576407; 146519/6108/39795; 85610/3814/24604): right.

## Nits
1. PROOFS.md:24, the factor 2 (above). In `fix.diff`.
2. PROOFS.md:7 mixes S(k) and S(r) and does not say l=3 for Schur. In `fix.diff`.
3. VISITOR.md:8 and :16, REPORT.md:3: the full run is still "incomplete / UNKNOWN"; since 0426 it is done. In `fix.diff` (for a corrected copy, the delivered folder stays as it is).
4. PROPOSED: say in REPORT.md which certificate forms are refused though right (first colour 0, rising steps).
5. PROPOSED: a program that takes n and r in the input and returns them with the answer; now the answer `color_result.0` alone does not say what was shown, only the program does.

## Again
`python3 search.py DELIVERY`; `python3 check.py DELIVERY CORRECTED`; `python3 runs.py DELIVERY CORRECTED EVALUATOR 20261223 16` (and `0 0 big`, about 5 minutes); `cc -O2 values.c`. About a minute each alone. Their `e3.py`, `upper.py`, `witness.py` are imported (read first); their `model.py`, `native.py`, `final_audit.py` were not run.
