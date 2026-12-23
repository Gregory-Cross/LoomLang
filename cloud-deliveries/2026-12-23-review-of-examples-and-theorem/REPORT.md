# Review of six results: linear systems, primes, new operations, cycle types

Written 2026-12-23T07:34:01Z, after the parts were pushed. Four readers worked apart from each other, one for each group. Each wrote EXPECTED.md before opening the author's proofs and checks. The verdicts are mine: I read the four reviews, the public page of 0317 and the decisive data. I wrote the short proof myself, and reader 4 tried to break it.

## Verdicts

| Result, commit reviewed | Verdict | Use it for | Correct first |
|---|---|---|---|
| 0317, checker and proof (df64f5bc) | **PASS WITH NITS** | certified answers "Ax = b has / has no rational solution", small integers | one missing reason in PROOF.md line 12 |
| 0317, page FIRST-EXAMPLE.md | **RETURN** | not yet public | line 103 is false; see part 1 |
| 0319 (005ffbbb) | **PASS WITH NITS** | certificate checker; public example after the changes | eight false claims missing in the tests; four places on the page |
| 0316 (499b4ca1) | **PASS WITH NITS** | programs with known answers and prices for the coming operations | two sentences of REPORT.md |
| 0323 (e5518b77) | **PASS WITH NITS** | evidence for the two patches of the evaluator | the cause of the one difference |
| 0318 (32c988f9) | **PASS WITH NITS** | a sound finite certificate; no longer needed for the theorem | "NOT FOUND" about the literature |
| 0324 (21cbf557) | **PASS WITH NITS** | the check of the first certificate; the Lean statement | name the short proof as the way on |

No reader got a wrong certificate accepted, a composite called prime, or a wrong price. Exact replacement texts stand in the four files REVIEW.md. Delivered folders stay as they are; corrections go into an appended erratum.

## Still open

1. **The literature could not be opened.** This session's network refuses arxiv.org. So nobody here read Thibon (2001), Gannon, or Gessel and Reutenauer. The derivation rests on the formula as 0324 quotes it. The theorem itself doesn't depend on it (part 4).
2. **The owner's choice about T10.** The correction that explains the difference in 0323 was marked "choice for the owner" when it was proposed. The third text contains it. I found no record of a decision in what I read.
3. **Names in the patched evaluator.** The text gives each computed value a fresh name; the patch still reuses old names, and says so. Until this is done its records can't serve as the expected records of E4.
4. **Lean.** The theorem is not proved in Lean. 0324 says so.
5. NOT RUN: Windows, compiled programs, the author's scripts (by rule), 35 of the 49 rows without a result in 0323, and the literal commands on the page of 0317.

## 1. Linear systems, 0317 ([review](1-linear-systems/REVIEW.md))

**Is it right?** Yes. `solution` proves that the supplied system has a rational solution, `contradiction` that it has none. A refusal or a stop proves nothing. The reader's own proof covers m = 0, n = 0, signs, negative zero, zero denominators and a bad last row.

**Attack.** 306,541 bounded cases against an oracle: no difference. On the real evaluator: 1,118 further purchases without a difference, and all 60 raw records of the author reproduced byte for byte. Each guard was removed in turn, and the search saw every loss except three guards that are redundant.

**The page.** It is honest about novelty, refusals and substituted systems, with one false sentence. Line 103 says that the record includes the actual input binding. The record holds only a label: 0x = 6 and 0x = 7 under one label give identical records of 165,800 bytes. Start document and record belong together.

**Would a mathematician read on?** Not after line 12. The first example is 1x = 1, and nobody needs a certificate for that. The good idea, that "no solution" can be certified, comes at line 46. The proof is never linked. Running the example needs a toolchain built from source, and a reader can't try their own system.

PROPOSED for the first public example: the same full checker with x+2y+3z = 1, 4x+5y+6z = 1, 7x+8y+9z = 2. The multipliers (1, −2, 1) give 0 = 1. Next to it stands a wrong certificate for the same true claim, which shows what a refusal means. The text is in the review, and its five starts ran on the real evaluator and in the evaluator of the browser playground. A small tool that writes a start from A, b and a certificate is missing.

## 2. Primes, 0319 ([review](2-primes/REVIEW.md))

**Can a composite number get the answer prime?** No. The reader proved it for the whole recursive certificate before opening PROOF.md, whose steps all hold. 0 and 1 are refused, 2 passes only as the leaf, and a repeated factor must appear once with its full exponent.

**Attack.** All certificates in a stated box for n ≤ 80, and 1,126,755 near-right certificates per edition for 334 composites, Carmichael numbers and squares among them: none accepted. All 307 inputs ran on three evaluators, 921 runs without a difference. The author's 27 rows NOT RUN are now run and equal the predictions.

**The gap is in the author's tests.** Almost all of the 241 wrong proofs are about numbers that are prime, so they don't test soundness. Three damaged programs pass all 307 inputs and still call 4 prime. Eight more inputs close the gap ([eight.txt](2-primes/eight.txt)). The delivered programs have all three guards.

**The page** defines a prime so that 1 fits, says that a proper divisor has no inverse (false for 1), and names a command that doesn't exist. A better example than 7: 27·2^56+1 = 1945555039024054273, checked in E4 for 5,257,178 units of work.

## 3. New operations, 0316 and 0323 ([review](3-operations/REVIEW.md))

**Prices by hand.** Eleven instead of six, among them three whole library calls: all agree in work, construction and events ([HAND-PRICES.md](3-operations/HAND-PRICES.md)).

**A tenth of the runs.** Rule: first byte of SHA-256 of the key, mod 10, equal to 3. This selects 256 of 2,604. All 248 that the author completed match in result, price, events and raw hash. The other 8 reach the limit of 128 MiB and count as no result. Read through a pipe, 14 of the 49 rows without a result now complete, the linear system with 155 rows among them (9,891,947 units of work). All agree with the model.

**The one difference: whose fault?** Neither the evaluator's nor the text's. For mul(0,2) the third text gives the emission of operand 2 as "0 to min(b,c)−1", here 0..0, and the patch does that. The copy of e4.mjs that 0323 used was committed at 04:07 UTC. The correction T10 was proposed at 04:35 and entered the third text at 05:11. That text brings its own e4.mjs, which gives 0..0 as well. I checked these commits and hashes myself. So e4.mjs was right for its own text and is now out of date. Against the new e4.mjs, 209 whole records differ in names only; against the old one, 27 of them also differ in this range.

**Correct in 0316:** the sentence that blames the peer "despite corrected T10/T11". Add that all 500 linear systems have a right certificate, so that panel tests no refusal. The reader ran 280 changed systems, and no wrong certificate was accepted.

## 4. The cycle type theorem, 0318 and 0324 ([review](4-cycle-types/REVIEW.md), [derivation](4-cycle-types/THIBON.md))

**The theorem is true, and it has a proof of less than a page without citation, table or computer: [SHORT-PROOF.md](short-proof/SHORT-PROOF.md).** Take periodic orbits of x ↦ |2x−1|, one for each length, and copy their points. This gives a permutation of the wished cycle type that first decreases and then increases. Each prefix of its inverse is an interval, and for such words inv = maj letter by letter. The reader found the same idea independently, checked mine line by line and found no fault. My program checks all 11,731 partitions of n ≤ 26; two planted faults were seen.

**The derivation from Thibon is right,** given his formula. The formula as quoted agrees with a count of all 507 partitions of n ≤ 14, and each later step is proved in THIBON.md. The result is a known consequence, by 0324's reading of the paper. Search summaries (secondary) also speak of a theorem of Gannon that would give it at once. Searched: unimodal permutations and cycle type, inv = maj in conjugacy classes. Not found: the theorem in these words.

**The finite certificates are right.** 0318: 8 roots, 197 edges, 1,196 constants and 636 witnesses, without a fault. The first certificate: cores of 19 and 32 states and 30 rows, without a fault. Planted faults were caught, except where the changed certificate is still true.

**Lean.** Proved: two identities about integers, that the finite test is sound for its own bookkeeping, a step of pure logic, and 368 finite statements about the tables. Not proved: anything about permutations of arbitrary size, that a table row comes from real words, the way from partitions to rows, and the induction. `Target` does say what the theorem says; its definitions agree with ours on all 874 permutations of n ≤ 6. All files compile here with Lean 4.19.0, without sorry, new axioms or native_decide.

PROPOSED: formalize the short proof in Lean and leave the tables; in Loom, build the permutation from the partition and check it. Cost NOT RUN.

Lessons: a panel of wrong proofs tests soundness only if the claims are false; drop each guard once and see whether the panel notices. Name the text version of every program that serves as judge. Before a finite search for an existence theorem, look for the largest easy family of examples.
New ideas: a tool that drops each guard of a Loom checker in turn and lists the losses that no test sees; a digest of the start document in each record, so that record and input can't be separated (for every certificate checker); each public example opens in the playground; a Lean proof of Target from the short proof; long records read through a pipe, so that file size is no limit.
