PROPOSED VERDICT: PASS WITH NITS. Every number I checked is right. Three sentences of the conclusion do not follow from them and must be changed before the result is cited (patches here).

W is work, C construction. "Without" means: the same draft edition without `and`, `or`, `xor`, `shl`, `shr`, as the author allowed. Paths below are in the author's folder.

## Faults

**1. The way without the operations is far from the best, so the gains are overstated, most in the sieve.** REPORT.md, first line, §2 ("Every full arm beats none strictly") and the table of §3. SOURCE: my programs (sieve and packing frozen before I opened the author's, the other four written after), run in two evaluators. Medians over the author's own inputs (all 28 rows: `RESULTS-rivals.txt`):

| Task, size | Author with | Author without | Mine with | Mine without |
|---|---:|---:|---:|---:|
| sieve 22 | 4889 | 576,631 (×118) | 838 | 2271 (×2.7) |
| pack 16 | 632 | 73,991 (×117) | 620 | 2802 (×4.5) |
| sets 16 | 416 | 40,182.5 (×97) | 394 | 2781 (×7.1) |
| reachability 5 | 3351 | 105,509 (×31) | 2186 | 424 (×0.19) |
| parity 16 | 4199 | 15,952 (×3.8) | 290 | 2202.5 (×7.6) |
| scale 16 | 5058 | 8499 (×1.7) | 343 | 1842 (×5.4) |

- Packing needs no table: x + y·2^16, then one `divmod` by 2^16 gives both fields. The author's program extracts digit by digit.
- The others hold tables in literal tuples (at most 1056 slots) and cut numbers by `divmod`. A literal costs 1 to read whatever its size (E3-b, `literal.read`), and the author uses written masks in the same way.
- On 1431 of the 2040 inputs mine without is not dearer than the author's **with**. Of the 28 rows, mine without beats mine with in six (fault 5).
- §2 says "Every full arm beats none", true of its own two arms only. The report warns of this itself ("may be a stronger rival", "Do not market the large ratios"), so this is a matter of wording, not of hidden data.

**2. `xor` has no gain in either program that uses it.** REPORT.md §3 (maximum 25,857; "still positive", 292); DESIGNER-PAGES.md, page 1, third paragraph.
- Sieve: the marked set lies inside the full set, so `xor(marked, all)` = `sub(all, marked)`. In my sieve at 22 both cost 145 and the runs are equal, W/C 838/79.
- Sets: `or` and `and` are formed anyway, and `sub(or, and)` is never dearer than `xor`. INFERENCE, proof: sub costs a+b+a+4p+2(m+1) with a = max of the widths and b at most their min; xor costs the same with b = min.
- The author's rival forms `or` and `and` a second time (PROGRAMS.py, `algebra`), which is where the 292 comes from.

**3. The order "AND/OR > shifts > XOR" does not follow.** REPORT.md §3, last sentence; DESIGNER-PAGES.md "keep AND and OR first". The deltas compare unequal uses (12,799 `and` against 680 `shl`) and unequal emulations. By price alone `or` = x+y−and costs ×3 at every width, while a missing `shr` costs ×5.8, ×40, ×367 at widths 8, 64, 512. So: `and`, `shr`, `shl` first, then `or` and `xor`.

**4. The sieve task does not depend on its input, and its program does too much.** PROGRAMS.py task 3. The answer is the primes up to n for every allowed premark, so the constant 665772 answers n = 22 for W/C 2/0. Also j needs to run only to √n: 3 steps instead of 21, W 838 instead of about 4889, in both arms. The report should say so.

**5. Small sizes.** At 4 digits, and in reachability at 3 to 5 vertices, tables are cheaper than the operations: sets 22 against 148, pack 33 against 220, parity 25 against 55, reachability 106, 234, 424 against 514.5, 1185, 2186. INFERENCE: at the draft's prices a 4-digit `and` (42, with reads 44) loses to two `get` from a 16×16 literal (at most 15). This is a finding about free literals as much as about the operations, for the pricing pages. The size of the program text has no price.

## What each operation is worth
SOURCE for the numbers: `RESULTS-costs.txt` (table E4-b; reads included; 8 and 64 also run in an evaluator, 512 from my calculator). Price of the operation, then the factor of the best way I found by the others. Leading terms at width n: `and`, `or`, `xor`, `add`, `sub` all 5n.

| Operation | By the others | 8 | 64 | 512 | Lost without it | Lean (PROPOSED) |
|---|---|---:|---:|---:|---|---|
| and | x+y−or; 15n | 68, ×3.0 | 360, ×3.0 | 2612, ×3.0 | constant, if `or` or `xor` stays | keep one of the three; this one |
| or | x+y−and, or xor+and; 15n | 68, ×3.0 | 360, ×3.0 | 2612, ×3.0 | constant 3; clearness | keep for clearness; may be left out |
| xor | or−and; 15n. With `and` alone x+y−2·and; 20n | 68, ×3.0 | 360, ×3.0 | 2612, ×3.0 | constant 3, or 4 without `or`; nothing if or and and are at hand | first to leave out |
| all three | halving, 4-digit table: with shifts of order n·log n, with `divmod` of order n² | 68, ×7.0 | 360, ×31 | 2612, ×53 | grows; with `divmod` alone ×11, ×109, ×755 | never leave out all three |
| shl by n/2 | mul by 2^k: 4(a+b)+8p+2ab, b = k+1 | 71, ×2.5 | 369, ×13 | 2627, ×101 | factor grows with n; a run-time amount also needs 2^k | keep |
| shr by n/2 | divmod by 2^k: about 6k(n−k) | 44, ×5.8 | 174, ×40 | 1088, ×367 | factor grows with n | keep |
| shift by 1 | x+x; divmod by 2 | 51 ×1.4; 48 ×4.7 | 231 ×1.6; 228 ×6.5 | 1587 ×1.6; 1584 ×7.2 | constant | – |
| mul n·n | add, and, compare per digit | 240, ×6.7 | 8776, ×8.0 | 528,480, ×7.7 | constant about 8, and clearness | keep |
| divmod 2n by n | shl, compare, sub, add per digit | 642, ×2.5 | 26,202, ×2.6 | 1,585,266, ×2.5 | constant about 2.5, and clearness | keep |

The factors include 2 reads in the native price; the native prices of the last two rows are without them. The last two rows are a count of events without calls, not a run. INFERENCE: `mul` and `divmod` save only a constant once the shifts exist, the shifts save more than any constant once `mul` and `divmod` exist.

## The other four programs, by reading
Same result, same input and same set-up in both arms: yes for all six. Input reading, calls and literals are paid in both.
- **Sets:** fair but for sharing (fault 2).
- **Parity:** its popcount by `divmod` is most of the price in *both* arms: 4199 at 16 digits, where `and` with two table look-ups costs 290. This hides the gain of `and` (×3.8 shown, ×7.6 by mine).
- **Reachability:** right; n−1 passes are enough, n are run in both arms. Marking in place is right too.
- **Scale:** the highest digit is most of the price in both arms and has nothing to do with the shifts. The shifts alone gain more than the ratio 1.7 suggests.

## Which sentences can be relied on
- SOURCE, checked: all of TABLES.md's first table; 2,040 inputs and 14,280 + 6,120 matches in the archive; the maxima and minima of §2 and §3; the operation counts 12,799/8719/680/680/680/5048; the hand example 40/2 against 116/8 (by reading); three capped runs, honestly shown as not passed.
- INFERENCE, right: the identities and their proofs for numbers; `and` at a = 1024, b = 1 reads one digit of each operand while γ = 2050; `shl` at 8 by 8 reserves 23.
- Reliable with its own caveat: "Keep all five if affordable".
- Not reliable: any ratio or maximum as the worth of an operation; the order of priority; "useful" for `xor`.

## Evidence
| Check | Result | Planted fault |
|---|---|---|
| `FREEZE.md`: 9 programs, prices by my calculator, large events by hand; then `e4.mjs` | 9 of 9 equal in answer, W, C, events | γ of `and` one digit short: 4 differ |
| `recompute.py`: the author's six programs written again; both arms, all inputs | 4080 of 4080 equal to the archive, 28 of 28 table rows | same fault: 1700 arms and 23 rows differ |
| `rivals.py`: both my ways on all 2040 inputs; first input of each size in `e4.mjs` | all answers right, 56 of 56 runs equal | `xor` for `or` in a table: caught; γ fault: caught |
| `run_reference.py`: reference evaluator, base feefe95b with the four E4 patches (b14 capture has the expected digest) | 65 of 65 equal | γ fault: 27 of 65 differ |
| `costs.py` | 72 runs at 8 and 64 equal | γ fault: caught |
| Patches | `git apply --check` passes in a scratch copy | altered line: refused |

The author's file PROGRAMS.py was first opened after the freeze. My mask test in the frozen sieve goes only to √n; that was in the freeze.
`panel.jsonl` is the decoded archive (its digest is right) and is not copied here.

**NOT RUN:** the author's scripts; the author's native sample (24 runs); a table-free way without `and` better than the author's one-digit recursion (a rival without tables for sets, parity, reachability or sieve is therefore not shown); width 512 in an evaluator; the six rivals on every input in an evaluator; a proof that my programs are the cheapest. Mine without is an upper bound.

## Corrections
`REPORT.patch`, `DESIGNER-PAGES.patch`, `HANDOFF.patch`. They change words, no number of the author's. If applied, the digests in OUTPUT_BINDINGS.json must be made anew; the repository's habit is an addendum or an `-R1` folder.
