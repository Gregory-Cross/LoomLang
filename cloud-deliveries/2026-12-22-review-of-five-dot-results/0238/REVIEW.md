# 0238 · Review of "two open theorems in Lean"

**Verdict: PASS WITH NITS.** The three paper proofs hold. All three Lean files compile unchanged. The hypotheses of Lifting.lean can be met,
but the file says nothing about Core's machine. I have proved what it leaves open: with the files next to this page, ExactlyOne,
SufficientGrant and the larger-grant theorem are proved in Lean about Core's own `next`. Those proofs are mine (PROPOSED), and somebody else
must read their statements before anyone relies on them.

**Subject.** The folder is not about ownership of values. It says nothing of owners, holders or tickets. A "hold" in it is a reserved credit.
The nearest thing is the origin rule: the ordinal of a paid event serves at most one argument position of a call. It concerns events, not
values, and it is right (proved, see `OrOK` in Exactly.lean).

## 1. Lean (SOURCE: runs here, Lean 4.28.0)
| File | Result | Repairs |
|---|---|---|
| CoreRepaired.lean | compiles, no message | none |
| More.lean | compiles, `#eval` prints true | none |
| Lifting.lean | compiles, no message | none; the worries in OPEN.md about binders, `subst z` and `append_assoc` do not arise |

`#print axioms`: runs_unique, runFor_sound, runFor_complete, noSite_outside, loop_arities, run_log, prefix_extend, run_sample, replay_returns:
propext. next_initial_runs: propext, Quot.sound. noOverspend, rank_runs, exactlyOne_of_cert, prefix_replay: propext, Classical.choice, Quot.sound.
No `sorry`, no own axiom.

## 2. Do the hypotheses of Lifting.lean say what is needed?
- **RankCert (line 7): meetable, but no weaker than its goal.** `Nonempty (RankCert s) ↔ ExactlyOne s` is proved in Exactly.lean (`cert_iff`).
  So exactlyOne_of_cert is an honest induction, and all the mathematics is in building the certificate. The delivery builds none.
- **replay_returns (line 118), prefix_replay (line 136): meetable, not vacuous, not the conclusion in disguise.** My relation `MS` meets the
  step premise in the form "both go on / the first is refused / the second is refused" (`next_rel`).
- `appendStep` holds for every machine (`next_grow`). `keepSample` holds only with "a sample was taken at a visit already counted" in `good`
  (`step_sample`). The delivery says this in words; it is right.
- Lifting.lean contains no fact about `next`. Saying that the Lean theorems are open was correct.

## 3. What I proved (PROPOSED; no axioms but the three of Lean, `leanchecker` accepts the files)
| Theorem | Statement | Premise |
|---|---|---|
| `sufficientGrant` (Grants.lean) | Core 738-742 word for word | none: every start |
| `exactlyOne` (Exactly.lean) | Core 707-709 word for word | `Admitted n s`, decidable |
| `higherGrantPrefix_admitted` | `HigherGrantPrefix` of Lifting.lean | `Admitted n s` |
| `anyTwoGrants` (Prefix.lean) | of two finished runs under ANY two grants, one record without its refused row begins the other | none |
| `higherGrant_needs_admission` | `HigherGrantPrefix` is false for `noSite` with grant (0,0) | - |
| `ten_admitted`, `endless_admitted`, `bad_refused` | the ten examples and f(x)=f(x) are admitted, More's two bad starts are not | - |

`Admitted n s`: no grounds; `arities`; offered, none and catalogue names have keys; the fields of seeded tuples have keys; from the root of
every definition a walk of depth at most n over the written sites resolves every site, literal and local. n is a bound for the check, not for the run.
Not needed for ExactlyOne, though PROOFS.md lists it: unique interning, canonical zero, valid selection and schedule.

## 4. The rank, on Core's own `next` (RankCheck.lean)
12,005 starts (5 by hand, the rest pseudo-random, three definitions calling one another), 361,310 steps: R = (4M+2)W + D falls at **every** step; every silent step
lowers D by exactly 1; no run capped, none ends `outside`. Kinds counted one by one in results.txt: entry, read, let push / bind / leave,
arguments, call inside, call at the tail, return from a callee, final return, tuple, get, length, add, sub, and work, construction and three
host stops.
- Core has no case selection and no jump, so "case" and "tail call by replacement" cannot be tested. A call at the tail pushes a frame like any
  other. E3 has both; the proof does not cover them.
- **What bounds M:** the largest body of ANY definition, not of the running one. So a call that brings in a new body stays inside it. Taking M
  from the top body only fails (918 steps).
- Entry and call may raise D: by at most 4M-2 (INFERENCE from the formula); the unit of work they pay outweighs it.
- Faults seen to fail: no reserve for the callee frame 3,014; let constant 2 instead of 3: 14,159; M of the top body only 918; M counted in sites
  1,028; factor 2 alone 78.

## 5. The grant theorems (GrantCheck.lean, whole Core rows, Core's `next`)
| | 100 programs, W 0..60, C 0..4 | 60 programs, W 0..30, C 0..12 |
|---|---|---|
| runs | 30,500 | 24,180 |
| ordered pairs, wrong | 2,836,500, 0 | 2,708,160, 0 |
| sufficient pairs (of them not ordered), wrong | 1,975,459 (1,359,482), 0 | 2,135,941 (1,535,730), 0 |
| any two grants (of them not comparable), wrong | 9,302,500 (3,660,000), 0 | 9,744,540 (4,352,400), 0 |
| returned, second grant not covering what was spent: returns again | 479,486, never | 618,564, never |

The last line means: what a returned run spent is exactly the least sufficient grant (tested; one half is `sufficientGrant`).
Seven planted faults each gave from 35,603 to 2.7 million failures (keep the refused row, erase nothing, work only, one unit less, a fixed direction for grants
that are not comparable, drop the paid host row, no shift).

## 6. Faults (all small)
1. **PROOFS.md:8, "M≥1 maximum node count over definitions".** It must say: nodes of the unfolded tree, a shared child counted once per
   position. "Child duplication is by written position" stands beside E, not M. With M = number of sites the claim is false: `add x x` with
   x = `add a a` and a a local has 3 sites, E = 16 > 12, and entry raises D by 15 against a factor of 14. Repair: add "counted by written position".
2. **Lifting.lean:82 HigherGrantPrefix** is false for an arbitrary start (see 3), and the report gives no example. Repair: put the admission
   premise into the statement, or add the example.
3. **PROOFS.md, part II.** SufficientGrant is proved as if admission were needed. It is not: the returning run is its own witness. The theorem is
   stronger than reported.
4. **REPORT.md section 2 and PROOFS.md part II, "no general incomparable-grant prefix claim".** Right for a fixed direction, but there is
   a clean theorem: one of the two directions always holds (`anyTwoGrants`).
5. **PROOFS.md:3, "E3 EDITION ... 19-42 (prices)"** ends too soon: return, sub.natural, sub.wrong-kind, top.entry and tuple.form are lines 43-47.
6. **desk.py** never shows its comparer failing. The six controls show that raw records differ, not that `compare` would catch a fault.
   The result is right all the same (section 7).

## 7. Counts
| Number in the report | Recount | |
|---|---|---|
| 27 panel members = 17 + 9 + 1; 205 grants | 27; 205 | OK |
| 5,535 runs | 5,535 | OK |
| 1,405 work, 607 construction | same | OK |
| 585 / 388 / 388 host before / hold / commit | same | OK |
| 205 pre-entry, 1,957 returned | same | OK |
| 348,705 ordered comparisons | same | OK |
| 304,819 sufficient, 208,864 not ordered | same | OK |
| six controls | six in desk.py (read, not run) | OK |
| fifteen public inputs | 15; the bytes at the named commits match all 15 digests | OK |
| 15 bound output files | 15 match | OK |
| 557 starts / 5,068 record lines; three reviewer inputs; clock times | - | NOT CHECKED: not in the delivery |

The recount ran the 27 programs on Core's machine (Recount.lean), not on the author's Python. So it also ties the desk model to Core in kind of end and spent pair.

## 8. Line references
| Reference | |
|---|---|
| Core 30-40, 74-88, 98-110, 187, 240-252, 266-272, 275-287, 288-292, 331-335, 353-362, 410-418, 468-482, 487-504, 608-627, 707-711, 728-742, 757-767 | OK |
| Core 435-605 "stage functions" | OK |
| More 5-60, 61-110, 111-120, 121-125, 126-132 | OK |
| E3 11-15, 57-71, 75, 116-126 | OK (first words of each line compared) |
| E3 19-42 (prices) | OFF BY LINES: 19-47 |
| ENTRY 7-18, 28-34; LET 5-13; OBSERVATION 9-17; RESULT 5-15 | OK |
| Driver 45-65; card 0207; 0221 and 0222 texts | NOT CHECKED: not in the delivery or in this repository's tree |

The prices of the nine forms in Core agree with E3-b for add, sub, get, length, tuple, call and reads (read, compared by hand).

## 9. What can be used, by whom
- Now: the statement and proof idea of all three theorems, for the nine-form Core, by whoever writes the short definition.
- After one independent reading: Grants.lean, Prefix.lean and Exactly.lean, as the Lean proofs that were open.
- Not: E3's cases, rules, jumps and compare; the link from a document to a resolved start; the reference evaluator; the compiler; bytes.

## 10. Ideas (PROPOSED) and lesson
- Put `Admitted` beside the short definition: it is a program, so a reader of start documents can be tested against it.
- `anyTwoGrants` gives a cheap test of the reference evaluator and compiled programs: run at two arbitrary grants and compare the shorter record.
- "What a returned run spent is the least sufficient grant" allows measuring with one large grant and predicting every smaller one.
- Extending to E3: a jump pays 1 and replaces the frame, a case selection is silent; give the subject frame its own unit in D.
- Lesson: a certificate with free `good` and `rank` can always be met when the goal is true. Ask of each lifting lemma: is its premise weaker than its goal?

## 11. How to run
Put CoreRepaired.lean, More.lean and Lifting.lean of the delivery and the files here into one folder, set LEAN_PATH to it, and run `lean -o X.olean X.lean` for
CoreRepaired, More, Lifting, Grants, Prefix, Exactly, Panel in this order (Exactly: 34 s, the rest a few seconds). Then compile RankCheck and GrantCheck
with `lean -c` and `leanc`, and run `RankCheck 12000`, `GrantCheck 100 60 4 23`, `GrantCheck 60 30 12 5`. Recount: `lean --run Recount.lean`.
Lines whose name begins with PLANT must be above 0; the BAD lines must be 0.

NOT RUN: the author's desk.py; the reference evaluator (the claims concern Core only).
