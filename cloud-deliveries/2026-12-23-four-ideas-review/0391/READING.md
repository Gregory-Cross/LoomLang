# 0391, the answer as a table: independent reading

**Verdict: PASS WITH NITS** for the table, its proof and its length. One decision is still needed before adoption: what the projection's list of accesses becomes (fault 1). Without it, the table doesn't cure the exponential last line.

`run` marks a check made here; its script and output are in this folder. "P", "E", "R", "A" are PROOF.md, EDITION-PROPOSAL.md, REPORT.md and answer.py of the study.

## Faults

1. **The accesses stay exponential** (SOURCE E:2, E:24, and the study says so itself). A shared pair of depth 14 in the pool, handed back for price 2/0 from a start of 961 bytes, gives a last line of 7,372,748 bytes. The printed value is 131,065 of them; almost all the rest is 65,533 accesses. The table has 203 bytes (run, `real.out` pool14). If only `result` changes, more than 98 % stays. PROPOSED in `accesses.patch`: list each *body* once, when it is first reached. That gives 43 accesses here.
2. **A:62 accepts `["A1",[],[],[]]`**, a table without a root, which is no answer (run). E:19 doesn't tell a reader to check the number of roots, nor, with the start at hand, that the choice is declared and its ordinal below the count: `option.7(⟨⟩)` is accepted. P:26 leaves the roots to "surrounding contract", and R:10 says that declarations aren't checked. `text.patch`, `code.patch`.
3. **P:9, work.** S counts a choice's name once for each case body, but a case pays 2 whatever its name. So S isn't bounded by I + C. Run (`small.out`, names): 100 cases with a name of 2,000 bytes hold 200,000 name bytes; I + C = 5,944. Cure: the key uses the choice's resolved number. `text.patch`.
4. **P:21, bound: true but loose.** The term 2I isn't needed, and "escaping can at most double" can't happen, since a start has no escapes (SOURCE PROGRAM-INPUT, The document). `text.patch`.
5. **A:67–82, `expand`** works out the full length before it refuses. At depth 200,000 it runs out of memory at 1 GiB instead of refusing (run). With `code.patch` it refuses (run).
6. **Who pays isn't said in E.** PROPOSED in `text.patch`: the table comes after the last Commit and costs neither W nor C.

## 1. Definition, beside the lead's page

SOURCE. Same in both: one row for each different part, naturals as rows, post-order by first finish, references backward from 0, one table with a list of roots in argument order for a failure.

| Point | Study | Lead's page | Better |
|---|---|---|---|
| Choice | list of (name, ordinal), row holds a number | name in each row | study: 60 nested cases with a 20,000-byte name give 20,685 bytes, not about 1.2 million |
| The answer's place | explicit roots | last row | study: needed for several roots |
| Accesses | unchanged, left open | one for each row | neither; one for each *body*. Two bodies with equal contents must both be read, and today's access names the body |

## 2. Proof

INFERENCE: right in each step, both ways. The walk depends on the tree only; equal parts have equal keys by induction on height; a part inside itself can't occur; and rows unfold uniquely.
Run (`forms.py`, own writer from the text): 39,756 values and lists of roots (all values up to 6 nodes over 3 naturals and 3 tags), 72,356 ways to share storage, 291,328 namings (all of them up to 3 bodies, 4 above). Equal values always gave one text, different values different texts, and answer.py the same bytes. Three planted faults were caught (a row for each body, order of forming, ordinal left out).

## 3. Length

SOURCE: claimed in **bytes**, against I + C with I the bytes of the start *with its labels* and C the construction paid. **True.** Its growth family also holds on the evaluator: C and the table's length agree with the formula for (d, j) = (8,12), (30,30), (100,49). There L/(S log₁₀ S) is 0.06, 0.27 and 0.48, and by formula 0.975 at d = 10^200: leading coefficient 1 is right but far away.

**The bound I give** (INFERENCE), with S = I + C + 4 and D the decimal digits of S: **L ≤ 73 + (10 + D)·S.**
Proof. Let B be digits + headers + slots of the table, R the roots, N ≤ B the rows, U the bytes of the choice list. Counting the text gives L ≤ 16 + U + (10+D)B + (1+D)R. Each digit, header and slot is written in the pool, or paid in C, or one of 3 built-in cells. Each root is one argument written in the program (or the one return). Each entry of the choice list is written at a case in the pool or program, beside the bytes already used, or is one of option.0, order.0, order.1, order.2, together 57 bytes. So U + B + R ≤ S + 57, with the 57 counted once. ∎

Attacks that didn't break it (all run): shared parts in the pool, a 5,001-digit natural, 300 long-named cases, 2,000 rows, a literal never handed back, equal bodies, empty tuples, a failure with 40 arguments sharing one part (today 43,983,017 bytes; table 278).

What *is* false are shorter forms of the claim:
- **Price alone**: W=2, C=0 returns a table of 5,026 bytes.
- **"Never longer than start + price"**: a pool of 241 small naturals and one tuple over them, handed back for 2/0, gives 3,664 bytes from a start of 3,662. That is the smallest of its family; other shapes weren't searched. The logarithm is real: a slot costs one cell, its row number several digits.
- **In the cells of DESIGN §15.11**, where a name costs nothing, U must be added by itself.

## 4. Work, stops, depth

- Run: own writer takes at most 2 steps for each digit, header and slot of the bodies reachable at the end, equal or not. In all runs those are ≤ pool bytes + C + 3, so given or paid, apart from fault 3 and row numbers of log length. 4,000 equal tuples of 100 fields under 4,000 names: 816,004 steps, 3 rows. A planted walk as a tree was caught.
- The hash table of A is linear only on average, as the study says.
- Who pays: nobody in W and C. The row index belongs in B of §15.13, at most of the order of I + C entries.
- **No logical outcome changes**, but a physical one does: depth 40 by a loop ends today with "out of memory" (run, memory held to 4 GB). With the table, and fault 1 cured, it could finish (INFERENCE).
- A pool doubling of depth 17 is refused before entry, since the start's own check walks paths, at most 100,000 (run). So such an answer can't yet be a start.
- Depth 100,000: writer and reader both work, without recursion.

## 5. What a reader must refuse

Not UTF-8, BOM, spaces, missing or extra LF, trailing text, an escape other than `\"` and `\\`; not four members, another version, unknown kind, member missing or extra (no objects, so no repeated keys); leading zero, sign, fraction, exponent, boolean, null, a natural that isn't a digit string; in a name a mark of `. ( ) , ⟨ ⟩`, a control character or a surrogate; a reference to itself, forward or outside; equal rows or choices, an unused row or choice, any order but first finish. Missing in E: **(7) no root, more than one for a return, not the arity for a failure; (8) with the start, an undeclared choice or an ordinal not below its count.**

Run (`reader.out`): of 1,032,318 small tables 324 are the one form. answer.py was wrong on one, the table without a root. On 72,682 texts with changed bytes it was never wrong. Items 7 and 8 are its only holes found. Planted weak readers were caught.

## Small points

- Checked again and right (run, `panel.out`): the ten examples, the 25 refusals, the five stress sizes, k(k−1)/2 earlier arguments written during a call, and heads that fail for 4/0 in all.
- A table over 8,000,000 bytes is refused by A:47 as if malformed. It should be "incomplete".
- The three patches passed `git apply --check` one by one and also apply in the order text, code, accesses.

NOT RUN: a changed evaluator or compiler, the trie of P:9, timings as a measurement, the study's own scripts.
