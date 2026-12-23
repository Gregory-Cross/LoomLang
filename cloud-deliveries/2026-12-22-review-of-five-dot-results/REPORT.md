# Review of five results of an outside model: 0238, 0240, 0241, 0242, 0244

| Card | Subject | Verdict | In one sentence |
|---|---|---|---|
| 0238 | two theorems on the short definition | **PASS WITH NITS** | The paper proofs hold; what they left open in Lean is now proved here, and waits for one more reader |
| 0240 | the counting program at sizes 4, 6, 8 | **PASS WITH NITS** | Every measured number is right; one forecast formula for size 10 is short by 945 |
| 0241 | what the check of an image guarantees | **PASS WITH NITS** | The narrow theorem is true, but the check has a gap that the report repeats without seeing it, and many kinds of wrong image pass |
| 0242 | calls that match no rule | **PASS WITH NITS** | The meaning and all counts are right; as a plan for building it is not enough |
| 0244 | finding the matching rule faster | **PASS WITH NITS** | The record can be the same byte for byte, also with overlapping heads; one condition is missing in the proof |

**Still open**
1. *Owner or Claude A (0244):* a matcher's record row lists `accesses`. Are these the reads that the written order implies, or the reads really made? A faster matcher makes fewer. Lean (PROPOSED): the former, said in one sentence of MATCH.md and of edition 3 before its rows are frozen.
2. *Compiler author (0241):* the gap in `check_image.py` 238-240 with 197. A small repair was tried here and works on toys.
3. *One independent reader (0238):* the new Lean proofs. I compiled them afresh and compared the statements; I did not write them, but they were made under this review.
4. *Author of the S3 contract (0242):* may the argument set of a call be closed after the choice of the rule instead of before it?
5. NOT RUN anywhere: a real image, the Windows compiler, the runtime in C, records of edition 3 with rules. No evaluator for the last exists at this commit.

**How it was done.** One reader for each card, apart from the others: expectations from the pages first (EXPECTED.md), then the proofs, then own checks with planted faults. The author's scripts were read, never run.
Afterwards I read each review, ran its main checks again and checked the decisive findings against the source: part 6. Details, tables of numbers and of quotes: REVIEW.md in the folder of each card.

SOURCE = read or run here, INFERENCE = concluded, PROPOSED = advice.

## 1. 0242: would I build calls that match no rule after this plan?

**Yes, with changes.** Take the S3 contract inside `compiler/m2/editions/E3/descriptor.json` as the plan and this delivery as a check of the meaning.

SOURCE. Right: the call pays (1,0) first, whole heads are tried in written order, the failure costs nothing more and keeps the nearest call's arguments in order, duplicates included. An own evaluator agrees on all 119 runs. The reference evaluator,
built here on Linux, agrees on the 86 it can run; the other 33 use forms that its profile with rules does not take. The ownership argument (one vector, owned by the run) holds in every smallest case tried, also after a self tail call.

Faults:
- The delivery never read `descriptor.json`. Contract entries 86 and 88 already decide what it offers as its own proposal. Repair: bind that file, replace PROOFS.md section 3 by entry 88.
- Its order of releases is not the contract's (temporaries, then binders, then parameters). Smallest case: `g(w, let m = t in f(m))`.
- Its 21 programs cannot see a vector that borrows its values instead of owning them: all values live in the pool. They cannot see a wrong order of rules either: each definition has one rule.

What a builder needs beyond it (SOURCE unless marked):
1. The compiler refuses every program with rules today (`calls.py`, `read_e3`). Calls that do match come first.
2. A trap (INFERENCE from `a1_records.c` 887-919): after a paid call the state is PAID, so a vector moved into the result cell would be printed as the program's **result**. A separate state for a failure is needed.
3. `a1_jump` overwrites the activation's number, which the `unmatched` line needs. The newest call must be stored beside the frame's creator.
4. The one result cell must become as many as the largest arity of a definition with rules, and all code that names it needs a range.
5. The vector is released after the projection, also when the projection cannot be sent.

Order of work (PROPOSED): reference records first; tables and tree; calls that match; the refused call; the wider terminal cells alone; failure in ordinary calls; output faults; jumps in rule bodies; limits. First tests: a plain failure, one unit of work too little, the same argument twice, contract entry 126, two rules that both fail.

## 2. 0244: is the record really the same byte for byte, also when heads overlap?

**Yes, for the rows that the reference evaluator writes today (profile b4-pair), if the decision path keeps the header that it read at each tested place.** For edition 3: NOT RUN, nothing here writes such rows yet.

SOURCE. The author compared normalized structures, not bytes, and says so. Here an ordered scan, two decision trees and the reference evaluator wrote the same bytes on 67,464 rows, 7,556 of them with overlapping heads. Scan and trees agreed on 1,100,940 more, 152,931 with overlap,
among them all lists of up to four small heads with one parameter. Every planted fault was caught: wrong tie-break, lost bindings, wrong first failure, changed order.

Faults:
- REPORT.md:21 and PROOF.md:17, 23 build the record from the yes/no answers of the tests. That is too little: for the one head `A.0(x)` the arguments `0`, `A.1(⟨⟩)` and `B.0(⟨⟩)` all give "no", but the record names three different causes. Repair: "and the header read at every tested place".
- The method is no decision tree. It tries every head in written order and saves repeated reads only; the tests stay the same in number. The numbers are right, the title promises more.

INFERENCE: this record names every header that the scan visits, so the author's 127,476 reads are already the least possible; a cleverer order of tests gains nothing while the row stays as it is.

## 3. 0241: is there a kind of wrong image that would still pass the check?

**Yes, several.** The check has two links. Image against assembly text is strong: every instruction is compared. Assembly text against the plan is narrow: names, frame sizes, who calls whom from which site, the sites of jumps, one head for the loop, a sum for the stack.
So a compiler fault that is already in the text passes unless it touches one of these.

SOURCE: 26 changed toys passed the check's own functions; 8 planted controls were refused. Likelihood is INFERENCE.

| Kind of wrong image that passes, most likely first | Further check that refuses it |
|---|---|
| A wrong rule in the code shared by printer and plan, so both sides err alike | records frozen before the code, or a planner by another author |
| The arms of a case exchanged, or a helper's answer read the wrong way | path check |
| A step left out, repeated, in the wrong order or with another number | path check |
| Another cell passed on, or a cell not cleared | path check extended to the cells |
| A wrong row in a constant table | print the table again from the plan and compare |
| A wrong frame address or cleanup flag; a call that has not paid | path check |
| A way back to the head of a loop without a paid transfer | the small repair below |
| The stack grows at each turn of a loop | refuse a move of the stack pointer after the entry |
| A fault in the root's wrapper or in a helper | pinned digests of the fixed units, and tests of the runtime |

*Path check* = walk the text and the lowered program together and ask at every call whether this helper with this number is possible here. A prototype (`0241/path_check.py`, PROPOSED) takes the right text of all 66 programs tried and refuses 21 of the 26 toys. It has met no real Windows text.

**The gap.** The search for cycles ignores every edge into the loop's head, and the permission to enter it can come from any `a1_step` in the root while nothing has been paid. So a root that runs in a circle after an ordinary step passes. PROOF.md section 2 item 4 says that the search looks for additional cycles, and does not name this exception.
Repair (PROPOSED): ignore only the edge that follows a successful `a1_jump`. On the toys both bad texts are then refused, all controls stay refused, all right texts pass.
This is a gap in the check, not a known fault in an image. The runtime's own guards and the comparison of records would catch many of these faults, but only on a run that reaches them.

## 4. 0238: two theorems in Lean

The title of this review's task calls the subject ownership of values. The delivery is about something else: every admitted start ends in exactly one way, and a larger allowance keeps the earlier record.

SOURCE. All three Lean files compile unchanged, which the author could not try. All counts of the desk model were reproduced on the short definition itself. The rank fell at each of 361,310 steps.
The delivery proves nothing in Lean about the machine's own step. This review does (`0238/Grants.lean`, `Prefix.lean`, `Exactly.lean`; no `sorry`, only Lean's three standard axioms):
- `sufficientGrant`: the stated theorem word for word, for every start. No admission is needed.
- `exactlyOne`: the stated theorem word for word, from a premise `Admitted` that a program can decide.
- `higherGrantPrefix_admitted`: a larger allowance keeps the record, for admitted starts. Without admission it is false (also proved).
- `anyTwoGrants`, new: for any two allowances one record, without its refused row, begins the other.

Faults: PROOFS.md:8 must count the nodes of a body once per written position; counted by sites the rank can rise (`add x x` with `x = add a a`). Lifting.lean:82 needs the premise of admission. The theorems cover the nine forms of the short definition, not cases, rules or jumps of edition 3.

## 5. 0240: the next sizes

SOURCE. All six runs were recounted by an own evaluator: paid events, work, construction, rank, frames, peaks, milestones. No difference.

Faults:
- FORECAST.md:26 has 27N²+30N+2; it must be 27N²+31N+2. At size 10 that is 945 paid events. No measured number changes.
- PROGRAM-INPUT.md 114-138 is cited for this profile, but describes `a3a-pair`; the starts use `a3b-pair`, which the installed reference refuses.
- All six starts carry the same start name and an old descriptor digest. Give each its own name before any purchase.

Size 10, which the report left to a forecast, takes seconds in a direct evaluator: fold 620,193,024 paid events, 5 frames; eight 528,158,382, 121 frames; rank 16 both times. The report's scenario of 1.2 to 4.5 thousand million misses this. 121 frames is as the report says, above the compiler's limit of 64.

## 6. What I checked again myself

| Card | Run again or read | Result |
|---|---|---|
| 0238 | the author's files and the new proofs compiled in an empty folder; both theorems stated a second time and accepted; a false variant refused; the recount | agrees |
| 0240 | the evaluator at sizes 8 and 10; an own short program for the matrix (ranks 2, 4, 8, 16, ones, hops); the arithmetic of 31N | agrees |
| 0241 | the toys and the stack script; the gap read in the source | agrees |
| 0242 | the whole check with the reference evaluator; contract entries 86 and 88; points 1 to 3 of the builder's list in the source; the digest and numbers of the earlier card 0225 | agrees |
| 0244 | the recount with all three digests of the author; the bounds; the 67,464 rows against the reference | agrees |

NOT CHECKED: the author's clock times and memory caps; numbers quoted from files that are not public (557 starts and 5,068 record lines in 0238; an earlier technical review in 0240); the larger grids of 0238 and the probe runs of 0244 were not repeated by me.

## 7. What can be used now

| Card | Part | By whom, for what |
|---|---|---|
| 0238 | the three statements and paper proofs; the Lean files after one more reading | the author of the short definition |
| 0240 | sizes 4 and 6 with their totals and tables; size 8 as the larger test | the compiler's authors, as tests of value, price and frames; not the peaks as facts about the runtime |
| 0241 | the table in part 3 here as the statement of the gate's limits | the owner and the compiler's authors; first the gap and the stack pointer, both small |
| 0242 | the 21 programs, with `0242/cases.py` | the author of the runtime, as tests of meaning; not the order of releases |
| 0244 | the tree with the added condition, and `0244/check_bytes.py ref` | whoever writes the rule matcher, as design and gate; not as a claim of speed |

Pinned inputs (from git):

- dot/0238-two-open-theorems-in-lean: `65c9649f4eb15ffe1a11dd96cb65dc6d4677a3f1`
- dot/0240-the-next-sizes-of-the-first-program: `a2b08b33e80eaf7449236b4596d4dcf3e7b70684`
- dot/0241-what-the-image-check-guarantees: `fd400edfd066bad3c6b7c87d04877c19ae6094da`
- dot/0242-calls-that-match-no-rule: `21fa7e1b556cae80120a00a8940fc2b1416b7933`
- dot/0244-finding-the-right-rule-faster: `9135974adb3f8484af18155db3fb5cf34c4eb2f7`

Lessons: a panel shows only the faults that its cases can see. Plant the fault that the claim is about before trusting an agreement: "borrow instead of own" passed all 21 programs of 0242, and 26 wrong texts passed the image check.
New ideas: build the reference evaluator on Linux (`0244/build_reference.sh`), so that any cloud check can ask it; run a program at two arbitrary allowances and compare the shorter record, a cheap test that `anyTwoGrants` justifies; keep the 26 wrong toys as a standing test of the image check; treat the rules of a definition in the compiler as a case analysis without a subject.
