# Review of 0340: a permutation from its cycles

**PASS WITH NITS.** Both programs do what is claimed, the short proof is right, and the prices and frontier are right. I found no wrong certificate that is accepted and no right one that is refused. The page has to say more before strangers read it. `0340-page.patch` and `0340-method.patch` do that.

Reviewed: branch commit f611ca1, against the repository at 3240bc18. Labels: SOURCE is what I read or ran, INFERENCE is my reasoning.

## The result in short

Theorem: for every list of positive integers with sum n≥1 there is a permutation of 1..n with these cycle lengths whose inversion number equals its major index (the sum of the positions i with w(i)>w(i+1)). CONSTRUCTOR.json computes one from the list, for example `⟨1,2,3⟩` gives 4 3 2 5 1 6. CHECKER.json takes a pair (list, permutation) and answers `truth.1(⟨⟩)` for yes. Any other answer is a refusal.

## Findings, by weight

1. **The page never says what the constructor needs, and the program doesn't notice bad input.** PAGE.md:27 has no input condition. METHOD.md:9 mentions one in passing ("nonempty positive partition"). SOURCE, smallest example: input `⟨0⟩` returns `⟨2,⟨⟩⟩`, a word of length 1 that isn't a permutation. `⟨3,0⟩` returns the four values 4, 5, 3, 2. Correction: say so (both patches).
2. **The checker's promise is given in one direction only, and without the grant.** PAGE.md:27: "returns `truth.1(⟨⟩)` only on success". Missing: every right pair is accepted, for every input value, provided both grants are at least the price. With one unit less the run stops without an answer. This is true (below) but stated nowhere. Correction: an exact statement and a proof from the sites (METHOD patch).
3. **The page's proof has holes where a stranger will ask.** PAGE.md:21: "The resulting permutation v has the desired cycles", with no reason, and "adds the same amount", without the amount. The full argument is only in a file SHORT-PROOF.md of another commit, which is not on this branch or in the repository. Missing are: why orbits of different lengths are disjoint, why two reversals cancel, and that the amount is j−1. Correction: two paragraphs that prove the theorem on the page itself (page patch).
4. **The program files alone don't fix the program.** They name seven values by pool labels (`yes`, `no`, `none`, `e`, `n0`, `n1`, `n2`). Only a Python script and the example starts bind them. SOURCE: with `yes` and `no` exchanged in the start, `⟨⟨⟩,⟨⟩⟩` gets `truth.1(⟨⟩)`. Correction: the list of labels in METHOD (patch).
5. **References that a reader can't follow.** PAGE.md:33 and 35 lean on "Card 0329" (a Lean proof) and "the prior bound literature card". Neither is in the repository. The patch says that the Lean proof is elsewhere and that nothing rests on it, and drops the internal terms.
6. Small: the 10 "malformed" cases among the 110 wrong inputs have only three shapes. There is no triple, no case value and no huge natural. My panel has them, and all are refused. No change needed.

## What to take into the repository

PROPOSED: a new folder with the patched PAGE.md and METHOD.md, the two programs, the four example starts, PROOF-REVIEW.md and PRICE-PANEL.tsv. Leave the run logs, INPUT_BINDINGS.json (108 KB) and the encoded records on the branch. The patches change two files whose hashes stand in the delivery's OUTPUT_BINDINGS.json, so apply them to the new copy, not to the sealed delivery. Links in PAGE.md to REPORT.md and COMMANDS.md then need those files or have to go.

## What holds, and how I checked it

- **Theorem's proof** (PAGE.md, METHOD.md, PROOF-REVIEW.md), read line by line: orbit formula, exact periods, exactly two left points, valley shape, prefix intervals, n=1, parts 1 and 2, repeated parts. Right. PROOF-REVIEW's comparison with the Lean order of points is right as an argument.
- **Checker, read site by site.** `yes` stands at one site (`consume.o9`), after all other tests. A value of the wrong kind gives `option.0(⟨⟩)`, and an analysis of that skips its else, so it can't reach `yes`.
- **Wrong certificates, my interpreter.** 73,787 pairs: every word over 0..n+1 for n≤3 with every short list of parts over 0..n+1, every permutation for n≤6 with every partition, all words for n=4 with every composition, all words for n=5 with two partitions. 196 accepted and 73,591 refused (55,169 `option.0`, 18,422 `truth.0`), each as my judge says. The judge is written from the theorem alone.
- **Real evaluator, 477 runs.** Checker 402: 66 accepted and 336 refused, all as the judge says. This includes 57 malformed shapes (nested tuples, triples, swapped pair, case values, 2^64+1, 10^100, naturals beyond n, empty tuples), 120 random mutations and words up to n=22. Constructor 75: all words as expected, also with the parts in other orders and for n≥15, where the author has no real run. All 477 agree with my interpreter in answer, work, construction and number of events.
- **Price table.** Recomputed for all 507 partitions with n≤14: PRICE-PANEL.tsv is equal in every cell, and the constructor's total of 1,742,852 events agrees.
- **Price by hand.** There is no closed formula in the delivery, only a tariff program and bounds. I added up the constructor's price on 1+1+...+1 from edition 3's table and the sites. It equals the measured price at 70 sizes, among them n=1 (403, 39) and n=18,159 (9,999,683, 1,042,228).
- **Grants.** 14 starts on the real evaluator: exactly the price returns, one work unit less stops for work, one construction cell less stops for construction (13; one start constructs nothing).
- **Frontier at 10,000,000.** All eight brackets confirmed on both sides by my interpreter. For six of them none of the next 39 sizes fits again, for the constructor on ones and twos none of the next 11. The delivery rightly claims no more. On the real evaluator, which the author did not run there, I confirmed constructor single 775 (returns, right word) and 776 (stops), checker single 213 (accepts) and 214 (stops), checker twos 275 (accepts). Each writes 2 to 4 GB of records.
- **Planted faults.** One site changed in each program (`plant.py`): 93 of the 477 runs go wrong (46 checker, 47 constructor). Of 163 one-site changes of the checker, my panel of 738 pairs catches 117. I read the other 46 by hand (INFERENCE): 33 change only which refusal is given or a branch whose words fail later, 8 change a number used only to test for a natural, and 5 are guarded twice (value 0, empty list, step bound, least or greatest label of a cycle). None changes which pairs are accepted.

## NOT RUN

- The author's scripts, their native panel and the comparison with 271 Lean words.
- The Lean proof and SHORT-PROOF.md: neither is in the repository or on the branch.
- The citation of Thibon (2001), Theorem 1.1 and Corollary 1.2: arXiv can't be reached from here. Someone should open it before publication.
- The other five frontier families on the real evaluator, and both sides of checker twos there (275 only). A compiled run. A machine proof that the programs are right.
