# C. The second planner and writer (dot/0597)

Written 2026-12-24T12:54:39Z. SOURCE, read or run here on Linux with Python, unless marked. No C was compiled or run. Pages and line numbers: main at 8ba9ad83 with the eight patches of last-lines-four. K = `compiler/m2/machine/calls.py`, A = `arms.py` beside it.

**Verdict: PASS WITH NITS, as a second writing of the emitter's plan. It is not independent of the emitter.** It imports nothing from it and takes no cell or row from the text, and it writes all 936 running texts of both editions' sets again. But most of what decides the plan stands only in the emitter, and was read there. So a yes says "the emitter did what it means to do", not "the plan is right".

## 3. Where its rules come from

- SOURCE: its rules come through 0594 from 0586, and `LIST.md` of 0586 names its own source: "final last-lines-four series, compiler/m2/machine/{calls.py,arms.py,a1_emit.py}, runtime/..., edition E4 read pages". The reports of 0594 and 0597 call the same files "independently written". Both have `calls.py` among their inputs.
- SOURCE: `plans` in `invariants.py` 56 to 122 is `frames` and `longest` of K 824 to 866 in other words: the same closure over what a frame can go on to, the same extra row for the entry, the same settling, the same early end.
- SOURCE: one more empty cell in the array of a call, in each body with a choice (`canonical_writer.py:115`). Its only reason is what one C compiler does without optimization, and only a comment in K 1369 gives it.
- INFERENCE: names prove little. 82 of its 186 longer names are the emitter's too, but nearly all are also words of the runtime. `silent` and `ways` aren't.

Five rules that decide the plan:

| Rule | Page | |
|---|---|---|
| 1. Operands from left to right; a site written twice is two visits | E4/EDITION.md:107, "evaluated in written order ... each time is a visit of its own" | **stands on a page** |
| 2. A call of the own definition in last place is a jump; first the inner binders go, then the parameters from the last to the first | docs/design/DESIGN.md:1497; E3/EDITION.md:85, "release nested binders then parameters in reverse" | **stands on a page** |
| 3. A call of another definition there is handed over, always, but not by the first frame. Definitions that do so form groups, each with one driver | E4/EDITION.md:49: the program "**may** *hand over*", "two builds may choose differently", the first frame "hands nothing over" | **half.** Which places are chosen, and the groups with their drivers, stand on none: A 271, A 294 |
| 4. The cells of a frame: parameters, then variables of lets, arms and heads, then temporaries; paths share cells; the last form of a path writes the cell of the analysis. Rows children first, the entry first, then the other definitions by name | none found | **gap.** Only in A 9 to 24, K 154, K 330 |
| 5. How large the tables are: the largest sum over at most D open frames, plus one ticket | E3/EDITION.md:178 and m2/CONFORMANCE.md:3 say that there is a D and that the manifest names it. No page says how D is found or how a table follows from it; E3/EDITION.md:85 even says "No inferred capacity claim" | **gap.** Only in K 824 and `deepest`, `a1_bundle.py:156` |

Smaller gaps: the order in which the bodies are printed (0597 couldn't derive it and asks the text: four texts of 936); the empty cell above; the names of temporaries in diagnostics.
On a page, against my expectation: which analysis is screened (E4/EDITION.md:207).
PROPOSED: one page of some 40 lines, "How a compiled program is laid out", with 3, 4 and 5. Then a second writer could be made from it, and the emitter's comments checked against it.

**A nit that must be mended:** D is fixed at 64 (`invariants.py:116`, `range(63)`). A real build finds its own D. With 130 it says no to nine right texts, four of edition 3 and five of edition 4 ([results/depth.txt](results/depth.txt)). With 129 in that place it accepts all 936. The guards-last-lines branch found the same fault in 0586.

## 4. Slips of a tired programmer

[twelve.py](twelve.py), thirteen slips, on edition 4's set and the 101 starts of `a1_hand.json`. **Healthy: 804 of 804 texts get a yes from the writer**; the walk says yes to all 753 that its reader takes. "Own checks" are those of the emitter. For the other columns they were taken out. One-start: the mended checker of guards-last-lines, at most 24 texts each ([results/twelve.txt](results/twelve.txt)).

| Slip | Programs changed | Own checks | Writer | Walk | One-start |
|---|---|---|---|---|---|
| 1 operands of sub exchanged | 131 | refuse all | no, all | silent | no |
| 2 shl for shr (another price row) | 165 | refuse all | no, all | silent | no |
| 3 a variable's read takes the first parameter | 133 | refuse all | no, all | silent | no |
| 4 literals listed by number, not as written | 151 | refuse all | no, all | silent | no |
| 5 rules tried from the last to the first | 55 | refuse all | no, all | silent | no |
| 6 an arm gets its place as its number | 106 | refuse all | no, all | silent | no |
| 7 temporaries named from t0 | 804 | **silent** | no, all | silent | no |
| 8 parameters released from the first on | 124 | refuse all | no, all | silent | no |
| 9 nothing is handed over | 101 | **silent** | no, all | silent | no |
| 10 a call goes to another definition of the same width | 47 | refuse all | no, all | 35 end in a KeyError | no |
| 11 a shared operand's second visit counts for itself | 21 | refuse all | no, all | silent; its reader no, 20 | no |
| 12 screened analysis at the end of a let overlooked | 9 | **silent** | no, all | outside | outside: no to right and wrong |
| 13 sites under a rule that no call reaches count as live | 1 | **silent** | no | reader no | no |

- **Nobody noticed: none.** The emitter's own checks notice nine alone. The writer adds four: 7, 9, 12 and 13. There the emitter prints and checks with the same function, so its check can't see the slip.
- **9 is no fault.** The page lets a build choose so. A no of the writer means "look", not "wrong".
- **The walk alone noticed nothing.** It takes the plan as given and asks only whether cells are full and empty in turn; the author says so too. Its KeyError isn't a judgement.
- 12 is where only the writer helps: the program would run where the edition refuses it.
- INFERENCE, the blind spot: writer, walk and one-start checker share `bind_source`, `local_shape` and `plans`, and these follow the emitter. A rule that the emitter means wrongly passes all three. Only the comparison of runs with the evaluator finds that.
- NOT RUN: slips in how cells are shared, since they concern memory; a slip planted in the shared functions.

## 5. What it costs to keep

| | Writer (0597) | One-start checker (mended 0586) |
|---|---|---|
| Lines | **619 in five files**, without its reader of C text ([lean.py](lean.py) cuts them out; same answers, [results/lean.txt](results/lean.txt)) | 1,450 in eight files |
| Of them shared | `bind_source`, `local_shape`, `plans`, `unscreened`: some 250 | the same |
| Seconds, one core | whole sets of both editions 0.6, emitter beside it 2.4; the shelf's longest text 0.3 | shelf: up to 9.7 for one start |
| A yes holds for | the program, every start | one start and observer |
| Editions | 3 and 4 | 4 |
| Next edition | the profile's name in seven places, the operations in two, the image's edition and the digest's label; and each new rule of the plan once more | the same, and prices, machine and records |
| Example: A-FINAL.patch | **no line.** 07 and 14 get a yes at once | needs the new ending: no to one of the four starts of 07 and 14 ([results/after-A-FINAL.txt](results/after-A-FINAL.txt)) |
| Verdict of guards-last-lines | it read 0586 only | "RETURN as delivered"; mended file, "once somebody has read my lines"; "isn't readable in an hour" |

**Lean, PROPOSED: keep one, the writer.** It is the smaller and faster one, holds for all starts, and noticed everything that the other did and slip 12 besides. What the other alone gives, the record of one start, the evaluator and the compiled program give already.

**Price now:** some 620 lines in `compiler/m2/development` and one test over both sets, about 3 seconds with the emitter. Before it goes in: D as an argument; its lines broken so that one can read them (some have 300 signs and more); a head that says "made after the emitter, a no means look"; and the page of section 3.
**Price later:** each wished change of the printed text needs the same change here, or the test stays red. That is its use, and its burden.
**The walk:** 76 lines. No slip here gives a reason for it, but the writer needs one function of it. Keep it only for changes in how cells are shared.
**What is lost without the one-start checker:** a second opinion on one text where no evaluator is at hand. It can stay on its branch. Revisit when an edition is to be compiled that the evaluator can't run.
