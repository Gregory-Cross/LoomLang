# 0377, where each name ends: proposed verdict RETURN (one real fault in the tool, small repair attached; rule, proof idea, text marks and numbers hold)

SOURCE = read in a bound file; INFERENCE = my reading or result; PROPOSED = a change.
Author's files: `dot-deliveries/2026-12-23-DOT-0377-WHERE-EACH-NAME-ENDS/`. Draft: `text/EDITION.md` with `patches/text-last-read.patch`.

## Faults

**1. The JSON marks and the marked model lose or misplace a mark when a scope's body is itself a let.** `mark.py`, `Marks.point`
(`self.points[key]=...`, key = definition, path, phase), with `bind` called from the let case of `walk`. A let that is the root, a
rule's body or a branch's body has the same path as that scope, and both write phase `begin`. The second write replaces the first.
- Smallest lost mark: `main(p) = let l = 0 in l`. p is never read and must end at its beginning. JSON: no end for p at all.
- Smallest wrong mark: `main(p) = let l = p in 0`. The key holds l, the unread let. `marked_model.py` looks it up at the start of the
  activation, where l doesn't exist: `env[name]` is a KeyError (INFERENCE from the code; his script wasn't run).
- The annotated text is right, since `by_site` keeps both.
- It is in the delivered files. In the archived checkers the text has 1239 / 1307 / 1411 marks (prime / shortest / groups) and the JSON
  1227 / 1294 / 1402, the numbers of REPORT section 5. The 12, 13 and 9 lost marks are all `begin` marks, the first
  `check.s0.b1` at `root/2` of prime (`archive.txt`).
- In my own version of his method with his keys, 4,973 of 301,636 bindings lose their end, 6,929 marks name a binder that hasn't begun,
  and 389 of 4,000 runs with values break off. With one key for each site: none.
- Why his 6,000 runs didn't show it (INFERENCE): no drawn program has an unread name whose scope's body is a let. In the checkers the lost
  names hold the empty tuple or otherwise don't change V at the compared events, so all peaks agreed.
- Consequence: REPORT section 5, columns "possible release marks" and "executed early ends", are too low. The second is a lower bound.
- PROPOSED repair: a phase `let-begin` of its own for lets (`corrections.patch`).

**2. Marks at an else that isn't there.** `mark.py`, `walk`, case `case_of`: the `else` point is written also when `other is None`. Smallest:
`case p of option.0 _ => a; 1 _ => 0`, with a a name in scope, gets `else root/3: a`. By the draft such an analysis covers every number, so
nothing is chosen only for a subject that is no case of the choice, and that is the `outside` mark. No run is wrong, but a reader is told of
a way that doesn't exist: 283, 327 and 355 of the marks in the three checkers. PROPOSED: write no such point (in the patch).

**3. PROOF.md doesn't say what a point is.** Its last step, "Hence the point marks can be derived", needs that path and phase name one moment.
That is false, and fault 1 is the result. It is the weakest step; the sentence is added in the patch. The equations before it are right.

Nit. The size of the marks isn't stated. They are made for each path, not each site, so nested repeated children double them:
`add(s1,s1)`, s1 = `add(s2,s2)`, and so on down to one read of x: 16 sites give 32,768 read points, one of which ends x (`archive.txt`).
Ordinary runs of such a program are as long, but the static tool pays this also for code that no run reaches. PROPOSED: one mark for each written
site with the condition "in the last run of each repeated child between the binder and the site". That is linear in the sites, times names.

## Question 1: ten programs by hand
Frozen before the proofs, algorithms and panels were opened (`FREEZE.md`, times and hashes in `FREEZE.sha256`; an erratum was appended later, so
the present file has another hash than the frozen one). `ten_check.py`, last read: draft rule 10 of 10 as by hand; author's text marks 9 of 10; his
JSON keys 7 of 10. The differences are P5 and P8 (fault 1) and P10 (faults 1 and 2). The hand marks are right in each. My own fault: P9 used a site
name with a dot, which PROGRAM-INPUT.md forbids. P9' replaces it (variable b0 of rule 0 and branch 0 of site r0 share one written name), and its hand
marks were made after I had read his scripts, so P9' isn't blind. Scope marks were compared by reading only: his `scope_end` texts say the same
as mine, "return or jump", also where no jump is possible (a let in an initializer).

## Question 2: the proof
INFERENCE: right for the draft's rule, with fault 3. Attacked steps:
- *Repeated child.* The first run has the reads of the second in its N, also through a let, a call's argument and a selection inside the child. A
  binder inside is subtracted and is new in each run. Leaving that out is caught (below).
- *Loops.* A jump is a root-position call, so N is empty and every binding has ended before its event, whether a parameter is passed on, dropped
  or swapped. A dropped parameter ends at the start of each round. The induction is over the events, not the callee's text, so it is sound.
- *Never read on this way.* Such a name ends at a selection, an else or an outside. It can end after its true last read or without any read on this
  way: the rule goes by what the text allows. The author says so ("not hindsight").
- *V under last read is never more.* Needs grants that suffice, which he states.

## Question 3: my checker
`names.py` has the draft's table, his method, and all ways through an activation where every analysis may take any branch, else or outside. A name must
end at the first moment after which no way with the same beginning reads it.

| | all programs to 6 sites (my forms) | 6,000 random programs |
|---|---:|---:|
| programs / definitions | 3,260 / 3,260 | 6,000 / 17,993 (7 more skipped: over 4,000 ways) |
| ways / bindings | 4,916 / 9,038 | 68,668 / 292,598 |
| ends at its last read | 4,428 | 105,238 |
| ends at its beginning, never read on this way | 3,604 | 87,119 |
| at a branch: after its last read / never read | 146 / 134 | 13,713 / 6,827 |
| at an else: after / never | 78 / 72 | 3,618 / 1,218 |
| at outside: after / never | 301 / 275 | 14,200 / 6,738 |
| hidden parameter at the choice of a rule | – | 53,927 |
| differences: draft rule, his text marks | 0, 0 | 0, 0 |
| differences: his JSON keys, lost / not begun | 314 / 736 | 4,659 / 6,193 |

Nine planted faults, all caught (`faults.txt`): unread name not ended, reads of a let's body forgotten, later children forgotten, second run of the same
child forgotten, only one branch counted at the subject, later reads forgotten at a selection, no end at a selection, none at outside, hidden
parameters not ended. The last wasn't seen by my first version; I then added hidden parameters to the ways, and it is.
Runs with values (`runs.py`, own evaluator of L-b, L-c, L-f): 4,000 programs, 442,636 events, 41,659 jumps, 16,251 analyses; 3,730 returned, 270 stopped at my
cap of 1,500 events. No read of an ended name, same prices and results in both rules, never more alive under last read, peak lower in 173. Four
planted faults were caught there too.

## Question 4: numbers and what can be relied on
There is no claim about record size or a price of marks: they aren't in the record. I wrote the six families again and ran the 3,000 programs on my own
evaluator (`panel.txt`): scope peak, last-read peak, value, W/C, events, jumps and waiting calls agree with every line of his archived panel, and so do the
archived native peaks, prices and counts. 0 of 3,000 differ.
- **Reliable:** the table of section 3 (348 and 500 lower peaks, falls 24 and 6, 40,257 events, 1,705 jumps); section 4 (33 and 18 fall to 14 and 14, W/C 232/25 to
  227/25, rooms 8 and 4); the marks as annotated text, apart from the impossible else marks; "logical height, not host memory".
- **Not reliable:** the marks as JSON; "executes static marks" of the marked model for every program; the mark and early-end counts of section 5.
- "848/3000 lower" describes two families built for it. In my random programs it is 173 of 4,000. He calls it "not general speedup", rightly.

## NOT RUN
His scripts, original or patched (read only; the patch passes `git apply --check` and parses, and the method it gives is the one with 0 differences above). The
native evaluators. The peaks and W/C of the three checkers. Refusals by W, C or L, and stops. Rules where none matches. The reader study. Hashes of his bindings.
Drawn programs have choices of two cases; `order` is only in P1–P3 and the loop family. Reproduce: `python3 -B check.py small|random|faults`, `runs.py random` (81 s) `|panel FILE`,
`ten_check.py`, `archive.py DIR`.

## Added by the lead reviewer
Faults 1 and 2 are confirmed by running the author's own `mark.py`, which is itself the result, on the three smallest programs: `run_mark.py`, output in `run_mark.txt`. As delivered, the end of p is missing in the first and the needless `else` mark stands in the third. With `corrections.patch` both are right, and the delivered tool is the failing control. `marked_model.py` was still only read. Its `end_at` looks up `env[name]` for the key ('main', ('root',), 'begin'), which holds the let's name before the let exists.
