# Review of five results on rules and records

| Result | Verdict | Usable now for |
|---|---|---|
| 0230, a plan for rules with its proof | **PASS WITH NITS** | a check list for the writer of the rules patch, once three missing points are added |
| 0231, every way to refuse | **PASS WITH NITS** as the partial check it calls itself; **not** a complete list | its table of 21 causes and its 107 cases as admission tests |
| 0232, from a run to a theorem | **PASS WITH NITS** as a desk study; **not** a complete trust list | headings for a first result page, once its row "Machine" is split |
| 0234, short definition, second text | **PASS WITH NITS** | a short text of the evaluation after admission |
| 0237, choosing by tag | **PASS WITH NITS**: the answers are right, the panel is weak as a test | 22 starts with right answers |

No proof has a false step, no price is wrong, and no expected answer is wrong. Each verdict covers only the exact bytes of its branch. It is no adoption, no freeze and no conformance claim.

## What is still open

1. **No start in this repository notices a matcher that does not restart after a self call.** SOURCE (run). EDITION.md:69 says "Try ordered complete heads from zero each activation". I built an evaluator that goes on from the rule chosen last. It gives the same records on all 895 starts for `a3a-pair` and `a3b-pair`, on all 904 suite runs, and on the 22 starts of 0237. In both 0230 and 0237 no jump goes back to an earlier rule. The smallest start that shows it has the heads `a.0(x) => x` and `a.1(z) => f(z)` and the input `a.1(a.0(7))`: healthy 7, with the fault a failure. PROPOSED: freeze such a start before the compiler accepts rules.
2. **The 13 suites of `reference/ocaml/run.py` pass an evaluator with a wrong `compare`.** SOURCE (run). If the wider left operand counts as equal, all 904 runs stay byte-identical. Other starts of the repository do notice it (200 differences in 1,790 runs), but `run.py` does not run them. PROPOSED: bind `compiler/m2/editions/E3/prices/compare21-F.json`, or all E3 files, as a suite.
3. **Pages and evaluator disagree in one small place.** SOURCE (run). PROGRAM-INPUT.md:6 asks for a hexadecimal encoding. The evaluator also takes `a_` in front of a good document and runs it, since OCaml's number reader allows an underscore. We pick no winner.
4. A small fault of a message: a schedule that names an unknown definition `e` is reported at `/program/definitions/e`, a place the document does not have. Exit and records are right.
5. All five results still need their small repairs, listed below. None blocks the use named in the table.

## How this was done

One reader for each result, apart from the others. Each wrote down its expectations from the pages first. I then read each review and ran the decisive claims again myself; where I did, it says so.

**The reference evaluator builds on Linux** (`reference-build/`). SOURCE (run): OCaml 5.5.2, unchanged sources, staged by `run.py`'s own functions with its source locks. All 13 suites, 904 runs, give byte for byte the records that `run.py` binds for the Windows image. A fault planted in a price is seen by two suites.

EDITION.md and docs/spec did not change between 1ed6404, where the results were made, and 9485e68. PROGRAM-INPUT.md gained the clauses on `a3b-pair`; they agree with all five results. On the compiler side analyses run now and rules are still refused.

## 0230: a plan for rules

**The case that is easily forgotten: a self call in last position inside a definition by rules.** SOURCE: EDITION.md:69 and 71. The new activation tries the heads from zero again on the new vector. An unmatched failure names the latest call and its arguments. A return goes to the creator, the ordinary call that opened the frame. The plan says this correctly in PROOF.md, "Self-tail".

A builder who reuses the jump of a plain definition gets the first turn right and the later ones wrong. SOURCE: `a1_jump` in a1_runtime.c changes only `number` and `bound` of the frame. INFERENCE: then the site, visit and calling activation of the latest call are lost, and the records need them. The compiler makes no mistake today, since it refuses every start with rules ("rules not supported yet", calls.py:107). Five more places that the patch will touch are listed in `0230/REVIEW.md`.

What the plan lacks:
- The order of steps at a jump (EDITION.md:71): stage all arguments, release nested binders, then the parameters in reverse, check all moves before the first write. The variables of the chosen head must be released too.
- The rule for the check of live operands in rule bodies (EDITION.md:112): bodies count up to the first head made of variables only, inclusive.
- What a variable bound to a bare none shows: `argument_origin` beside `argument_paid_event`.

**Its 75,654 runs are no evidence for jumps between rules.** Three faults planted at such a jump pass the author's whole panel. Of 1,752 jumps, 1,704 are in a definition without rules and 48 in one with a single head of a variable. All totals recounted match. 10,904 starts made from its programs agree with the reference evaluator. The proof holds under its stated premises; its size bound also needs the premise that one piece of plan serves both positions of a shared operand.

*Smallest repair:* add the three points and a countdown whose rules go back.

## 0231: every way to refuse

**Yes, the list lacks ways.** Of 179 refusing or doubtful starts of our own, 23 (12 kinds) are named nowhere in it. They are: an odd or bad hexadecimal argument, a wrong observer word, a wrong route word, a control byte, an escape sequence, a numeral not in canonical form (or `true`), a member written twice, a byte order mark, a value of the wrong form, a definition with both or neither of root and rules, declarations of the wrong form, another schedule string. Another 137 are named only by a word in a row and have no case. Each has its start and message in `0231/ways.log`.

The other direction: a second decider, written from the pages, was compared with the evaluator on 16,000 changed starts (486 of them skipped) and 16,000 byte strings. There was no disagreement. We found no refusal in the code that no page names; that part is reading, not proof.

All its cases (38 pairs, 21 controls, 10 contrasts) could be written as real starts. In 214 runs kind, cause, place, count and exit agree. The four range causes that it left symbolic run too and give the exact report lines. All stated counts are right at its commit. Its second 107 checks repeat the same model, so they are no second witness. Its cases miss two of five planted faults of the evaluator. Do not use its `desk_model.py` as a checker.

*Smallest repair:* add the table of missing ways from `0231/REVIEW.md`.

## 0232: from a run to a theorem

**What a reader must trust.** The full list has 18 items (`0232/REVIEW.md`). In short:

1. *To be proved or read, not trusted:* the sentence is an exact formula; the start document computes that formula; the list of cases misses nothing; for a count it also has nothing twice and nothing foreign; runs that are combined speak of one definition of the object.
2. *To be read in the record:* the run ended with a return, not a cut, a failure or a broken stream. The value is the one meant: a wrong kind of operand gives `none` as a normal return, and subtraction stops at 0. The record belongs to this document and this build. The record carries no digest, so only a replay settles this.
3. *What remains as trust, for one who replays:* the rule pages mean the mathematics; the evaluator obeys the pages; the OCaml toolchain, system and hardware work. For a compiled run, also the compiler and its runtime.
4. If the run is a run of a checker: a proof that a yes of this checker implies the statement.

The report blurs most of 3 into one row "Machine". It misses the rule pages, the correctness of the evaluator as an item of its own, hash collision, the one definition for combined runs, and the return that is really an error.

SOURCE (run): the count "3 graphs on 3 labelled vertices with exactly one edge" was written as a real `a3b-pair` start. It returns 3 at exactly 841 work and 47 construction. An input list with one graph missing and another twice also returns 3, with a clean ending. With the wrong `compare` of open item 2 the count returns 7, also cleanly. I ran that evaluator myself.

The numbers, digests and quotations that could be checked are right. *Smallest repairs:* the toy record must say its range (all four records say `bound: 3`, but one means exactly 3 vertices and three mean 1 to 3); split "Machine"; check the delivered file before the published command overwrites it.

## 0234: the short definition

**Yes, the same answers on every start we found.** SOURCE (run). A new evaluator was written from the 24 rules alone (`0234/deval.py`), with admission from the pages, since rule 3 leaves admission out.

| Set | Runs | Differences |
|---|---:|---:|
| all 895 starts in the repository, both observers | 1,790 | 0 |
| smaller grants and full rectangles of grants | 5,549 | 0 |
| host stops, all three hooks | 2,415 | 0 |
| 2,000 random programs | 10,000 | 0 |
| add, sub and compare over widths | 2,100 | 0 |
| 1,000 more random programs with a seed of mine | 5,000 | 0 |

I ran the first and the last row myself. The comparison goes row by row over sites, names, prices, balances, payments, matching, selection and endings. It leaves out pending stacks, contribution reads, most digit reads, the start context and the accesses of the projection. Seven planted faults were seen, and so were the two that the suites miss (random programs show the missing restart in 33 of 5,000 runs).

The gaps are small: no name for the position check of `get`; the `unreached` line of a refused test; no visit counter for analyses; two unsaid accesses in matching. References to ANALYSIS.md 51-60 should be 102-107. A test that returns no truth value is not open: PROGRAM-INPUT.md:68 makes it a tool error. The corrected rule on zero is right. The guard rule agrees with 33 of the 42 guarded starts of `b15`; the other 9 are outside it. *Smallest repair:* one sentence for each gap.

## 0237: choosing by tag

**Yes, the expected answers of all 22 starts follow from the pages alone.** They were derived by hand first. Unchanged, both observers, 2,337 comparisons: no difference except the written form of values and failures. Of the 60 contrasts, 50 are forced by the pages, 5 are forced but use the author's own word or number, and 5 (T01, T02, T04, T15, T16) exist only in the author's model. The panel of 19,305 runs was built again, and all 19 numbers agree.

As a test it is weaker than it reads. Of 22 planted faults the 22 starts catch 12, the "first ten" 9; some faults were chosen because a miss was expected, so this is no score. The first ten miss "choice ignored", "an outside subject takes the else" and "empty child pattern". Contrasts T12 (restart) and R08 (a binding of a rejected head) do not catch the fault they name.

*Smallest repair:* add X8 and X6 of `0237/EXTRA-STARTS.json` and put starts 5 and 14 into the first ten. The eight extra starts are PROPOSED and need another reader.

Usable now: all 22 on the reference evaluator. The 12 without rules pass the compiler's reader, lowering and C emission; they still need expected streams and a native run. The 10 with rules wait for the rules patch.

## Who can use what now

- **Writer of the rules patch:** 0230 PROOF.md section 2 with the three added points; as starts `0230/cases.py`, the ten ruled starts of 0237, and one that goes back to an earlier rule.
- **Keeper of the reference evaluator:** `0234/compare.py random` as a check after each change of `program.ml`; open items 2, 3 and 4. PROPOSED, since these scripts have had no reader but us.
- **Writer of an edition 3 reader for the compiler:** the 107 translated cases of 0231 and `0231/ways.py`.
- **Writer of the first result page:** the headings of 0232 with the list above.

## NOT RUN and NOT CHECKED

NOT RUN: compiled programs, Windows, the probe image, `tools/source-gate`, transport and storage faults, guard programs of 0230 on the reference evaluator, result checks. NOT CHECKED: files that the results take from commits outside this clone (0207, 0221, 0225, 0227), the times that the results state, and the parts that each REVIEW.md marks.

## Files

Each folder `0230` to `0237` has EXPECTED.md (written first), REVIEW.md, scripts and logs. `main-reader/` has my own checks, `reference-build/` the Linux build. Some scripts name a scratch folder of this session as the default place of the evaluator or of the unpacked results; give your own path instead.

Lessons: a test that names a fault counts only after that planted fault has changed its answer; agreement of two models, or of 904 byte-identical runs, says nothing about a case that no start enters.
New ideas: (PROPOSED) score each suite by one wrong answer planted per operation and per structural rule, not only by wrong prices (reference suites, compiler gates); keep a second evaluator written from the short definition and compare it on random programs after each change (reference evaluator); let a script check that some self call goes back to an earlier rule and that some start buys an event at a middle visit (start files).
