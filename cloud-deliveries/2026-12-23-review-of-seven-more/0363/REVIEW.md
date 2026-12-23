# 0363 · Certificates for the minimum distance of binary linear codes
Written 2026-12-23T11:59:51Z.

**PASS WITH NITS.** Both programs are sound in everything I could try. No false claim was accepted. The faults are in one proof sentence and in the tests:
the author's inputs do not notice 38 lost checks that then admit a false claim, among them the check that the parity table belongs to the code.

## What can be relied on (INFERENCE from the proofs and the runs below)
For an input (n, G, d, mode, witness, evidence), with C the span of the rows of G:
- `code.0`, `code.2`, `code.4`: d is exactly the minimum distance of C. `code.1`: C has a nonzero word lighter than d; it does not give the distance. `code.3`: C={0}.
- No tag states the dimension. "[n,k,d]" needs the rank from elsewhere (the author says k is not trusted; the tables take it from a host program).
- The plain arm has a certificate for every code with a nonzero word. The strong and extension arms do not (finding 3).

## Findings
**1 · Medium, proof only. EXTENSION-PROOF.md, sentence 4.** It says that `code.2` of the definition `strong`, without a witness, proves "all nonzero weights ≥ d+1".
SOURCE: called alone on G=(1111), claim 6, q=4, t=1, it returns `code.2` on the evaluator (W 14,998, C 906); the least weight is 4.
The extended [8,4,4] code with claim 6 does the same. The missing case is q=4 with odd t, where 2t+4 is not a multiple of 4.
Mode 4 is safe all the same: the root has a word of C of weight d, whose extension has weight d or d+1 and must be divisible by q, so t is even when q=4.
PROOFS.md uses the same step ("w≤d−q") without saying that q | d comes from the witness. Whoever reuses `strong` as a lower-bound block (the author's own next step in HANDOFF.md) would accept false bounds.
Fix: `corrections.patch`, item 1 and 2.

**2 · Medium, tests only. The author's 299 inputs miss many lost checks.** I replaced each check by "true", once each: 96 places in PROGRAM.json, 101 in PROGRAM-extension.json.
| | noticed by the author's inputs | loss shown by an input of mine | silent: unreachable, implied, uncalled or not decided |
|---|---:|---:|---:|
| PROGRAM.json | 19 | 42 | 35 |
| PROGRAM-extension.json | 13 | 35 | 53 |

(PROGRAM.json was tested with 287 inputs, the extension with 12.) Of the 77 losses I can show, 38 admit a false claim, 7 an input that is no code, 32 a true claim with evidence outside the format.
Smallest examples, each refused by the real program and accepted by the evaluator once the check is gone:
- `check:s84`, witness weight = d: rows 11, claim d=1, true 2. No author input claims a distance below the true one, except d=0.
- `strong:s84`, G·Hᵀ=0, the core of the strong proof: rows 001, 111, claim 3, true 1, H = 011, 101.
- `check:s75`, witness not zero: n=0, no rows, `code.1` for claim 1. `plain:s19`, table starts at zero: rows 001, 011, claim 2, true 1.
- `strong:s93`, `divisible:s5` and `s17`, weights divisible by q, rows orthogonal for q=4: rows 10111, 01111, claim 4, true 2.
- `strong:s78`, H binary: rows 001, 111, H = 022, 110, claim 3, true 1. `strong:s53`, 2t+q=d. `strong:s33`, q in {1,2,4}: rows 1110, 0111 with q=3, claim 3, true 2.
- the complete list of subsets (`successor`, `sameSuccessor`, `sequence`, `setScan:s62`, `s94`): one wrong step hides a collision; the author only deletes a row, which other checks catch.
- extension `extPrefix:s5` (X continues G) and `check:s60` (d>0).

All 20 false claims given to the strong arm are one code, [5,4,2], with q=2, t=1, up to the order of rows and columns.
Fix: add the 52 inputs in `ADDED-TESTS.json` (22 false claims). They show all 77 losses.

**3 · Low, wording. The strong arm is not available for every code, and the report does not say so.** If d is even and some word has odd weight, no strong certificate exists.
The smallest case is rows 1100, 1011 (d=2). It concerns 6 of the 66 codes with a nonzero word at n=4 and 65 of 373 at n=5. Mode 4 accepts no even d at all. Fix: patch, item 3.

**4 · Low, wording. "217 invalid certificates refused".** Of the 259 refused inputs, 133 carry a false claim and 122 a true claim with damaged evidence; 4 describe no code. Fix: patch, item 4.

**5 · Trivial.** PROGRAM-extension.json carries nine definitions that nothing calls (222 sites), among them the whole plain arm. Twelve of its silent places lie there (more, counting the unreachable arms).

## Silent losses (88 places) — why
- 30 are the arm "index above the limit". Each loop starts at or below its limit and goes up by one, so it is never reached.
- 12 lie in uncalled definitions of the extension; 4 are the other arms after `strong`, which returns only `code.2`.
- 38 are implied by another check. The order of the subsets follows from the successor chain, so all of `subset` is implied. The two checks of the position column imply each other, as do the two table-length checks.
  An index out of range gives none, which no comparison accepts. The kind checks on m, d and syndromes follow from later comparisons.
- 4 are NOT DECIDED for the extension (`successor:s14`, `s36`, `s43`, `strong:s33`). In PROGRAM.json the same losses admit false claims; I made no input for mode 4.

## Checks (SOURCE; full output in RESULTS.txt)
- **Reader.** `scripts/e3.hpp` reads the real JSON graph. Its result, W, C and event count equal the author's on all 303 recorded priced runs, and the evaluator's on 170 of my runs (50 of them plain author inputs, the rest with random changes).
- **Exhaustive** (`box.cpp`): 228,536,138 runs, 178,056 accepted, 0 false claims, 0 honest certificates refused, 0 accepted outside the specification, 0 stops. Bounds:
  - A: m≤3, n≤4, all G, d≤n+2, modes 0–4, all coefficient words × all words, evidence empty or the full table.
  - B: m≤2, 1≤n≤3, all G and every binary table of 2^m rows, d≤n+1.
  - C: strong arm, q 0–5, t≤n+1, d≤n+2, all H with r≤2 rows, m≤2 with 1≤n≤4 and m=3 with n=3; r≤3 for m≤2, n=3; r≤1 for m=1, n=5. m=0 only n=2. The table is computed from H.
  - D: forged tables, one or two rows replaced, only m=1, n=3. For m=2, n=4 it hit its time limit: CAPPED, no result.
  - E: extension, every X for m≤1, n≤3 and m=2, n≤2; the right X up to m=3, n=3 and m=2, n=4.
  - Each box saw a planted loss (last part of RESULTS.txt).
- **Wrong kinds and shapes** (`bank.py`): 1,054,839 distinct inputs, with a natural, tuple or case put at each position of small certificates. 5,922 accepted, all as specified. The others give `truth.0` (877,582) or `option.0` (171,335); no stop, no unmatched call.
- **Seeded attack** (`attack.py`, seeds 1–7, n 4–9, up to 5 rows): 0 false claims accepted.
- **Codes.** All 12 entries of CODES.json have the printed dimension, distance and weight counts, by my enumeration and by MacWilliams from the dual.
- **Price.** Both printed bounds hold on 5,975 accepted inputs; the block sizes recomputed from the JSON agree. The W bound is loose: at most 5% of it is used. Repetition n=6607 fits 10M work, 6608 and 67 larger n do not. Hamming s=6 fits, s=7 does not.
- **Runs the author left at the output cap**, streamed to the end on the evaluator. All equal the author's model where it has a number for the same input:

| run | result | W | C | events | output |
|---|---|---:|---:|---:|---:|
| Golay24 strong | code.2 | 3,157,932 | 210,947 | 570,345 | 2.2 GB |
| Golay23 extension | code.4 | 3,266,727 | 217,988 | 588,033 | 2.3 GB |
| Hamming15 plain | code.0 | 6,699,095 | 432,596 | 1,311,061 | 4.1 GB |
| RM(1,4) strong | code.2 | 1,075,763 | 70,442 | 204,033 | 0.8 GB |
| simplex15 strong (my H; the author's differs, 909,383) | code.2 | 909,423 | 59,024 | 172,552 | 0.7 GB |
| Golay23 plain (author stopped at 10M) | code.0 | 20,543,341 | 1,361,755 | 3,863,679 | 12.3 GB |

By my reader only: Golay23 strong W 16,579,968; Golay24 plain W 21,496,711.

## NOT RUN
Those last two on the evaluator; the author's other 47 runs over the output cap; the author's scripts; the web sources; the linked-exact observer; box D beyond n=3; box C with m=3, n=4.

## Ideas (PROPOSED)
- The position column in the subset table is not needed: strictly rising syndromes over s valid indices already give a permutation. Without both its checks the banks still give 0 false claims; W falls 1.3–1.6% before the column itself is dropped.
- The parity-bit check in the extension is not needed either. For any e extra columns d(C) ≥ d(X)−e, so X may be any longer code that starts with G.
- An even d with odd words could use subsets up to size t+1 with d=2t+2, where only two sets of size t+1 may share a syndrome.

## Commands
`S` = scratch folder with `src/0363`, `ev/evaluator` and `work/0363`; set `SCR=$S`. In `scripts/`: `unpack_archive.py <author folder> $S/work/0363/arch`; `flat.py PROGRAM.json $S/work/0363/p.txt` and the same for the extension as `x.txt`;
`g++ -O2 -std=c++17` for `runv.cpp` and `box.cpp`; then `validate.py`, `bank.py`, `guards.py`, `mutbank.py p`, `mutbank.py x`, `bank2.py`, `cover.py`, `price.py`, `big.py <runs>`, `complete.py`, `lemma.py`, `codes.py`, `scale_check.py`, `double.py`, `recount.py`, `small.py`, `tally.py`.
The patch passes `git apply --check` on the author's tree and adds one file, so the sealed digests stay valid.
Compared with EXPECTED.md: the odd-t case for q=4 was there as the first attack; it is a proof fault, not a false claim. Nothing I expected to be missed (n=0, no rows, zero witness, d=0, d>n, repeated rows, zero columns, t>n) is missed by the programs.
