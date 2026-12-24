# A checker for compiled programs, first part

SOURCE means run here on Linux or read at 4f07c55f. INFERENCE and PROPOSED are marked.

| Asked | Verdict |
|---|---|
| **Can we say it of one program?** "Every run of this text writes the evaluator's record" | **Yes, for programs without rules, given 21 sentences about the runtime.** [textcheck.py](textcheck.py): 400 lines, imports nothing of the emitter |
| Does it accept what is right? | **Yes.** All 1,108 texts of the repository in its part, and 1,000 of 1,000 drawn programs. Those 1,000 also ran: 2,000 runs, all equal to the evaluator's record |
| Does it refuse what is wrong? | **76 of 76 planted faults.** 63 show in a run, 13 only by reading |
| Can it be fooled? | **It could, at the edges.** No accepted text wrote a wrong record. Two were accepted whose image refuses every run, three that don't compile. All are closed ([ATTACK.md](ATTACK.md)) |
| Is there a proof? | **Yes, with the runtime as assumption** ([THEOREM.md](THEOREM.md)). The central step is proved **in Lean**, with calls, analyses, loops, budgets and stops |
| Its weakest step | that the printer of records uses no cell or node number: found by reading, supported by 250 renumbered texts |

## Still open

1. **A second reader.** I wrote the checker, the faults and the proof. PROPOSED, and not for the repository before that.
2. **The runtime is assumed.** The set of edition 3 sees faults of 20 of the 21 facts, but has holes: that a jump at level 64 must not stop, that the depth is tested at all, and six more are seen only by starts written for them ([RUNTIME.md](RUNTIME.md)).
3. **335 texts are outside**, each named: 239 have rules, 50 a ground before entry, 46 an analysis as an operand.
4. **Windows and the pinned compiler: NOT RUN.** gcc 13, -O1; 100 programs also at -O0.
5. **Lean 4.34.0: NOT RUN.** The proof was built with 4.33.0, the newest I could get here.
6. **Later, for the owner:** should a build stop at a REFUSE? My advice: yes, after two weeks in which it only reports ([WAY.md](WAY.md)).

## The nine parts

| | | |
|---|---|---|
| 0 | What exists, and what it doesn't show | [EXISTING.md](EXISTING.md). `certify.py` came first and also takes rules. It lacks a relation, a theorem and its own digest, and lets a late release pass |
| 1 | The relation | [RELATION.md](RELATION.md) |
| 2 | What the runtime must do, and which test sees it | [RUNTIME.md](RUNTIME.md) |
| 3, 4 | The checker and its runs | [results/right.txt](results/right.txt), [results/drawn.txt](results/drawn.txt) |
| 5 | Faults and attack | [results/faults.txt](results/faults.txt), [ATTACK.md](ATTACK.md) |
| 6 | Theorem and Lean | [THEOREM.md](THEOREM.md), [lean/](lean/) |
| 7 | What it can't see | [LIMITS.md](LIMITS.md) |
| 8 | The way on | [WAY.md](WAY.md) |
| 9 | For the owner | [OWNER.md](OWNER.md) |
| | To run it again | [REPEAT.md](REPEAT.md) |

**The shelf.** 13 programs: 9 accepted, 3 outside because of rules, 1 (07) without a text, since the emitter doesn't take it yet. **The set of edition 3:** 270 documents have a text: 200 accepted, 70 outside, none refused.

## More evidence

- **Two cells made one**, in the rows and in every line alike, in 450 drawn texts: 156 were accepted, and all ran equal. 294 were refused; a run at one start showed 130 of them to be wrong.
- **The older checker** agrees on all 1,108 texts. INFERENCE: weak evidence, since I had read it before I wrote mine.
- **Each condition switched off in turn:** of 73, my wrong texts notice 33 ([results/weaken.txt](results/weaken.txt)). Among the other 40 are conditions on the start, which these texts don't touch, and conditions behind which another line refuses the same text. I did not go through all 40: the second reader should start there.
- **Lean:** 14 changes of checker, text or runtime in the model each break the proof ([results/lean.txt](results/lean.txt)). That shows that the proof depends on these places, not that each condition is needed. Axioms: Lean's usual three; no `sorry`.

## What you should know of the limits

- An accept excludes runs with more than 64 waiting calls. The program then stops with `stack guard`.
- Some refused faults are harmless to the record, such as a value let go one step late. The checker asks for the page's order, and refuses them on purpose.
- The Lean text and the Python checker are two texts. That they ask for the same was compared by reading.

**Subagents.** One measured the runtime's facts, one attacked, for 40 of the 60 minutes: it had no further idea with a chance. I repeated three facts and reran the attacker's script on the repaired checker. The first found ten places where my list of facts or my relation didn't fit the source; they are corrected.

Lessons: a checker leaks at its edges, not at its heart. All five wrong accepts were lines matched by a pattern, or rows that no walk reached; no line that is compared as a whole let anything through (ATTACK.md).
New ideas: (PROPOSED) (1) renumber everything that should be free and compare the records, a cheap test that the printer leaks nothing (`tools/free.py`; for the emitter's tests); (2) put the starts by hand of `tools/facts.py` into the next test set, they close eight holes; (3) merge two cells at random as a source of wrong texts that look right (`free.py --merge`; for `check_image.py` and the emitter's own checks); (4) use the Lean relation as the pattern for edition 4's compiled programs before its emitter is written.
