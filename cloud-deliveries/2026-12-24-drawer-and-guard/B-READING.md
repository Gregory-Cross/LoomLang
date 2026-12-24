# B, the lines that only their author had read

SOURCE, read and run here on Linux with Lean 4.34.0 and Python 3.13, unless marked. Base: `8ba9ad83`, way A, `words`, `e3/01`–`05`, B's two patches for edition 3, the eight of `last-lines-four/series`, `e4/01`–`06`, B's other five. All apply in this order without a change.

## The search for axioms, `Fingerprint.lean`: GO with [patch 1](patches/1-guard-E3.patch)

I wrote down five ways [before I opened the code](BEFORE.md). In each the main theorem on program 07 keeps its words, and its proof rests on an axiom of mine that says `False` ([attacks.py](guard/attacks.py), [log](guard/attacks.txt)).

| Way | B's guard |
|---|---|
| 1 a file with the word `module`, whose proofs stand in a second compiled file | stopped |
| 2 an opaque constant between axiom and theorem | stopped |
| 3 an axiom in the type of a constructor | stopped |
| 4 an axiom whose name prints like `Classical.choice` | stopped: names are compared, not printed words |
| 5 an axiom in a new file of `../E3`; the same in a module named `Init` | stopped; the second doesn't build |
| **6, found while reading: two files, each with the other's theorem as its axiom** | **passed the whole check**, kernel included |

**Number 6.** File T has `axiom trick : False` and `theorem track : False := trick`. File U has `axiom track : False` and `theorem trick : False := track`. Neither imports the other. A third file imports both. Lean allows an axiom and a theorem of one name and type to meet, and keeps the theorem (`subsumesInfo` in Lean's `Environment.lean`). So both axioms are gone, each theorem rests on the other, and `False` is proved. `leanchecker` reads each file by itself and sees nothing wrong. `collectAxioms` has the same blind spot (INFERENCE from its source; the audits of `../E3` and `../E4` use it, but their checks refuse the word `axiom` first).

It needs no code that runs while building, so the README's "what no check notices" doesn't cover it.

**The mend**, 5 lines: read the list of each file by itself, and refuse any axiom there. Then number 6 is stopped, an honest file with the word `module` still passes, and all 56, 34 and 142 fingerprints stay. Why this is enough (INFERENCE): the kernel reads each file again on top of what it imports; if no file has an axiom of its own, each theorem is proved from theorems of earlier files, also where two files prove the same one. B's loop stays: it finds the axioms that Lean itself brings, such as that of `sorry`.

One planted fault more in each folder. With B's guard it passes in both; with the mend it is noticed in both.

## `check.py`, the function `check`, and `faults` from `pins` on: GO

The order is right: build, sources, fingerprints, audit, kernel; each failure ends it. The seven lines do what the title says: a "mended" fault counts only if Lean built it, and if the pins object after the numbers were written anew.

One thing to know, no fault: the kernel reads the files of this folder only. A false theorem put past the kernel in a new file of `../E3` passes here (way 7 in the log) and is stopped by that folder's own check ([log](guard/way-7-in-E3.txt)). So run both after a change of `../E3`.

## The false example and the last three paragraphs of the README: GO

The example fails if examples aren't read, and nothing else would say so. A file that lets only this one through would still pass the pins; the fingerprints stand behind them, and the README says so.

The paragraphs are true. With patch 1 they need no fourth.

## L5, L10, L15, L17 of the layout page: GO

I planned [two programs](layout/plans.json) by hand from the page and committed the plans before the emitter ran. They have a jump, calls handed over and calls that wait, a choice inside a tuple, rules with choices in them, a `let` in an arm, a site at two places, the entry printed twice, a group of three and one of five, a chain that grows with D, and an order with a circle.

**None of 309 answers differs** from the emitter's text ([compare.py](layout/compare.py)). Four planted slips, one for each sentence, are seen. I didn't have to read any of the four sentences twice.

## The writer: GO

`find_tables`, `find_groups` and `Tree.choice` do what L15, L7 and L9–L10 say. The test: 0 of 1,067 texts differ, for 64 and 130 open calls; [20 of 20 slips](layout/slips.txt) are noticed. On my two programs the writer's text is the emitter's too, for D = 1 to 5, 64 and 130.
