# Edition 3 in Lean

**Verdict.** Done: values, programs and runs of edition 3 with their prices are defined in Lean 4.33.0. The four theorems, a rule for each form and the three programs are proved, with no gap and no added axiom. The evaluator in Lean agrees with the reference evaluator on all 400 generated programs of `a3a-pair` (4,159 starts, each under both observers, 103,562 events), and with every checked prediction in the edition's `checks.json`.

**Still open.**
1. An owner should say what a visit number counts: a site when its evaluation starts, or when its event is ready. The pages say both. It decides where a scheduled interruption falls and what the exact observer samples (CHOICES.md, 8).
2. Analysis and rules (`a3b-pair`) could not be compared with the reference evaluator, which does not accept that profile. The evidence there is weaker: 28 starts with desk predictions, 26 small matching and analysis cases, and the proofs.
3. The edition names three sources that are not in the repository (CHOICES.md, 20).
4. That the model says what the pages say is not a theorem. It rests on the quotations, on the list of choices and on the comparisons.
5. Not proved: that the rules suffice for every finished run, and that the check of paid arguments, which the model leaves out, can never refuse a call (CHOICES.md, 6).

Labels: a definition carries its SOURCE sentence beside it. Modelling choices are PROPOSED. The theorems hold for the definitions here, and that they hold for the pages is an INFERENCE.

## What is where

| File | Content |
|---|---|
| `LoomE3/Value.lean`, `Program.lean`, `Price.lean`, `Run.lean` | The definitions |
| `LoomE3/Total.lean`, `Allowance.lean`, `Refused.lean`, `Width.lean` | The four theorems and their companions |
| `LoomE3/Admission.lean`, `Checks.lean` | The checks before entry, with small cases decided by Lean |
| `LoomE3/Rules.lean`, `LoomE3/Programs/` | The rules, and the sum, the greatest common divisor and the search |
| `LoomE3/Decode.lean`, `Main.lean` | The reader of start documents and the program `e3run` |
| `THEOREMS.md` | Each theorem in a few sentences for a mathematician |
| `CHOICES.md` | The twenty places where the pages left a choice |
| `scripts/`, `results/` | Checks and their output |

## How the model is built

A state of a run holds what is being evaluated, what waits for its value, the two balances, and the events so far. A function `plan`, which cannot see the balances, says what comes next: a free step, an event with its price, or an end. Only the function `pay` looks at the balances. It checks work first, then construction, and either refuses the event or pays it whole. A run returns, fails at an unmatched call, is refused, or is interrupted by the schedule. Theorems 2 to 4 rest on this separation.

## Checks that were run

| Check | Result | Planted faults |
|---|---|---|
| Build from nothing, 28 jobs | passes in about half a minute | In the definitions: 6 faults, each of which made a proof fail |
| `scripts/Audit.lean`: axioms of all 494 theorems, with those that Lean generates | only Lean's own three: `propext`, `Classical.choice`, `Quot.sound` | A gap (`sorry`) and an added axiom: both found |
| `scripts/check_quotes.py`: every quoted sentence looked up in its page | all found | A changed sentence: found |
| `scripts/compare.py` with the reference evaluator | no difference, every row and every kind of end reached | 15 by the subagent that wrote it, 4 more on the final files: all found |
| The same with another seed, 120 programs, on a freshly built reference | no difference | |
| `scripts/predictions.py`: 180 indexed starts, 20 derived ones, 38 report and interruption trials | no difference | The same 19: all found |
| Matching and analysis cases in `Checks.lean` | pass | 4 faults: each stopped the build |

One planted fault, a constructor pattern that ignores its case number, passed both comparison scripts. That is why the cases in `Checks.lean` were added; they find it.

A second subagent read the definitions against the pages without knowing my reasons, and compared about 5,500 further random starts by its own scripts, with no difference. It found that the record of a refusal lacked the operands and that the checks before entry lacked the profile, the operand screen and the schedule. These were added, and everything was rebuilt and compared again. Its scripts are not delivered.

## Limits of the evidence

- Lean came from the conda-forge package `lean4` 4.33.0. The hosts from which elan downloads were not reachable.
- The reference evaluator was built with OCaml 5.3 on Linux. Its staged sources match the repository's lock. One library function that OCaml 5.3 lacks was supplied in a separate module, so the executable is not the recorded image.
- In a refused `get` the reference does not say whether the index was inside, so there the comparison treats `get.inside` and `get.outside` as one row (CHOICES.md, 7).
- Few random starts reach the width interval of a subtraction with adjacent widths: a fault there showed in only 3 programs. The interval is proved for all naturals.
- The comparison does not cover node names, digit reads, structural records and the place named in a pre-entry report, since the model has none of them.
- The desk predictions are themselves INFERENCE in the repository, not runs.
- The reader of documents and the printing are tested, not proved.
- NOT RUN: `a3b-pair` on the unchanged reference evaluator, the probe image, recursive `a3a-pair` programs in the delivered comparison, storage and delivery failures, and any compiled image of the compiler.

## To repeat it

~~~
lake build
lake env lean scripts/Audit.lean
python3 scripts/check_quotes.py
python3 scripts/build_reference.py OUTPUT_DIR
python3 scripts/compare.py OUTPUT_DIR/evaluator
python3 scripts/predictions.py ../../compiler/m2/editions/E3
~~~

Lessons: a comparison finds only faults in what both sides can run, so plant a fault in each clause, not only in each price; the one that passed showed that rule matching had no test at all (`LoomE3/Checks.lean`).
New ideas: (PROPOSED) let the step function choose the next event without seeing the balances, also in the reference evaluator and the compiler, since independence from the allowance then holds by construction; use `e3run` as a second evaluator for `a3b-pair` before the reference supports it; keep `check_quotes.py` for any page that quotes another.
