# 0346, finite groups with certificates: what I expect, written first

Written before opening the author's proofs, checker, data and results. Read so far: file names, section titles, the first twenty lines of REPORT.md, READER.md and FREEZE.md, and edition 3's page.

## Words
Carrier {0..n-1}. A table T has n rows of n entries. An answer of the program is one value or a stop. A *wrong certificate* is one whose claim is false or whose witness does not witness it.

## What complete statements must say
1. **Shape.** n >= 1; exactly n rows, each a tuple of exactly n naturals below n (closure). A row that is a natural or a case, a short or long row, an entry that is a tuple, an entry >= n, all refused. Order 0: the empty table is no group (no identity); it must be refused or excluded in words. Order 1: ((0)) is a group and must be accepted.
2. **Identity.** T[0][x] = x = T[x][0] for all x. The label 0 for the identity is a normal form; the page must say that a group whose identity has another label is refused, and that relabelling loses nothing.
3. **Inverses.** For all x there is y with T[x][y] = 0 = T[y][x]. A one-sided test is sound only together with associativity.
4. **Associativity.** On all n^3 triples; or Light's test: if S generates the carrier (every element is a product of elements of S under a stated bracketing) then (xy)s = x(ys) for all x, y and all s in S suffices. The proof needs: the set of z with (xy)z = x(yz) for all x, y is closed under the product, and contains S. The empty generator list is right only for n = 1.
5. **Commutativity is not assumed.** S3, D8, Q8, A4 accepted; both (xy) and (yx) read in the right order.
6. **Isomorphism.** Both tables groups of the same order; f a list of n naturals below n, a bijection, f(xy) = f(x)f(y) on all pairs. f(0) = 0 follows. Two tables of different order: must be refused or answered by the order, and said so.
7. **Non-isomorphism.** An invariant is sound when every isomorphism keeps it: |{x : ord x = k}|. The program must itself compute both counts, or check claimed ones, and they must differ. Equal profiles prove nothing: smallest order with nonisomorphic groups of equal profile is 16 (C4xC4 and C2xQ8; also C4:C4). Orders below 16 with one profile per group: true for 1..15, needs an argument or a table.
8. **Element order.** Least k >= 1 with x^k = 0; k <= n. k = 0 must be refused, k > n gives count 0 on both sides.
9. **Number of groups** for n = 1..12: 1,1,1,2,1,2,1,5,2,2,1,5, total 24; pairs of distinct groups of the same order: 1+1+10+1+1+10 = 24.
10. **Soundness and completeness separately.** Accepts => true, for every admitted value (not only the panel). True and a right certificate => accepts. A "no" certificate exists exactly when profiles differ.
11. **What refusal means**: "this certificate does not prove it", never "not isomorphic".
12. **Conditions**: enough grant; the input's nesting and size within the reader's bounds.
13. **Proofs about the delivered program**: PROGRAM.json's definitions must be named and matched to the lemmas; a proof about group theory alone is not enough.

## Where I expect faults
- Program relies on a case Q-none falling through: out-of-range get, compare on wrong kinds. A generator witness whose parent points forwards or to itself; repeated elements; reach list shorter than n; empty generator list with n > 1.
- The no certificate accepted when the claimed counts differ but are not both checked, or when one table is not a group.
- Extra trailing components in tuples ignored (length not checked): harmless or not?
- Map longer than n; map not onto.
- Prices: a formula stated without its domain, or only a table presented as a law.
- Words: "type" for sort, "verdict PARTIAL", a visitor page with no working command, a path private to the author, a count that does not add up (19 of 336 actual runs).
- RUN.md may tell a visitor to run panel.py or actual.py, with imports or paths missing in the repository.
- Correct ones expected: group theory of the 24 groups, C4xC4 against C2xQ8.

## My checks
Own model of the statement; own exact price count per event from EDITION.md; exhaustive tables for n <= 3 (all 3^9 magmas with unit 0 among them, by batches), every loop of order 5 that is no group, hand-written bad shapes, bad maps, bad generators, bad counts; at least 100 answers compared on the evaluator by kind; grant exact and one less; planted fault at one site.
