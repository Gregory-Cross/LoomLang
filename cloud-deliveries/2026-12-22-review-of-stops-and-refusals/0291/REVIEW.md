# Card 0291: the check of an offer through ordered indexes

## Verdict: PASS WITH NITS as a result; don't install it now

The author's check is right. Put into the runtime unchanged, it accepts and refuses exactly what today's check does, with the same cause at the same place, on every offer tried (17,148,655). Its proofs hold and its table of counts is right.
It isn't faster: on ordinary offers the check takes 1.1 to 8 times as long. It wins only when many labels collide in today's table.
It also doesn't bound the check. One long decimal numeral already makes today's check and the new one equally slow, with a far smaller offer than a collision needs. **Today's index is not worth replacing by itself.** If a bound on the time of the check is wanted, the reading of numerals comes first (finding 4), then the list of names (finding 5), then this tree.

Use it for: the proof that a finished child may stand for its content; the statement of the order of the faults; the fragment, as a reviewed answer kept for the day when offers come from strangers; the separating offers here as tests.

## Findings

1. SOURCE, the answers are the same. The fragment compiles as written, with no diagnostic under -Wall -Wextra at -O0 and -O2, in both builds of E3 (`compile.out`). The machine code for E2 and E1 doesn't change by a byte. Compared after each run: the cause, the entry and slot of the fault, the path to it, every resolved label, the zero flag. Three sides: today's code, the new code, and an oracle that compares whole unfolded terms and uses no index. No difference (`run.out`). 500,000 whole starts through `m1_program_run` give the same status, words, pool order and owners.
2. SOURCE, the proofs.
   - Equal children are equal entries: right. Children are finished before their parent (a1_runtime.c:495-516), and each finished entry differs from the earlier ones (335-342).
   - The order of the faults: right, because the walk isn't touched. The three faults of the walk are interleaved, not three passes. A check that walks first and compares contents afterwards names another fault; the smallest offer is `separators/contents-after-all-walks.json`. So the author's plan B may sort labels and handles, but not contents, as the report says.
   - Height: right. The greatest height for 700,000 entries is 27, and the path holds 131. `counts.py` recomputes the table another way: 26, 11,433 and 2,103,608 comparisons, heights 4, 14 and 23, merge sort 25, 8,977 and 1,568,929. All agree.
   - Reads: right. A comparison reads at most the incoming key and a constant, so the sum is (keys + bytes) x height.
   - Storage: right. Both sides make 18 requests of their own. Each was refused in turn on 20,000 offers: `memory guard` each time, nothing left over. The new indexes take 56 bytes for each entry, today's 40 to 72.
3. SOURCE, the savings (`measure.out`; time of the whole check, best of many runs, one machine).

   | offer | text comparisons (bytes) today | new | number comparisons today | new | time today | new |
   |---|---|---|---|---|---|---|
   | numerals, 10 | 3 (8) | 41 (84) | 1 | 25 | 1.0 us | 1.5 us |
   | numerals, 1,000 | 271 (560) | 10,539 (32,188) | 455 | 8,564 | 72 us | 434 us |
   | numerals, 100,000 | 30,662 (64,942) | 1,836,006 (7.4 M) | 32,082 | 1,518,441 | 10.9 ms | 56.3 ms |
   | mixed, 10 | 9 (26) | 64 (135) | 0 | 8 | 0.7 us | 1.1 us |
   | mixed, 1,000 | 1,206 (4,110) | 23,836 (64,244) | 97 | 3,789 | 61 us | 502 us |
   | mixed, 100,000 | 122,871 (0.5 M) | 4,166,512 (13.8 M) | 8,050 | 695,671 | 15.8 ms | 100.8 ms |
   | long labels, 100,000 | 30,349 (1.4 M) | 1,836,006 (88 M) | 32,082 | 1,518,441 | 18.9 ms | 68.7 ms |
   | colliding labels, 128 | 8,131 | 952 | 51 | 769 | 29 us | 27 us |
   | colliding labels, 1,024 | 523,779 | 11,075 | 485 | 8,804 | 1.1 ms | 0.36 ms |
   | colliding labels, 4,096 | 8,386,563 | 52,543 | 2,190 | 42,382 | 18.5 ms | 1.7 ms |

   Bytes hashed by today's code are not in the table: each text is read once more for its hash, at each insertion and each lookup. Reads of slots and of the texts of a case are not counted apart; the new code's count includes the texts of its cases.
   INFERENCE: the two are equal near 128 labels that all collide. Today's count is n(n-1)/2, and 4,096 gives it to the last few. At 2.2 ns each, 1 second needs about 30,000 colliding entries, roughly 0.7 MB or 9% of the limit of 8,000,000 bytes. With about 500,000 entries (the whole limit) it is 1.25 x 10^11 comparisons, at least 4 to 5 minutes. I built no larger family than 4,096.
4. SOURCE, a slower case that no index cures. `m1_nat_parse` (m1_nat.c:28-49) multiplies the whole number by ten for each digit. One numeral of 200,000 digits takes 1.93 s in both checks, four times as long for each doubling. INFERENCE: one numeral of about 7,999,000 digits takes about 50 minutes, and `name_numerals` (a1_runtime.c:580-596) reads it once more. One second is reached at about 143,000 digits, 1.8% of the limit. Nothing in front stops it: a1_emit.py:13 lifts the limit of digits on purpose. The author says that decoding "remains a cost", but not that it is the greatest one. PROPOSED: read nine digits at a time (nine times fewer passes, a few lines), and copy the value in `name_numerals` in place of reading it again. This keeps the square; a split in halves removes it.
5. SOURCE, another list that grows. `lookup` (a1_runtime.c:165-169) walks a plain list of every numeral of the offer, for each paid sum, difference and length; each new result is put on the list too (1109). One search that finds nothing takes 0.41 ms with 100,000 numerals and 2.2 ms with 500,000. INFERENCE: with a large catalogue or a long loop, that costs far more than anything this card saves: 25 paid sums cost as much as the whole check of 100,000 numerals. PROPOSED: give the numerals a table like that of the contents.
6. SOURCE, a small weakness of today's hash. A natural starts from hash 0 (a1_runtime.c:312-314), so low zero limbs leave no trace: 1 and 4,294,967,296 have the same 64-bit hash, and so has every j x 2^(32k). The answers stay right, since equality decides (337-338). It is harmless in size: 5,000 powers of two give 5.7 million comparisons, 9 ms beside 135 ms of reading them. PROPOSED: mix the kind and the count of limbs in first, one line. It also shows that "compare only the hash" is wrong with two entries: `separators/highest-limb-only.json`.
7. SOURCE, one difference between today's image and the evaluator, not the author's. If a literal and a reserved label both name no entry, the image names the literal first (a1_runtime.c:568-575), the evaluator the reserved label (program.ml:1489-1494, before its walk of the sites). Both refuse. The pages give no order. The writer in front refuses such a literal before there is an image, so no normal run shows it. Smallest document: `separators/reserved-before-literals.json`.
   Otherwise the evaluator refuses the same set as the check on 4,404 documents, with the same first fault and the same place (`evaluator.out`).
8. SOURCE, the evaluator is slow on the same kinds of offers. 8,000 tuples with eleven equal first slots take 3.2 s against 0.12 s if the first slot differs (the library hash reads only the beginning). One numeral of 50,000 digits takes 17 s (`reference_time.out`). This matters for the size of tests only.

### What to correct in the delivery

- SOURCE, nit: the model's hash starts from 1469598103934665603. The runtime has 14695981039346656037 (a1_runtime.c:173); one digit is lost. So the "source model comparisons" of RESULTS.json are not today's counts. The agreement of the answers doesn't depend on it.
- SOURCE, nit: a parameter named `outcome` hides a sort of a1.h:174. Rename it.
- SOURCE, nit: the fragment is for E3 alone, so the file grows by 184 lines and holds two indexes of texts side by side. PROPOSED: if it is ever installed, use the text index for E2 also.
- PROPOSED: say in the report that the bound is on the index alone, and name the reading of numerals.

### If the time of the check must have a bound: other answers

PROPOSED. (a) Do nothing while the offers are our own: today's case; my lean, with findings 4 and 5 taken first since they gain on honest offers too. (b) Keep the table and count the steps of each search; past a fixed number, build the tree from the entries so far. Ordinary offers keep today's speed, the bound is the tree's, and the answer never changes; it costs both codes. (c) A secret start value for the hash: short, but the time is then no fact of the offer. (d) The author's tree alone: simplest to prove, 3 to 8 times slower from 1,000 entries on. If a bound is wanted I prefer (d) for its proof, unless the check shows in a measurement of real starts. Trigger: the first offers from outside.

## Wrong versions and their smallest offers

44 wrong versions (39 change an answer), each compiled and compared with the oracle (`mutants.py`, `hunt.out`). Size is counted by entries, then slots and roots, then bytes, over the offers named in `hunt.py`; "smallest" means among those. The offers are whole start documents in `separators/`, all run on the evaluator (`separators.out`).

| wrong version | smallest offer (pool; roots if they matter) |
|---|---|
| only the hash compared, or its low half | a=1, b=2^32 |
| zero equals the empty tuple | a=0, b=() |
| a case equals a tuple of its payload | a=0, b=(a), c=case a/2/0 of a |
| choice name / count / number ignored | a=0 and two cases of a that differ in that text alone |
| arity ignored | a=(), b=(a) |
| last slot ignored | a=0, b=(a,a), c=(a,b) |
| slots as a set | a=0, b=1, c=(b,a), d=(a,b) |
| slots compared by address | a=0, b=(a), c=(a) |
| the spelling of a natural compared | a=0, b=0 in binary |
| lowest limb only / highest limb only / limb count only | a=0, b=2^32 / a=1, b=2^32 / a=0, b=1 |
| limbs of one side reversed | a=2^32, b=2^32 |
| binary digits read from the highest | a=2^32, b=2^32 in binary |
| handles before labels | label a twice and handle h twice |
| contents compared after all walks | a=0, b=0, c=(c) |
| cycle reported last | a=(a,z), z missing |
| missing slot reported last; slots from the right | a=(z,a), z missing |
| entries from the last | a=0, b=0 (another place, the same words) |
| reachable entries only; a direct cycle not seen | a=(a), no root |
| a shared entry taken for a cycle | a=0, b=(a) |
| only the offered handle resolved | no entry, h -> z |
| an unmapped offered handle refused | nothing at all |
| literals not looked up; reserved before literals | no entry, literal z; with reserved z too |
| rotation loses a child | five numerals a to e and their tuple |
| single rotation the wrong way; root not moved | a=0, handles ~, b, a, the offered one a |
| search turns the wrong way | a=0, handles b, a, the offered one a |
| labels by the first byte; by signed bytes | handles aa and a; handles e-acute and a |
| heights never updated; only the parent balanced | 133 sorted labels: the path of 131 is full, and a sound offer ends as incomplete |

Five give the right answer on every offer:
- `written-labels-compared`: labels are unique, so comparing them is the same relation, only dearer. This one is not an error.
- `limbs-from-the-lowest`, if used for both sides: another total order with the same equality. Not an error either.
- either double rotation missing: only the shape shows it (three handles, `hunt.out`, last columns). In four orders of up to 600 labels the height rose from 11 to 12.
- an index not freed: only the test of storage shows it.

So a test of answers alone doesn't guard the balance. A test of the tree needs the check of its heights, or the 133 labels.

KEEP.jsonl has 31 offers. Two are duplicates if the same wrong versions show in them and the same fault is named first at the same kind of place. Left out as covered: those that `development/a1_offer.py`, `a1_e2_rows.py` or `e3_offer.py` already has, those the reader in front refuses, and the literal/reserved one. `separators.out` gives the reason for each. The columns for the child are from today's C code by the harness's reading of the same rule, not from a real image.

## What was run

| check | size | result | seen to fail with |
|---|---|---|---|
| compile, 4 editions x 2 levels x 2 texts | 16 | no diagnostic; E2 and E1 the same code | - (gcc refused my first, broken integration) |
| all offers of 0, 1, 2 entries, with up to 2 admissions, 1 literal, 1 reserved label, 2 offered handles | 2,652,666 | 0 differences | most of the 36 wrong versions that offers of up to 3 entries or the small families below show (`hunt.out`) |
| all of 3 entries, one admission | 397,535 | 0 | the same |
| all of 4 entries with distinct labels, one admission | 10,556,001 | 0 | slots as a set |
| pairs of 125 naturals of up to 3 limbs, two spellings | 62,500 | 0 | the six limb errors |
| 1 to 3 labels or handles of 7 texts (beginnings of one another, bytes over 127) | 6,384 | 0 | first byte, signed bytes |
| all orders of 1 to 8 labels or values | 1,273,569 | 0, trees in order | rotation loses a child |
| random, up to 8, 20 and 60 entries, up to 3 faults | 2,200,000 | 0 (none capped) | - |
| up to 600 labels in 4 orders | 2,400 | 0 | heights never updated, only the parent balanced |
| address and undefined sanitizers | 693,022 offers of the kinds above, 50,000 whole starts | clean | index not freed |
| whole starts, and with the guards of development | 500,000 + 50,000 | 0; 27,184 reports, 392,596 invalid, 80,220 done in the first | 8,517 differences with a case taken for a tuple |
| each request for storage refused | 360,000 on each side | clean | index not freed |
| evaluator against the statement in Python | 4,404: 1,923 accepted, 2,481 refused of 8 kinds | same set; 7 named another fault (finding 7) | `evaluator-planted.out`: 107 differences; 492 other places |

Contents in the enumerations: 0 and 1 and 2^32 in both spellings, every tuple of up to 2 slots, four case descriptors, slots among the labels and one that no entry has. The oracle's own spelling of naturals halves a decimal text.
Expected and found: EXPECTED.md guessed "2 to 4 times slower" for the tree; it is up to 8. It guessed that numerals are quadratic; confirmed.

To run again: `compile.sh`, `run.sh`, `hunt.py`, `measure.sh`, `counts.py`, `evaluator.py`, `separators.py`, `reference_time.py`; each names its arguments in its first lines.

## NOT RUN

- No real image, no Windows, no clang build of the pinned compiler, no child process: the decoder in `child.c` was read, not run. The harness gives each text its own address, as the decoder does.
- Refused storage inside the reading of numerals (m1_nat.c), which neither side changes.
- Colliding offers above 4,096 entries and numerals above 200,000 digits: larger figures are extrapolated.
- A program run after the check: `a1_root` is a stub. Finding 5 is a measurement of the search alone.
- The proposals of findings 4, 5 and 6 were neither written nor measured.
