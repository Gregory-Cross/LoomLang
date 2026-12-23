# Review of 0230: a plan for rules and selection, with its proof

**PASS WITH NITS.** I found no false step and no wrong price. The plan is right in what it says. It leaves out three things that the pages demand (F2, F3, F4), and its 75,654 runs never test the case that matters most (F1).

Open: nothing that needs the owner. Before anyone builds from the plan, add F2 to F4 to it and use the starts in `cases.py`.

Short names: E = compiler/m2/editions/E3/EDITION.md. "HEAD" = 9485e68. A *head* is the list of patterns of one rule. A *jump* is a call of a definition to itself with nothing left to do after it, so that its frame is used again. The *creator* is the ordinary call that opened the frame.

## The special question

**Which case does the plan treat that the pages demand and a builder could easily forget?**
SOURCE: PROOF.md section 2, "Self-tail": after a jump in a definition by rules, matching starts again at head zero with the new vector. A failure then belongs to the latest call, a return to the creator. The pages say the same (E:69 "from zero each activation"; E:71 "Preserve the creator for return and latest incoming call for failure").

INFERENCE: this is the easy one to forget, since the jump of a plain definition goes to the first step of the body and keeps the creator's call in the frame. A builder who reuses it is right on the first turn and wrong from the second on.

**Does the compiler cover it today? No, and it does not claim to.**
- SOURCE (run): every start with rules is refused: "rules not supported yet" (choices.py `waiting`, calls.py:107). So nothing is wrong now.
- SOURCE: the frame keeps the creator only. `a1_jump` changes `number` and `bound` (a1_runtime.c:986-1019). `origin`, `caller` and `call` stay (a1.h:72-82, comment and struct).
- INFERENCE: after a jump the frame lacks three facts that the selection line needs: the site of the latest call, its visit, and the activation that made it. Only the commit's ordinal survives, in `bound`. A matcher that prints `f->caller->number` and `f->call` is right on the first turn only.
- SOURCE (run, `jump-old-activation`): the third fact is needed long after. Activation 2 jumps, the new activation is 4 (its argument was itself a call, number 3). Each read of the bound variable still says that the argument was paid in activation **2**. `producer` has no activation (a1.h:51), and `paid()` prints the present `f->number` (a1_records.c:127-130), so it would say 4. "New number minus one" says 3.
- PROPOSED: keep in the frame, set at the jump: site, visit and activation of the latest incoming call. For an ordinary call take them from `caller` and `call`.

**Five more places in the compiler that the case touches** (SOURCE for the line, INFERENCE for the consequence):
1. arms.py:166 `leaving` lists the binders of lets and arms. The head's variables are not among them, so a jump would leave their cells full, and the next match finds "full destination".
2. arms.py:143 `tail_calls` and calls.py:446 `self_tail` start from one root. Rules have one root each.
3. check_image.py:179 accepts only a1_step, a1_open or a1_enter as the first helper at the jump's target. A matcher there is refused. That fails safe.
4. arms.py:320 `screened` looks at all sites of a reached definition. For rules it must look only at bodies through the first all-variable head (F3).
5. a1_records.c:521-522 prints an empty `head_coverage`. The comment there says why.

All candidates that I derived first (EXPECTED.md), against the plan:

| Case | Page | Plan | Reference (cases.py) |
|---|---|---|---|
| jump restarts at head zero | E:69, E:71 | treated, never tested (F1) | agrees |
| failure after a jump has the latest vector; return keeps the creator | E:65, E:71 | treated, never tested (F1) | agrees |
| activation of the argument's payment after a jump | PROGRAM-INPUT a3b clause; record | not said (F2) | 2, not 3 or 4 |
| order at the jump: stage, release binders, release parameters in reverse, check all, then write | E:71 | left out (F2) | not visible in records |
| later head tried on the original vector | E:69 | treated and tested | agrees |
| `[]` pattern against a payload that is not empty | E:69 | treated and tested | agrees |
| two parameters, the later one fails | E:69 | treated and tested | agrees |
| failure under open subjects: no cut line | E:69 | treated and tested | agrees |
| refused ruled call: `unreached` and the cuts | E:69, E:122 | treated and tested; wording loose (F5) | agrees |
| host stop at a ruled call: no matcher line, all three hooks | E:122 | treated and tested | agrees |
| variable bound to a bare none keeps origin and payment | E:65 | origin in general, not for rule variables (F4) | agrees |
| same number under another choice | E:69 | treated | agrees |
| B14 stops at the first all-variable head | E:112 | named only, rule not given (F3) | agrees |
| else, outside, written position | E:67 | treated and tested | agrees |

No case is treated wrongly.

## Findings

**F1 · medium · The census cannot see a wrong matcher after a jump.** SOURCE (run, PANEL-POWER.log). I planted three faults on the plan side of the author's own comparison, each only at a jump into a definition by rules: only the last head is tried; a failure names the first vector; a failure names the first call. The whole panel (compare.py and supplement.py) finishes on all three and reports no difference. A countdown by two rules on two layers sees each one. Control: a failure without arguments at any call stops the panel at once. Reason: of the 1,752 jumps, 1,704 are in a definition without rules and 48 in one whose only head is a variable. The report does not say this.
Smallest repair: one sentence, and the countdown of `cases.py` in the panel.

**F2 · medium · The jump lacks its order and one fact.** E:71 orders the jump: stage all arguments, release nested binders and then parameters in reverse, check all moves before the first write. PROOF.md names replacement but no order. For rules this matters, since the new arguments can be parts of the old vector and the head's variables are also binders to release. The caller's activation (above) is not named either.
Smallest repair: quote E:71 in "Self-tail"; add "the head's variables count as nested binders" (PROPOSED reading) and "keep site, visit and activation of the latest call".

**F3 · medium · The B14 rule for rule bodies is not in the plan.** PROOF.md section 1 says only that tables do not discharge B14. E:112 needs: bodies through the first all-variable head inclusive, regardless of the outcome; calls in later bodies are not followed. SOURCE (run): an analysis as an operand refuses the start in the first or the all-variable body and does not in a later one; a head (x, a.0) does not count as all-variable. A scan of all bodies wrongly refuses three of my starts (planted fault `b14-sees-all-bodies`).
Smallest repair: state the rule beside "every written site is checked".

**F4 · low · The record of a rule variable is not described.** A variable bound to a bare none shows `argument_origin` beside `argument_paid_event`, in the selection line and at each read. PROOF.md keeps origins but does not say that a variable carries those of its argument, beside its own reference.

**F5 · low · "A refused written call has a selection-unreached record."** True only for definitions by rules (E:69). A refused plain call writes none (`refused-call-not-by-rules`). The author's models have it right.

**F6 · low · The size bound has an unsaid premise.** O(B+A+nk(d+1)+G) counts written sites. E:15 lets both positions of a primitive name one child, and this can nest. SOURCE (run): 11 written sites give 1,024 literal reads. So the bound holds only if one piece of plan serves both positions and returns to two places. A plan printed as straight steps, as calls.py prints now, needs 2^m pieces for m+1 sites. HEAD refuses such programs ("shared operand not supported yet").
Smallest repair: add that premise, or name this family next to the other exponential ones.

**F7 · low · Also say 3^m.** The tuple of m two-way analyses has 3^m histories, not 2^m, since the outside path is always there. Run for m = 1, 2, 3: 3, 9, 27. The page's "up to 2^m" speaks of binary choices, so it is not false.

**F8 · low · n is for one definition, B for the program.** The bound should sum nk(d+1) over the definitions by rules. n rows also need n body links and one failure exit; both are within the bound.

## The proof, step by step

INFERENCE throughout.
- **One relation.** Five clauses: identities, balances and visits, holders, position, record. Its clause 2 keeps creator and latest vector apart, so a jump preserves it. Sound.
- **A lemma that is used but not stated.** The source has one return for each turn, the plan one for the whole chain. They agree since a return replaces the payment of what it hands on by its own: the outermost wins. It should be one line. `jump-return-to-creator` agrees.
- **Measure.** (work left, finite steps to the next event). Every event costs at least one unit of work, and matching, selection and outside are finite walks. A chain of returns can be longer than the program, but it is finite, as each frame was paid for. Sound. I tried to break it with an entry that jumps, a jump whose arguments are calls, and a chain of returns. It held.
- **Entry, leaves, let, tuple, case, get, length, add, sub, compare.** The formulas equal E:19-55. The short forms are equal too: get inside h(t)+h(i)+1 = 2+bits(i); add a+b+3(m+1)+4p.
- **Analysis, call, rules, self-tail.** Agree with E:65-71 and ANALYSIS.md:9-27, but for F2 and F4.
- **Failure and cuts.** Agree with E:69 and E:122.
- **Guards.** The page keeps them apart from E3. Correct (E:11). I read this part only once.
- **What it does not prove**, by its own words: holders, tickets, bytes, cleanup. The table calls itself a skeleton. That is honest.

## Recount (RECOUNT.log, PANEL-ON-REFERENCE.log)

| Number | Result |
|---|---|
| 75,654 runs; 11,674 returns; 61,431 cuts; 1,566 failures; 122; 861 | equal, summed from the two count files |
| 287,067 commits; 348,785 quotes; 3,734 and 4,478 heads; 16,474 cuts; 1,752 jumps; 62,077 and 13,577 samples | equal |
| largest W 37, C 3 | equal |
| 39,336 and 17,160 runs of the rectangles | equal, recomputed from prices that the **reference** paid |
| 774 of the tail panel | 207 from the rectangle by the reference; the 567 host stops NOT CHECKED apart |
| the two count files | the author's panel gives the same bytes here (author's evidence) |
| one row per rule: steps between nk(d+1) and 4 nk(d+1), for n<13, k<9, d<9 | my count, with body link, next-row link and failure exit |
| rows copied at each failure, k=2, d=2 | n=4: 4,145 against 49. n=8: 5,374,769 against 97 |
| 35 input files | 30 equal; 5 are at commit dadeb46, not in this clone, NOT CHECKED |
| 28 output files | equal |

**Do both models share a wrong reading?** This was the author's open worry (REPORT.md item 7). I translated all 5,120 guard-free programs, 9 tail programs and 3 special ones, and ran 10,904 starts on the reference: full grant, one work short, one construction short. Ending, balances, commits and the order of all 96,192 lines (events, enter, select, heads with their reads, cuts) agree. Outcomes: 4,531 returns, 5,132 work stops, 640 construction stops, 601 failures. Planted faults in the evaluator are seen (9 differences each on a sixteenth of the programs).

## Lines cited

E and docs/ did not change from 1ed6404 to HEAD. PROGRAM-INPUT.md got the a3b-pair clauses. I read 17 cited lines of E and 18 of MATCH, CALL, ANALYSIS, GUARDS, OBSERVATION and LINKED-EXACT: they carry what the result says. The rest of the page ranges NOT CHECKED line by line. For 35 ranges of calls.py, arms.py and choices.py and 5 places of a1.h I looked at the first and last lines at 1ed6404: each range starts and ends where the result says. At HEAD:

| Cited at 1ed6404 | HEAD | Still true? |
|---|---|---|
| calls.py:406 `self_tail`, 425 `lower_body`, 484 `verify_definition`, 638 `form`, 699 `storage`, 1047 `print_body` | 446, 465, 524, 678, 765, 1127 | yes, in substance |
| calls.py:99-166 "still use one root" | `_read` at 118; `read_e3` at 104 | yes; rules are refused by name |
| calls.py:154-166 strict tree, no shared child | 118-187, and choices.py `waiting` | yes; refused by name |
| arms.py:69 `check_source`, 103 `carried`, 179 `Paths`, 222 `check_cells`, 250 `check_endings` | 97, 137, 213, 256, 284 | yes; `check_source` now covers the whole graph |
| choices.py:187, 210, 255 (tables, heads) | 306, 329, 374 | yes; tables of heads, no matcher |
| "a1.h does not establish a working analysis" | a1_analysis.h, a1_enter, a1_select | **no longer**: analyses run at HEAD, rules do not |

## Runs

- `cases.py`: 50 of my starts, both observers, all as the pages say. Eight planted faults (PLANTS.log): each is seen.
- `separators.py`: 44 starts for the rows of SEPARATORS.md, both observers. All returns, stops and stated prices are right, also (8,3), (5,2), and W=2 against W=3. The planted `empty-child-unchecked` is seen.
- Two of my own first expected answers were wrong; see the end of EXPECTED.md.

NOT RUN: the guard row of SEPARATORS.md and all guard programs on the reference; the rows on capacity and cleanup, which no start can show; any compiled image; Windows.

## What can be used now

- The writer of the rules patch: PROOF.md section 2 as a check list, with F2 to F4 added. `cases.py` as starts with frozen answers.
- One next-row link per head: use it. Copying rows is exponential.
- Not usable as evidence: the 75,654 runs, for jumps in definitions by rules (F1).
