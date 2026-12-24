# B: the first five programs and the step to edition 4, second reading

SOURCE, read or run here with Lean 4.34.0 on Linux, unless marked. Series 12 and the owner's patch `i` of after-the-freeze hold the same lines as first-five; only counts and a few words of two READMEs and of PROVED.md differ. So I read them there.

## Verdicts

| Lines | Verdict |
|---|---|
| `Shelf/First.lean`; `Behaves.any_run` and `Behaves.cast` | **GO** |
| `Shelf4/Carry.lean`, `Shelf4/First.lean` | **GO.** True as they stand. They didn't say one thing; it is now proved (patch 11) |
| section 01 to 05 of both audits; the row for 05, `first` and the faults in both `check.py` | **GO** |
| `check` in `e4/1` | not judged: series 07 takes its place |
| PROVED.md and its line on the page of 01 | **GO with 10** |
| the paragraphs on 01 to 05 in both READMEs | **GO** |

## The statements, unfolded

- `Returns P x v p`: for **every** allowance k there is one run and no other. If k covers p in both kinds, the run ends in v, its events cost exactly p, and k − p is left. If not, it is cut, and the kind that it names is one in which k is too small.
- `answer` and `price` of 01 to 05 are closed formulas or recursions on the input alone. None mentions the program. 01: n + 2. 02: max(n, 6). 03: n(n + 1)/2, a whole number since one factor is even. 04: `added`, which `answer_numbers` and `otherwise` turn into "the sum, or none". 05: what stands in `option.1`, else 0. Each `match` ends in "everything else", so wrong kinds are in.
- `enters`: the start is let in exactly if every case in the input is one of the program's. No condition is hidden in any of the theorems.
- `any_run`: any run under any schedule ends in one of three ways, and there is no fourth.

120 drawn inputs of all kinds, 560 runs on the evaluator, on both editions, at exactly Lean's price and one unit below: 0 differ (`checks/prices.py`).

## The step from edition 3 to edition 4

`same_runs`: for every program P of edition 3, input, allowance and schedule, a run of P on edition 3 is, written over, a run of `P.on4` on edition 4: same end, same balances, same events in the same order at the same prices. **True as it says.** `Behaves.carry` and `returned_back` follow, since on each edition there is exactly one run.

**On what does it rest?** On one lemma, `step_on4`: one step of edition 4 does with a state of edition 3 what edition 3 does. That one computes both definitions of a step. So it also fixes `on4`: exchange two operations, rows or endings in it, and it no longer builds. What no step looks at, it can't fix. One such thing matters: the **declared choices**.

**What it doesn't say:** whether edition 4 lets the start in. A run is defined for refused programs too, and the README's "any program of edition 3 runs here as it did there" sounds like more. For 01 to 05 `enters` said it, for the others nothing. A planted `on4` that forgets the declared choices was noticed by the fingerprints, but not by the pins. **Patch 11 proves it for every program, input and schedule** (`enters_on4`: `P.on4.enters σ x = P.enters σ x`, written over), with a pin and a planted fault. That `on4` no longer builds.

**Tries to break it** (`checks/break.lean`, `checks/both.py`)

| Try | What came out |
|---|---|
| an operation that edition 3 doesn't know | no `P.on4` holds one of the seven, at any depth (proved). So the step says nothing about such programs, and doesn't claim to |
| a call in last place | the same run, cut in the middle or not. Edition 4 lets a *compiled* program reuse the place; neither text in Lean counts open calls |
| names of values | the texts of `Run.lean` have no names, so the step says nothing about them. On the evaluator they are the same in every run below |
| 658 starts and refused documents of edition 3 (its test set, the shelf, `docs/start`), once with `a4-pair`, on the evaluator | profile `a3b-pair`: 458 of 458 the same, names included (195 of them refused documents). `a3a-pair`: 192 the same, 8 not |

The eight are due. Seven lack a row that `a3a-pair` doesn't have and `a4-pair` has; one uses `divmod`. In Lean `enters` means `a3b-pair`; its text says so.

INFERENCE: that the two texts in Lean say what the editions' pages say is not part of B.

## The checks from nothing

| | E3-shelf | E4-shelf with patch 11 |
|---|---|---|
| `check.py --fresh` | [passed](results/fresh-e3.txt), 69 files read again by the kernel, 3,326 theorems | [passed](results/fresh-e4.txt), 107 files read again, 3,336 theorems |
| axioms, file by file | **none** in the 259 files of all four folders, 14,464 theorems | |

An axiom planted in a file of its own is found by the same search.

**Six faults of my own** ([results](results/lean-faults.txt)): the step only without a schedule; `on4` without the declared choices; the way back with a condition on the allowance; `enters` of 01 in one direction only; what is left after a paid run no longer said; the theorems on 01 about x + 3. **All noticed** by the fingerprints; five of six also by the pins when somebody writes the fingerprints anew without reading. The sixth is the one that patch 11 closes.

## PROVED.md

Two fresh subagents, one before and one after my mends. **All that the first one believed afterwards is true:** what comes back, the exact price, the stop, that the software could still print something wrong. What it stumbled over, and patch 10 mends:

- "edition 3, **its present version**": false from the day of the freeze. Now it names both editions, and that 01 has the same answers and prices on edition 4.
- "kernel" and "what their yes means" were not explained.
- Which kind is named if both are too small: work, if both run out at the same step.
- The bold sentence promised n + 2 without "if you allow it enough".
- That a script compares the program with its file wasn't among the things to believe.

The second one believed only true things too. It asked for the last two of these once more, so I changed two sentences after it; those nobody else has read.
