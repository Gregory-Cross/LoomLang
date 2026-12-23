# 0330 Largest matchings and Hall certificates: PASS WITH NITS

The program and both proofs are right. Faults, all outside the program:
1. FIRST-EXAMPLE.md:72 sends the reader to RESULTS.md. There is no such file; REPORT.md and PRICES.md are meant.
2. fixtures.py:110 and :143: every refused test uses the sparse form (289 of 289). No refusal of a dense input was tested. So the author's tests don't notice when the dense edge test is taken away, and then "largest matching" is answered for the empty matching on one edge.
3. No refused test depends on the edge test of the Hall kind (an edge from S to a vertex outside T), in either form. Without that test the answer "no complete matching" comes for a single edge. READER.md traces this case by hand; nobody ran it.
4. REPORT.md:36 gives the counts of refusals without saying 2 and 3.
`0330.patch` corrects 1 and 4. `GAP-INPUTS.jsonl` has 13 inputs, in the form of GRAPHS.jsonl, that close 2, 3 and the smaller gaps below.

## Is it right?
Yes. INFERENCE, from my own proof in EXPECTED.md and the searches below.
- `largest-matching`: the certificate's edges form a matching of the graph in the input, and no matching has more edges. The marked vertices are a smallest cover.
- `no-complete-matching`: no matching meets every **left** vertex. It says nothing about the right side. The name of the answer doesn't show this; the pages say it.
- The answer holds for the graph written in the input. It doesn't carry the graph, the size or the matching.

PROOFS.md, line by line: no wrong step, no gap in the proof of truth. The completeness part (alternating paths) is right too. PRICE-PROOF.md: I checked each tariff against the bound max(5B+3+4P, 4B+4+4P, 2B+3); it holds. My own count gives the same seven constants 805, 128, 60, 22, 135, 28, 141.

Where my EXPECTED.md was wrong: I expected `mark <= 1` to be needed for truth. It is not. With any natural marks c, d: if c(i) <= d(j) on each edge and a matching covers the left side, then sum c <= sum d. In the other kind each edge has an end with mark exactly 1, so the sum of the marks is at least the size of a cover.

## Can we use it, and for what?
Yes, as a checker of supplied certificates and as a teaching example: one graph, two certificates, two different answers. The first example page is true, clear and useful once line 72 is corrected. Its largest graph that was run to the end by the evaluator has 128 + 128 vertices and 128 edges (author's run). Up to 4096 + 4096 is a price only.
Before use as a tested part: add the 13 gap inputs to its tests.

## What I did
SOURCE for all counts: `search.out`, `guards.out`, `reference.out`. Evaluators and scripts are mine (`../graphs.py`, `common.py`); the program is the delivered PROGRAM.json, which equals the program in all 7 delivered starts.

| search | bound | runs | accepted | wrong answers |
|---|---|---:|---:|---:|
| box | all 31 graphs with m,n <= 2, both forms, both kinds, mate up to one too large, mark 0..2 | 1,359,196 | 190 | 0 |
| three | all 658 graphs with max(m,n) = 3; all 581,664 certificates with mate in range and mark 0..1 went through the side walks, the 3,328 that pass on every graph | 2,411,072 | 7,542 | 0 |
| random | m,n <= 6, right certificates and 1 to 4 changes | 145,328 | 38,250 | 0 |
| random, test of sizes taken away (planted) | same | 145,328 | 55,578 | 529 |

My oracle tries every choice; it uses no augmenting path. The program agreed in every run with my definition of a good certificate by sets, also on refusals.
Completeness: on all 689 graphs of the first two rows exactly the right claims have an accepted certificate, in both forms. 4,688 of 4,688 good certificates of the random part were accepted.
Reference evaluator: 133 runs (45 accepts, 88 refusals); value, work, construction and event count equal mine in all. Planted fault (Compare says equal for greater): 17 of 23 runs differ.

## Guards taken away
34 changes of the graph, one at a time. "Author": do the 316 delivered inputs notice? Up to 4.4 million small inputs each for mine. "False": a well formed graph with a false claim is accepted.

| guard | author | what happens without it |
|---|---|---|
| dense: edge test | **no** | false: m=n=1, row (1), empty matching, empty cover: largest |
| edge test, kind Hall | **no** | false: m=n=1, one edge, S={1}, T empty: no complete matching |
| sparse: edge test; edge test, kind largest | yes | false: same with row (1) sparse |
| mate is an edge | yes | false: m=n=1, no edge, mates 1-1, right marked |
| result of the rows; result of one row | yes | false: same |
| mates reciprocal | yes | false: two left vertices with mate 1 |
| size of M = size of C | yes | false: one edge, empty matching, one mark |
| size of T < size of S | yes | false: 0 by 0 graph, kind Hall |
| number of rows = m | **no** | a graph with a row too many is answered |
| dense row has n entries | **no** | m=1, n=0, row (0) is answered |
| dense entry > 1 refused | **no** | row (2) is answered, as edge or as no edge |
| sparse entries increase | **no** | row (0,1) or (1,1) is answered |
| sparse entry <= n | **no** | n=1, row (1,2) is answered |
| certificate is a pair; Hall: mate is 0 | **no** | only true claims, certificate not in the agreed form |
| input 4-tuple; length of A; of B; entry a pair; mark <= 1 | yes | the same. (For A too long the extra entries are never read.) |
| mate <= other side | no | redundant: the look-up of the partner gives `none`, the reciprocal test refuses |
| m, n natural; row is a tuple; each walk gave a pair | no | redundant: `none` is equal to no length and no count |
| mates of A = mates of B | no | redundant: reciprocal mates are a bijection |
| 4 arms "index beyond the end" | no | never reached: the index grows by one from 0 |

"No" at a redundant guard is no fault of the tests. The reference evaluator also gives the two false answers "largest" on the graphs without "dense: edge test" and without "size of M = size of C".

## Prices and labels
- My priced walk gives the author's value, work, construction and events on 316 of 316 inputs, and on the sparse scale rows 16, 64, 512 and 4096 (work 8,847,501 at 4096).
- The ledgers contain 632 matches, 866,405,325 bytes, 264,898 commits, as REPORT.md says. Table and comparison dense/sparse: right.
- PARTIAL: the reason is stated right: 8 of 14 affordable scale runs hit the 128 MiB limit on the record, 3 more would cost over 10 million. A second true reason, not stated: the test gaps above.

PROPOSED: name the second answer after the left side, for instance `no-left-complete-matching`.

NOT RUN: the observer linked-exact; the scale runs in the reference evaluator; the author's scripts; the strict host wrapper `host-boundary.py` (read only); all graphs with a side larger than 3 exhaustively.

Run: set RESULT (the delivered folder), REF (evaluator), REFPY (`../../shared/ref.py`); `search.py box|three|random [plant]`, `guards.py part 4`, `reference.py [plant]`.
