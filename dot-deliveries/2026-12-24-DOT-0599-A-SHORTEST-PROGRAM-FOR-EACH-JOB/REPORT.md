# SEALED — twelve measured programming pairs on final Edition 4

SOURCE (run on Linux by Dot): **156/156** frozen primary offers,
**63/63** independently designed supplemental offers, and **8/8**
fresh page-check offers return the independently calculated exact
mathematical answer with complete records and balanced committed
debits. No timeout, abort or stream cap. E3 era source carried over
unchanged to E4 has **exactly the same W/C on all 52 pairs**; new
programs improve W in eight of twelve jobs from n4 onward, one
only by n32, one never, and two tie. No claim these are shortest
programs, universal crossovers, or native speed measurements.

Key results at size32, E4 migration baseline→rewrite:
decimal digits 86081/9913→706/63 (~99.2% W saved);
bit test+set 10381/1325→444/69 (~95.7%);
equal-length binary lex compare 3828/263→178/2 (~95.3%);
power modulo17 16898/1236→1949/132 (~88.5%).
Dense repeated-shift population count gets worse (3952/315→6485/703)
even as record bytes decrease. Generic list reverse and maximum
tie. Reader materially improves our GCD comparison and adds two
better alternatives to simplistic packed writing.

## Bound inputs and reference evidence

618 SHA-bound inputs verified before use, byte count and SHA.
Base 8ba9ad8342462a56fa6176ba742d27f7528db4ee. E3 exact base
reference/ocaml; E4 final last-lines-four eight patch series scoped
to reference/ocaml, all context checks passed. No unlisted file
needed, no commit-wide extension, no PC or Git writes. Both staged
source trees 22/22 files exactly match the explicitly bound
0592 SOURCE-MATCH manifest (44 hashes), cached exact regular builds
also match its bound EXE.sha256. E3 executable SHA
889ac270d1d52c5831874d59cb5204dbe52cb32e3a1e264b66469600f1b9b919,
E4 SHA72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8.
Original Linux build OCaml4.14.1 / GCC14.2.0 / Python3.12.16;
no new installation or build claim. Source-matched and executable
hash-bound reuse avoids shared build-slot waste. Runs here on
Linux by Dot, reference evaluator only; no emitted C native run.

Primary JOBS, FORECAST, generator source and 156-start corpus
frozen before any run, corpus SHA95bfac00c10d4c22acf1b4a079c99e1967e7ab89e471b7ed2d02b123df9b92f9.
Separate exact untariffed DSL math check 156/156 before reference.
Each offer one shared lock, 30s child timeout, 4GiB RLIMIT_AS,
64MiB stream cap, 1MiB line cap. Stream per-line JSON and discard;
verify paid debit totals and ordinals vs each event's stated
committed total, no raw records saved. SHA-256 over all bytes
including LF; complete ordinary result compared with exact Python
mathematical expectation. Refund/stop isn't silently counted as
a pass. All 156 complete. 193,182,953 bytes streamed in primary
8.091381s summed child time (excluding lock waits). Supplemental
17,783,040 bytes in 1.165651s, plus page check eight rows.
Largest primary record17,315,466B. Peak RSS observed 10,264KiB
primary,10,404KiB supplement (Linux wait4 child process peak,
with wrapper, not logical live memory). No logical live-cell
trace exported by these runs; exact logical peak NOT RUN.
C is cumulative construction, not live memory. Host RSS is
dominated by process, interpreter and record transport for tiny
workloads; do not infer logical storage or universal host memory
speedup. Independent machine and compiled C both NOT RUN.

## Twelve pairs and price predictions

SOURCE: final E4 Table E4-b and DIVISION-PRICE §1;
E3 EDITION.md Table E3-b (old prices continue on the shared forms).
FORECAST.md is the original pre-run directional tariff prediction
for each job. The reference bill includes all operands/read/call
and comparison events, not just the expensive arithmetic row.
PROGRAMS.md gives readable recipes; jobs.py writes actual complete
Loom starts. TABLE.md has all 48 primary size rows (four sizes
each) with A3,A4,B4 W/C and A4/B4 bytes and RSS; TSV holds all
156 actual individual records' summaries, not raw bytes. Size
means the specified workload n, not uniformly bit width (e.g.
sqrt input n*n+n and divisor10 digit input137n+9). Input encoding
outside grant disclosed for tuple↔packed comparisons; the cost
of building such a representation from existing data is not
measured here. All first wins are within n=4,8,16,32 only.

| Job | Forecast versus measured W crossover | Construction |
|---|---|---|
| gcd | predicted small loss/close, actual primary B wins all; fair old baseline below | B wins all |
| powmod | smaller sizes forecast uncertain, actual B wins all | B wins all |
| sqrt | forecast >=16, actual only n32 wins | B wins n32 only |
| digits10 | forecast wins all, confirmed | B wins all |
| ones | forecast packed loses at larger sizes, actually loses all W | C tie n4, loses later |
| parity | uncertain crossover, B all W wins | B wins n4/8, loses16/32 |
| testset | expected from n8, actually n4 onward | B wins all |
| membership late | expected from n8, actually n4 onward | B wins all late |
| reverse | predicted tie, exact bill tie | tie |
| max | predicted tie, exact bill tie | tie |
| dot | mixed forecast, actually multiplication wins all tested | B wins all |
| lex | expected packed win late, all n4 onward | B wins all late |

Eight jobs win at n4 onward in the primary family; sqrt begins
only at n32, not an unmeasured asymptotic claim. Record bytes
are a different metric: popcount shrinking loses W/C but reduces
record bytes at every width, because one bulk event is reported
compactly. Zero change in paid W/C for A3→A4 doesn't imply byte
identity: editions differ in record encoding/access witnesses.
Largest absolute record size change A3/A4 digits10 n32 is562,813
bytes. The illustrative old arithmetic is careful but not globally
optimal; independent supplement corrects the weakest comparison.

## Independent reader (three jobs) and controls

Reader-three-jobs.md is the other reader's independent
algorithm/price derivation, no lead source, results or lean seen.
We translated that pseudocode into the same simple expression
builder, independently checked the mathematical results and ran
63 supplemental starts. Same machine and reference; this is an
independent algorithm design, not independent implementation
runtime or independent source compiler. READER-RUN-FREEZE and
generator SHA predate supplemental execution. Corpus hash command
failed initially due hyphenated math-check module import, then was
recomputed from the unchanged frozen source via importlib before
reading any supplement result: transparent erratum, no corpus-hash
precommit claim for this panel (generator and selection were frozen).
All 63 complete and expected.

1. **GCD corrected baseline.** Reader points out x=3n+1,y=n has
   three subtraction steps to 1, then early termination should
   return1; our original subtract program unnecessarily repeated
   n−1 subtractions in the final stage. That exaggerates the
   improvement. Both reader versions get the same early zero/one
   checks. Reader n2: guarded sub584/42, div296/22; n32 guarded
   sub804/50, div388/22. Primary n32 sub3577/287, div331/22 is
   less fair. Use the guarded comparison for the family: 51.7%
   W saving rather than90.7%. Doubling-rem alternative n32
   841/57 here (small quotient and extra checks costly).
   Generic imbalanced x257,y16: sub3823/276, double1004/71,
   div420/25. No universal division speedup; reader's hand price
   for x13,y4 div86/6 vs three sub119/8 excludes overhead, fits
   qualitative result. Forecast corrected not retroactive.
2. **Dense popcount.** Reader uses pure alternating low0 word
   x10,170,43690; same mathematical count n/2. n4 tuple401/26,
   shift443/26, ready-mask groups462/31. n8 tuple842/57,
   shift997/69, groups867/76. n16 tuple1799/132, shift2429/210,
   groups1600/188. Grouping can save W by n16 while costing more
   C, not automatic dominant. Masks provided as input, setup
   unbilled. The reader's group mask algorithm checks actual
   low counts rather than substituting parity for popcount.
3. **Membership.** Reader mask37, set{0,2,5}: query0 ordered
   scan75/6, packed84/7, direct dense lookup46/5, specialized
   literal compares28/2. Query5 scan264/17, packed71/2,
   dense60/5, literal93/6. Query16 packed68/2 vs scan336/21,
   dense50/5. Packed wins vs late scan, not vs prepared dense
   array; tiny fixed set literal comparison can be best.
   Direct bitmap guard handles out-of-range. Ready-mask creation
   and dense storage cost are outside grants; don't suggest
   forming 1<<huge query when right shift has far row.
4. Original testset base index is already1 on the dense pattern;
   separately run n32 index17 clearing-to-set (old0 then set)
   on all three arms, 3/3 expected; exact bills A4
   10381/1325 and B4 444/69 unchanged. Not counted in 156.

The four primary controls are two n32 membership (early hit,
miss) and two n32 lex (early difference, equal). Early membership
85/9 vs204/33 is a direct counterexample to "packing always pays".
Late miss 2120/134 vs139/4. Early lex 188/15 vs178/2,
equal3928/271 vs178/2: still packed W wins in this measured
early case, so don't fabricate contrary result. The representation
equivalence requires equal-length binary lists; unequal length
would invalidate the encoding claim.

## Rules and price incentive for later

RULES.md gives eight conditional writing rules and relevant
counterexamples, PAGE.md the novice two-screen four-pair page.
The page script independently checks actual bills against printed
values; eight fresh verified runs preserved, not stale arithmetic.

No tested true perverse *host performance* incentive is established;
logical prices deliberately include header-reserved work and all
constructed digits. The strongest candidate for later study is
header-only left shift reservation at bit-width thresholds.
For x=1, amount15: a1,b4,R16,p6,T24,gamma20, W65,C16.
Amount16: a1,b5,R32,p7,T28,gamma37, W103,C17.
Only one actual additional digit, but 38 extra logical W (58.5%).
This is exact calculation from E4 row, not timing evidence.
Right shift has different reserve and far constant-result case.
A later edition could ask whether an independently certified
amount bound can be admitted without changing pre-quote read/failure
promises; not a requested change to settled E4. The reader's
membership example shows why a right-shift bit test avoids the
unnecessary giant left-mask reserve. For dense count, high logical
shift bill reflects repeated genuine digit work; removing that
price would be wrong if it concealed quadratic construction.
User-facing advice use the better algorithm/representation rather
than optimize billed W by hiding conversion or weakening promises.

Status scope: all requested finite job families, size grid,
source, program examples, page verification, independent reader's
three algorithms and exact comparisons delivered. Logical live
cell peak, compiled/native performance, arbitrary sizes, optimal
program synthesis and stronger format conversion cost NOT RUN.
