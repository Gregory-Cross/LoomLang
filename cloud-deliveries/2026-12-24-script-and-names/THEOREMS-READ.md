# The two theorems, read word by word

## 1. What they say, beside what I had written down first

SOURCE: the Lean text. My own expectation, committed before I opened them: [before/STATEMENT.md](before/STATEMENT.md).

| Words of the statement | What they mean | Beside mine |
|---|---|---|
| **0635, `runs_rename`, `runs_back`:** `defn`, `occ` one to one on *all* texts, `defn "" = ""`, `occ "entry" = "entry"` | names of definitions, and of sites, each by one map for the whole program | mine lets each definition rename its sites in its own way. Theirs can't: a site `a` in two definitions must get the same new name in both |
| `schedule r σ` | the interruption is told of the new names | the same. Left as it was, 56 to 60 of 60 drawn runs came out otherwise |
| `outcome r o` | value, balances and prices unchanged; sites renamed in events, refusal and interruption | the same |
| backwards only for a schedule of the form `schedule r σ` | a schedule that names a site outside the image isn't covered | harmless for runs that return, since these don't need the schedule |
| **0635, `prefix_runs`:** `Closed P`, `defs ++ ds` | every call in P, also in a branch never taken, goes to a definition of P; new ones stand **behind**; the same entry | **weaker than mine: one definition in front, or two exchanged, isn't covered.** In a file, "in front" is as natural as "behind" |
| **0640:** `name` one to one, three names fixed | choices renamed in program, input, literals, patterns, and in the answer; the count stays | the same. `truth` needn't be fixed for this theorem: no operation answers in it |
| `ending` maps `returned`, `failed`, `cut` | the operands in a refusal carry the new names too | the same |

**Not covered by either, and rightly:** another order of rules, arguments, constructors; another number; the parts of a document outside the program. They say themselves that nothing is proved about reading a file.

**What a user misses:** P and its change must be written as `program r P` or `extend P ds`. Nobody writes a program that way: one has two files. There was no lemma from two files to the theorem, and names and new definitions together needed two steps.

## 2. A renaming that meets the conditions and changes an answer or a price?

**None found** (SOURCE: [checks/drawn.py](checks/drawn.py), [results/drawn.txt](results/drawn.txt)). 600 drawn programs, 300 for each edition, three seeds; at one and the same time new names for definitions, sites, parameters, variables and choices (also exchanged ones, and one of 50 letters), the definitions in another order, one to three more. Both observers. Compared for each event: kind, visit, price, balance before, deficits; and the end. Ends: results, failures, stops for want of allowance or by interruption. **0 differ.** With one condition broken they do: input not renamed 24 to 26 of 60, schedule not renamed 56 to 60, one number changed 16 to 18.

What does change ([results/edges.txt](results/edges.txt)) is **whether the evaluator lets the file in**: a choice with a dot in its name, two choices made one, a choice called `order`, a site called `entry`, or a new definition that calls something missing or uses a choice that isn't declared. The run isn't changed then; there is none. The page says it.

## 3. Built from nothing

Their 15 files of theorems, examples and controls compile on editions 3 and 4 of today's series, themselves built from nothing. None rests on more than Lean's own three axioms, and `leanchecker` read the twelve that hold theorems again. NOT RUN: their `GraphDump635.lean` and their Python comparers. The files for the two editions differ in the name space, and in one word in one proof.

## 4. Shorter

[Renamed.lean](patches/2-names.patch): **480 lines, comments included, for both theorems and both editions**; edition 4 has the one line `borrow "E3/LoomE3/Renamed.lean"`. Theirs: 821 lines for each edition, 1,642 together. And it says more: definitions at any place, new ones anywhere, two equal ones made one, each site by itself.

Two ideas make it short:

1. **One step for all.** `plan_eq` says that whatever comes next in P comes next in Q, for names, places and choices at once.
2. **An extension is a renaming too.** A call to a definition that P doesn't have is sent to one that Q doesn't have either. So nothing about "closed" programs has to be carried through every step, which is most of their file on extensions.

A third makes it usable: for runs that return, the names of the sites are simply taken away on both sides (`noNames`), so nobody has to write down a map of sites. The exact correspondence of all runs, with visits, refusals and interruptions, stands beside it as `Renaming.runs_named`.

**Left out:** 0640's lemmas on exchanging branches (`findArm_perm`, `analyse_perm`). They are right, but stop at one analysis; no theorem on runs uses them. Their Python comparers of documents: the comparison in Lean takes their place, without their limits.

## 5. The one lemma

`run_before (same : Alike { place := … } P Q)`: what a run of Q returned, P returns, for the same allowance and price. `same` is proved by `⟨rfl, by cbv⟩` for two written programs; program 11, with 312,000 characters, takes 2 s. If they aren't alike Lean prints both.

| Carried over | Lines from `theorem` on |
|---|---|
| 01 with other names behind a new definition: every answer, every price (`Carried.whole`) | 2 |
| 11 with `planar` called `drawing` and a definition more (`Carried.rotationRun`) | 5 |
| `square` of the page, all names new, behind `next` (`againReturnsNat`, `againPrice`) | 7 |
| 01 in edition 4 beside a definition with `mul` and `shl` ([checks/Four.lean](checks/Four.lean)) | 2 |

**The third, by a subagent that knew only the page:** a program with three definitions, all names new. Proof and price right at the first try. A fourth, with two operands of an addition exchanged, it recognised as not covered, and said which. It named four gaps in the page; all are mended, and the mended page was not tried again: NOT RUN.
