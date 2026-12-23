# 0297 review: fixed polyominoes by edge perimeter and cut cells

Written 2026-12-23T04:36:46Z. EXPECTED.md was written first, from REPORT.md alone.

## Verdict: RETURN, for one exact fault in the six start documents

**None of the six delivered starts runs.** Each has `"grant":{}`. The evaluator refuses it before the first event: `configuration / missing-required-grant`. The report (section 4 "grant {} (absent axis limits)", section 6 "current starts deliberately use unrestricted axes") reads an empty grant as no limit. It is a refusal.

Everything else I tested holds. With the report's own prices as the grant, the same documents give the right tables, prices, event counts and depth for n=1..6.

**Use now:** the tables n=1..9, the proofs, the certificates, the price table n=1..6. **Not yet:** the start documents as files to run.

## What to correct first

1. **start-1..6.json, member `grant`** (`program.py`, function `start`). Fault above. Smallest repair (PROPOSED): write the price of the table in section 6 as the grant, e.g. `{"W":1681,"C":163}` for n=1. Premise: those prices are exact. Attempt to break it: at the exact price n=1..6 end with a result; one less W or one less C stops n=1..4 at the named axis. Then correct the two sentences in sections 4 and 6, and OUTPUT_BINDINGS.json. A grant with only W or only C is refused too (tested).
2. **Section 1, prior tables.** The perimeter part is not new, and the nearest prior tables are not named. OEIS A342243 is the triangle of free polyominoes by area and edge perimeter, holes included, for n<=18. A008855 counts lattice polygons by area and perimeter; its rows agree with the fixed marginal here through n=6. Repair: name both. The report claims no novelty, so nothing false is withdrawn. Only the split by cut cells remains without a known source.
3. **Section 4, domain.** "No claim for n=0" is right but the reader should know what happens (question 4). One sentence is enough.
4. **Header and section 6, time.** "1 microsecond per paid event ... n=12 within a day" is an assumption, not a measurement. The reference evaluator took about 193 microseconds per event and 5.9 kB of record per event. At that rate the report's n=12 estimate is about 124 days. Repair: give the measured rate beside the assumed one.

Repository, not the author: PROGRAM-INPUT.md line 31 says "An absent member is an absent limit, not zero", and the a3a-pair clause allows "any subset of W and C". Line 60 says an absent required grant is refused. The first two lines invite this very fault. PROPOSED: add "and is refused where the axis is required" to line 31.

## Evidence

### 1. Mathematics
- INFERENCE. Definitions are precise. Holes are included, and n=1 has no cut cell by an explicit convention.
- p = 4n-2m, p <= 2n+2, equality iff tree, cut cells = n - leaves for trees with n>=2: correct, short proofs.
- Block formula p(G) = sum p(B) - 4(b-1): correct. Edges partition and sum |B| = n+b-1. I also checked both identities, and "cut cell = cell in two blocks", on all 13,701 shapes with 2<=n<=9: 0 exceptions (`check_data.log`). For n=1 it needs b=1, which is the usual convention.
- Bridge remark: correct, with the condition |A|>1 and "not already a cut cell". Perimeter falls by 2.
- Symmetry remark: correct. All orbits up to n=9 keep (p,c), and their sizes divide 8.
- Generator A: the proof is complete. It uses "T avoids F" and "new neighbours avoid S, U and F"; both are stated. Generator B: removing a leaf of a spanning tree is enough.
- Flood proof and merge proof: correct.
- Encoding: the stated bound is sufficient, not sharp; see question 4.
- Eight activations: the graph of calls that are not self jumps has no cycle and longest chain 8. The records agree (question 3).
- Literature. **arxiv.org, oeis.org and the Technion page could not be opened in this session (network settings).** I had search results only, so no quotation is checked word for word against its page.
  - Seen in search results, consistent: Jensen, animals to 46 and trees to 44 (J. Stat. Phys. 102, 865-881). Redelmeier, Discrete Math. 36, 191-203, sizes to 24. Barequet and Ben-Shachar, 56 to 70 terms, ALENEX 2024, 133-143. Asinowski, Barequet and Zheng: perimeter = empty neighbour cells. Kahle and Roldan: p counts boundary edges, hole edges included. A325111 (unlabelled) and A370064 (labelled) count connected graphs by articulation vertices.
  - Not confirmed: Table II itself, the equation 4n=p+2b in Kahle-Roldan, the Geombinatorics reference, A391197, and that the Sykes-Glen remark stands in cond-mat/0007239. The search shows such a remark in the companion paper cond-mat/0007238 (Jensen and Guttmann).
- New or not: my own searches found no table by cut cells, neither joint nor marginal. That is a bounded search, not a proof.

### 2. Numbers
Method (`boxes.c`): all n-subsets of every bounding box as bit masks, a side test, a mask flood, perimeter by bit counts, cut cells by low points. Not Redelmeier, not growth.
- n=1..9 equal the report's table in every bin. n=10 (36,446) and n=11 (135,268) are new checks; both totals are the published ones. Their joint tables are in `boxes10.log` and `boxes11.log`.
- n=10 maximum-perimeter column: 34+1432+7966+10108+2662 = 22202.
- Certificates (`check_data.py`): 13,702 rows, each list equal to my enumeration as a set, with equal (p,c).
- Plants seen to fail: no side test, root never a cut cell, weight 1 for w<h (`boxes_plants.log`); a wrong cut count, an omitted row, a repeated row, a disconnected shape (`check_data.log`).

### 3. Runs on the evaluator (`run_all.sh`, `run_all.log`)
As delivered: refused, both observers. With the exact price as grant:

| n | W | C | paid events | record bytes | seconds | open calls | observers |
|--:|--:|--:|--:|--:|--:|--:|---|
|1|1681|163|260|1.1 MB|0.1|5|both|
|2|16482|1394|2373|12.8 MB|0.5|8|both|
|3|124540|9686|16827|93 MB|3|8|both|
|4|759904|56011|99680|566 MB|20|8|both|
|5|4296625|304611|553580|3.2 GB|109|8|both|
|6|23212037|1594927|2956567|17.4 GB|570|8|ordinary only|

- Every run ended with the histogram of the table. W, C, events and events by kind equal the report's. Longest record line: 10.8 kB. Nothing was capped.
- One below: W-1 gives `stop: work`, C-1 gives `stop: construction`, for n=1..4.
- Open calls: the record numbers activations but prints no depth. I derived it from the call records, with a self call in whole-result position as a replacement (E3-b). No replaced activation has a later event. Chain: main, step, score, cuts, onecut, flood, push, member. Plant: without replacement n=2 gives 15.
- My own reader of the start document (`model.py`) gives the same W, C and events for n=1..6. It also gives n=7: 15,350,243 events against the estimate 16,519,160. n=8 gives 77,936,187 against 88,413,115, with the right table. So the estimates are fair and slightly high there.

### 4. What the answer proves
- The record proves: this program, on this input, gave this histogram at this price. It does not prove that the shapes are all the shapes. That is the proof of generator A, which the reader must supply.
- The final histogram alone cannot be checked for completeness. Its sum can be compared with a published total, but a histogram with one shape in a wrong bin has the same sum. The full private record contains every scored shape, so with a published total a reader can check completeness from it. That is 17.4 GB at n=6. The certificate lists do the same job in 5 kB.
- The certificate argument is right, and rightly conditional on a total from outside.
- The program does not check its input (`run_inputs.log`; the three `input=` lines in `run_all.log` ended with exit 2 through a fault of my helper, a repeated pool value, and do not count):
  - n=0: no answer. The search never meets its target size and grows until the allowance ends (`stop: work`).
  - A tuple or a case: the run *ends with a result*, `option.0(<>)`, after 7 events. It is not a table, so it cannot be mistaken for one. I had expected a failure; see the correction in EXPECTED.md.
- Smallest accepted input with a wrong table: **n=65** (INFERENCE from the proof below, with tests). The encoding is right for every n<=64, so the claimed bound 14 is safe but far from sharp.
  - Proof. A false adjacency has code difference 1 or 64 between cells that are not neighbours. The closest such pair is 64 steps apart, so it needs 65 cells. A false equality, or a wrong half-plane test, needs a distance of 65 in the frontier, again n>=65.
  - Test 1 (`encoding.log`): the program's own score on long shapes. Right at n=14, 63, 64. At n=65 the row gives (130,0); the truth is (132,63).
  - Test 2 (`model.log`): width w in place of 64. For w=2,3,4,5 the whole table is right up to n=w and first wrong at n=w+1.
  - n=65 cannot be run in practice; no reader will meet a wrong table.

### 5. As a first public example
- Good: the problem is explained in two sentences, a reader can check n=4 by hand, the answer is small, and the price is exact.
- Too large for a *first* example: 16 definitions, 484 sites, 16 kB, one line without comments. n=4 already writes 566 MB. n=3 (93 MB) is the largest that is comfortable; its table has only one bin.
- Missing: a readable listing of the program beside the JSON, a worked record for n=1 or n=2, grants that run, and one picture of a cut cell.
- PROPOSED: use it as a second or third example, with n=1, 2 to run and n=4 as the first table with more than one bin.

## NOT RUN
- n=6 with linked-exact. One below the price for n=5 and 6. Any selection other than the entry event.
- n>=7 on the evaluator. The native image. The author's scripts (read, not run).
- Word-for-word check of quotations. Full texts of the cited papers.
- Joint table for n>=12.

## Lessons and new ideas
- Lesson: an empty grant is a refusal, not "no limit"; one evaluator run at n=1 (0.1 s) would have shown it.
- Lesson: replace a constant of an encoding by a small one and find the first failure; that tests a bound that cannot be reached directly.
- New idea (PROPOSED): let the answer be the list of shapes for small n; then the public result alone, with a published total, proves the table.
