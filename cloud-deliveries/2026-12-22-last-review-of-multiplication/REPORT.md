# Last review of the edition with multiplication, division and bitwise operations

**Verdict: not yet ready as it stands; ready once the corrections marked *must* in [CORRECTIONS.md](CORRECTIONS.md) are in the text.** They are sentences. No price, no rule and no byte of a kept record changes by them. A second evaluator, written from the text alone in JavaScript, gives the same bytes as the author's program in all 113,334 compared runs. The proof of the division price holds. The numbers that the C functions give are right.

**Still open**
- **Two choices for the owner.** (1) T10: the emission of a product with a zero factor shows the digits that are really read. This changes the records of two kept starts, `mul-0-5-F` and `mul-5-0-F`. (2) Whether the pages stay untouched (T9, my advice).
- **One defect in the C** (part 4): `nat_shl` and `nat_shr` answer *true* with a wrong number, or read outside x, if they are given a shift that doesn't belong to x. A caller that keeps the rules never does that.
- **BUILD-ORDER.md needs more than a sentence.** Followed as written, it would let `mul` and the other six names pass under E3's profiles (part 7). This doesn't stop the adoption of the text.
- **NOT RUN:** any compiled Loom program; the reference evaluator, also not with the new rows; the pinned Windows compiler; clang's address checker; the author's own check scripts.

Labels: statements about files are SOURCE, results of my runs and arguments are INFERENCE, new texts are PROPOSED. Parts 4, 5 and 7 were worked out by two subagents. I ran or read again what the findings named here rest on.

## 1. Sentences with two readings

I wrote the evaluator before I opened any answer. Where the text left a choice I noted it; `evaluator/two_readings.mjs` makes the smallest start for each. My guess was the author's reading each time, so no difference of bytes would have shown these places.

| | Place | What is wrong |
|---|---|---|
| T1 | MEMBERS, `failure` of a rejected rule | `payload_depth` has no meaning given. For `non-empty-payload`: the depth of the pattern, or one more? |
| T2 | MEMBERS, *bare none* | An analysis whose chosen body is a bare none: whose `origin`? The text answers only for a let |
| T3 | MEMBERS, `argument` | "The payment that supplied the subject of its analysis" ends nowhere if the subject is itself a bare none |
| T4, T5 | MEMBERS, lines of a run; EDITION, interruptions | A paid ruled call that is stopped at `commit`: one sentence asks for a `rule-selection` line, the other forbids it. For a refusal it is the other way round |
| T6 | MEMBERS, lines of a run | No matching rule inside an open analysis: are there cut lines? Only E3 says no |
| **T7** | EDITION, operands | **False, not only unclear.** "with visits 1 and 2, and both operands have the same name": in a definition that runs twice the visits are 3 and 4, and a shared child that is an operation gives two values, `["formed",1]` and `["formed",2]` |
| T8 | EDITION, beginning | No order between this text and the pages of the evaluator |
| T12 | EDITION, digits read | The last sentence forbids what the sentence before it allows |

T1 to T4 and T6 lie in the paragraphs on rules, analyses and stops, where the task told me to look first.

## 2. The second evaluator

`evaluator/e4.mjs`, about 580 lines of JavaScript, without any library. Its predictions for the 267 starts of the author were committed before I opened `checks.json`, the records or the program (commit aa4ddde).

| Runs compared, whole records by digest | Runs | Different |
|---|---:|---:|
| the author's 267 starts, both observers | 534 | 0 |
| all pairs 0..23 for ten operations, five grants, shared operands included | 57,600 | 0 |
| random programs over all forms: rules, recursion, analyses, lets, stops | 19,200 | 0 |
| long numbers, up to 3,000 digits, word edges | 6,000 | 0 |
| the certified stop of `shl` and the far row of `shr` | 12,000 | 0 |
| operands formed in the run, zeros often | 18,000 | 0 |

The four random kinds have 27,600 different starts. Every one of the sixteen new rows was met paid, refused and stopped at `hold` and `commit` (`evaluator/COVERAGE.txt`, counted over 17,700 of the random starts). `evaluator/RESULTS-compare.txt` has the endings by kind.

**No difference, so no error of either program.** Differences that I met on the way, and whose they were:
- *My generator, three times.* Neighbouring seeds gave shifted copies of one stream; those runs are not counted. Some documents had a site that nobody reaches. Some used the name `f.r0.b0` for two binders.
- *A limit of the author's program, not an error of the text.* It accepts the last two kinds of document and a definition without rules, where E3-a and E3-d ask for exit 2 or a report. It says itself that it doesn't judge such grounds. So its exit code is no evidence for faulty documents. My evaluator gives the 24 reports of E3's `byte-cases.json` that apply here, byte for byte.

**Planted faults:** 33 in copies of my evaluator, all noticed, the unchanged one silent. The first round missed "0/n keeps the divisor's name", because no random start returned such a pair from a computed zero. The population of formed operands was added for it, and it notices the fault 514 times in 2,500 runs (`evaluator/RESULTS-planted-faults.txt`).

## 3. The price of division

**The proof holds.** INFERENCE · I followed each step by hand:
- *Load:* n < 2^a and a−K = b−1 give u < 2^(b−1) ≤ d; for b = 1 it is 0 < 1.
- *Round:* 2s+x ≤ 2d−1 < 2^B, so nothing is lost by the shift, and after the conditional subtraction 0 ≤ s' < d.
- *Widths:* bits(q) ≤ K, bits(r) ≤ b, so c ≤ a+4 = R.
- *Count:* 2(B+K(3B+1)+b)+3 = 6KB+2K+4B+1, and only a and b enter.
- *Fields:* eight are enough; the largest states, 13 and 11, are below 2^p, as p ≥ 4.
- *Bounds:* 64/23 and 64/19, with equality only at a = b = 1; the polynomial 142KB+14K+28B−354 is right and is 0 at K = 1, B = 2. The page's comparisons with the old price and the old schedule are right too.

`division/schedule.c` carries out the schedule action by action, written from the page. 186,713 divisions: all with a, b ≤ 9, and all pairs of the widths 1–3, 30–34, 62–66, 95–97, 126–130, 191–193, 255–257, with n = d and quotient 0 among them. Value, widths, count, skipped actions and digits read are as the page says. Two planted faults were noticed. The formulas alone: all 245,350 pairs of widths up to 700.

| a, b | K | γ | w |
|---|---:|---:|---:|
| 32, 32 | 1 | 333 | 530 |
| 33, 32 | 2 | 533 | 732 |
| 64, 1 | 64 | 905 | 1,104 |
| 64, 32 | 33 | 6,733 | 6,994 |
| 64, 64 | 1 | 653 | 986 |
| 65, 64 | 2 | 1,045 | 1,380 |
| 128, 1 | 128 | 1,801 | 2,136 |
| 128, 64 | 65 | 25,741 | 26,202 |
| 128, 128 | 1 | 1,293 | 1,890 |

A quotient of 0 has the same price as any other at these widths, since the price knows only a and b; 2B actions of each pass are then skipped.

## 4. The C functions

All of `a4_nat.c` and `a4_nat.h` was read. Details, exact texts and tests: [c-functions/C-REVIEW.md](c-functions/C-REVIEW.md).

- **Limits.** Each limit in `a4_nat.h` is the real one, with 64 and with 32 digits in a `size_t`. The first width beyond it answers `A4_CAPACITY`. No accepted price wraps.
- **Values.** No difference in 1,881,835 cases in each of three builds, and in 825,368 in each of two 32-digit builds. 30 planted faults, all noticed, one of them only after a family of inputs was added.
- **Defect.** x = 2^32+9 with the shift {width 4, amount 0}: both shift functions answer *true*; I repeated this. The correction is two lines in each function, tested.
- **A quote that should refuse.** `a4_price` with the zero mark set and b ≥ 2 quotes the row `divmod.zero`. Proposed: `if (zero && b==1)`. NOT RUN.
- **Ranges.** In `a4_nat.c` the words read through the counted access are exactly those of the ranges, except for the product with a zero factor. The width of an operand is taken from its top word, which can lie outside; the header should say so.
- **An older function reads less too:** `nat_sub_floor`, if the difference is 0. For 0 − 2^32 it reads no digit. So the sentence "it may do without some" is needed also after T10.

**The product with a zero factor.** The two answers are: change `nat_mul`, or change the row. **Change the row**, but without a special case: the emission shows digits 0 to min(a,c)−1 and 0 to min(b,c)−1, as the bitwise rows do (T10, T11). For a product above 0, c ≥ max(a,b), so nothing changes. With a zero factor c = 1, both ranges are 0..0, and that is what the function reads.
- Making `nat_mul` read all words would be work with no use, done only to make a sentence true.
- *Cost:* the reference's second scan then ends at column c−1. MUL.md doesn't say where it ends, so this is a small decision. The price stays; it reserves the full scan, as it does for skipped steps of a division.
- Of the 534 kept digests four change: the two starts named above, for both observers.
- The comments in the C and its header, `cases/rows.py` and the two starts' records follow.

## 5. The changed sentences

**As a list they change no earlier edition. Written into the pages they would.** Details: [pages/PAGES-REVIEW.md](pages/PAGES-REVIEW.md).
- All 26 old sentences stand exactly once. No price or record of E1 to E3 is computed from them.
- Changes 1 to 25 alter what the pages say of the trials b8, b9, b10 and b1, whose kept records rely on the old sentences. Change 26 stands in lines that the descriptors of E2 and E3 cite.
- The proposed line at the top ("the others belong to the earlier trials") would switch off most of each page for a4-pair. T8 and T9 replace it: no page is edited, and the list goes before a page.
- Two new sentences need a word: 21 forgets the member `route`; 20 says "line" where it means a phase.
- Four rules are missing from the list: SHIFT:76 (small ends on a certified stop), TUPLE:21 (an equal tuple returns the old reference), the contribution of any case (four places), COMPARE:19 (form of the record). EDITION.md is right in all four, so with T8 nothing is undecided.

## 6. Is each price an honest count?

**For the seven operations, yes.** INFERENCE · In each pass the functions do at most the paid number of steps, mostly about a thousandth of it for `mul` and division, since they work by words. What costs far more than was paid lies around the operations:

| Input | Paid | What the machine does |
|---|---|---|
| `shl` of 1 by 524,288 | w = 2,097,282 | the shift takes microseconds, its decimal text about 4 seconds, and that text is written three times. The time of the text grows with the square of the length |
| `t1 = ⟨p,p⟩, t2 = ⟨t1,t1⟩, …`, 14 levels | [100, 42] | a projection of 7,864,222 bytes. Each level pays 7 and doubles it (`prices/RESULTS.txt`). Taken over from E3, and new only in that long numbers can now stand in it |
| 80 nested `or` | [1,922, 80] | a record of 1,200,178 bytes; it grows with the square of the depth, since each line names all pending frames. Also from E3 |

- *The other way:* `shl` of 0 pays for the widest result, and `divmod.zero` pays for widths that nobody reads. Both are on the pages and safe.
- *PROPOSED:* one sentence in E4-e, that work doesn't pay for the record or the projection, and that their size is a limit which the build names. A better decimal text (9 digits for each pass, or a method that halves the number) should come before `shl`.

## 7. The order of building

Details, with file and line: [pages/BUILD-ORDER-REVIEW.md](pages/BUILD-ORDER-REVIEW.md). Short corrections are B1 to B5. What is missing:
1. **The names depend on the profile.** The tables of operation names in `choices.py`, `a2_subject.py`, `calls.py`, `p2_resolve.py` and `program.ml` know none. Add a test: each of the seven under a3a-pair and a3b-pair stays a document error.
2. **Files that ask for edition 3 by number or name**, such as `a1_runtime.c`:1735 and 1740 and `a1_records.c`:522.
3. **Pins:** `RUNNER_SHA256` in `stream_reference.py`, both site tables, `check_pins.py`, and what `a1_emit.py` reads: `descriptor_sha256` in `checks.json` and the same digest in EDITION.md.
4. **A last step, the freeze**, since E4-g asks for the reference's records first.
5. **A record's limit of 4,000,000 bytes**, with a start just below and just above it.
6. **The screen before entry** for each of the seven and both sides. One start covers it now, with `mul`.

**What can be tested first:** steps 1 (C functions), 2 (reference with the old operations) and 7 (decimal text), side by side; then the whole reference, bitwise first; then the images. So the reference confirms all answers before the costly work begins.

## 8. The corrections

[CORRECTIONS.md](CORRECTIONS.md) has 17, each with old and new text; `corrections.py` finds every old text exactly once and noticed a planted change. T1 to T9 and T12 are needed for the adoption, T10 and T11 are the choice of part 4, B1 to B5 concern the building. The C corrections are in part 1 and 2 of C-REVIEW.md. Changes of MEMBERS.md go into `members/table.py` too, which makes that page.

## Run again

```
node evaluator/e4.mjs linked-exact < START.json
node evaluator/starts.mjs programs 2400 1 > P.tsv ; python3 -B evaluator/compare.py DELIVERY/cases P.tsv
cd evaluator ; node two_readings.mjs ; node plant.mjs SCRATCH 0 1 P.tsv ; node pre_entry.mjs ../../../compiler/m2/editions/E3/byte-cases.json
gcc -O2 division/schedule.c -o SCRATCH/s ; SCRATCH/s small 9 ; python3 -B division/formulas.py ; python3 -B corrections.py DELIVERY
```

DELIVERY is the reviewed folder, taken from its branch. The other populations are `pairs 24`, `long 1500`, `edges 6000`, `computed 3000`.

Lessons: agreement of two programs finds errors of programs, not of sentences: here 113,334 equal runs, and the false sentence T7 was found only by trying to break each sentence with a smallest start; also, count different starts, since neighbouring seeds of a counter generator gave the same ones again (`evaluator/two_readings.mjs`, `evaluator/starts.mjs`).

New ideas: (1) keep `evaluator/e4.mjs` as a second judge when the reference learns a4-pair, since it shares no code or language with the author's program (editions); (2) aim random grants at one event by a dry run with plenty, which reaches each refusal edge often (`aim` in `starts.mjs`; method); (3) let every table of members be checked for empty value columns, since T1 was one (`members/render.py`); (4) print a repeated value of a projection once and name it afterwards, which would end the doubling of part 6 (a later edition).
