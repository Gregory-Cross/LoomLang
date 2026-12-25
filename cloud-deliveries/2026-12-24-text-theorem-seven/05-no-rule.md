# 05. A call that no rule fits

**Verdict.**
1. The compiler patch applies to main e2c7b8b8 as it is and changes no text that exists today.
2. The theorem as it stands doesn't reach the new texts (`Doing.fits` refuses them, and nothing is said of a search that finds nothing).
3. The step is small, and it is done and proved: [E4-text-no-rule.patch](rules/E4-text-no-rule.patch), 7 files of `Text/`, **one new supposition, no other changed in its formula**. Build without a warning, audit and `leanchecker` pass; no axiom beyond Lean's three.
4. The suppositions stay true of the patched runtime, as far as reading and running can show.

SOURCE (read or run here, Linux, GCC, Lean 4.34.0) unless marked. The patch is PROPOSED and needs a reader who isn't me.

## 1. Does the patch apply?

`git apply --check A-FINAL.patch`: yes, nothing to mend. 15 files: 4 of the runtime, `choices.py` (its refusal goes away), 10 of tests. The emitter's code that prints isn't touched.

## 2. What changes in the text

| | before | after |
|---|---|---|
| the 18 kept texts | equal to the emitter's | equal, byte for byte |
| all 56 programs that had a text (18, two of `two.py`, 36 of edition 4's set with rules) | | the same `program.c`, byte for byte |
| programs where maybe no rule fits (6 in the set) | "may not match not supported yet" | a text |
| shape of such a text | | **as every other text with rules.** Only the array `heads_N` has no head of variables only. No new line, column or call. `CText.lean` reads it unchanged |
| runtime files of a bundle | | `a1.h`, `a1_rules.h`, `m1_records.c`, `m1_runtime.c` differ, all others are equal |

What an image does where no rule fits ([gap-runs.txt](rules/gap-runs.txt); `gap.c.txt`: main(x) = [1, f(x, 1)], f(zero, q) = q, f(succ(p), w) = f(p, w+1)):

| | |
|---|---|
| last but one line | `rule-selection`, `"selection":"unmatched"`, with `failure`: name of the definition and references of the arguments |
| last line | kind `public-projection`; `"failure":{"held":[],"payload":{"arguments":["option.1(1)",3],"definition":"f"}}`; neither `result` nor `stop` |
| exit | 0, nothing on the error output |
| C's way | `a1_match` gives -1, `goto stop`, clean-up, `a1_project`, M1_DONE: **the way of a refused event** |


| runs with the patched tree | result |
|---|---|
| edition 4's starts with rules that get an image, both observers, against the frozen exit and digest | 84 of 84 equal, 6 of them end in a failure |
| 16 programs without cover (jumps, a hand-over, open tuples, 4 of the set): allowances W 0 to 44, C 0 to 7, and a stop at each event in three places, beside LoomE4's own runner | 1,320 runs, **0 differ** in end, arguments, number of events, balance: 355 failures, 416 cuts, 507 stops, 42 values |
| each request for storage refused once, 3 programs | exit 3, or 0 with the whole record; never 0 with less |
| the file full in the middle of each line | 39 of 39: exit 3, a beginning of the record |
| address, undefined and leak checks, 200 runs | clean |

## 3. What the theorem needs

| file | lines changed (new/old) | what |
|---|---|---|
| Source.lean | 12/5 | `Doing.fits`: at least one rule, instead of one that fits all. `Ruling.free` goes. New check `numbered` in `laid`: the table gives each definition its own number by its name |
| Assumed.lean | 27/4 | `valuesFrom`, `unfit`, **the new `r_unmatched`**; words at `stop`, `Stopped`, `r_match`, `r_projectStop` |
| Rules.lean | 38/32 | `free_fits` goes; `found_first` has two ends; `valuesFrom_full`; the new case in `Doing.beside` |
| Right.lean | 10/6 | `Stood` knows the definition's number |
| Model.lean | 40/1 | the example machine says the failure; `r_unmatched` holds for it |
| Begins.lean | 3/3 | two paths into `laid`, a count in a comment |
| Ruled.lean, Audit, check.py, `gap` | about 200 | a third text with rules, and its checks |
| CText, Tree, Beside, Digest, Check, Real, the other texts | 0 | |

With the change of `fits` alone the build stops at one place: `Doing.beside` ([fits-alone.txt](rules/fits-alone.txt)), which asks `found_first` for a rule that fits. Right.lean and Model.lean, behind it, need the lines above.

**The new supposition, `r_unmatched`.** For a text by the layout, an offer that is taken, and a state to which the text's own lines have led, with no fault, no stop and no hand-over open: if row i is one of rules, all its parameters are full and no head of its array fits them, then `a1_match(r,&f,i)` gives a number below 0, and
- either a limit is met,
- or the run now has this end: the failure of the definition whose name stands in row i, with the values of the parameters in their order; balances and the list of paid events are as before; no fault, no limit, no `transport_stop`, no `resource`.

**No formula changes in `r_projectStop`.** It says already: whatever end is noted, the last line says it, `a1_project` gives true, or a limit is met. But its **meaning grows**: it now covers the failure's last line too. A reader must agree to that.

**Name and number.** The line says a name, `LoomE4.End.failed` has a number. `numberOf` is the place of the name among the names of the table, which is the N of `definition_N`. So `accepts` now refuses two definitions of one name; no document can have that.
`Right` keeps its words; its `outcome` may now be `.failed f args`. `Gap.right` is the theorem for `gap.c.txt`.

| check | result |
|---|---|
| `check.py` | build without a warning, audit, `leanchecker`: pass (5 minutes) |
| audit, new parts | failures of `gap` on the example machines: three inputs, 30 allowances, a stop at each event; three machines with a limit at the search don't end with exit 0 |
| `textcheck4` | 19 kept texts and the 16 above accepted; the example machine runs all as LoomE4 does |
| all small changes of `gap.c.txt` | 21,580 texts; the 179 still accepted differ in the digest only, which `belongs` asks for |
| planted faults, 8 new ones | 8 of 8 noticed ([faults.txt](rules/faults.txt)) |

## 4. The old theorem and the patched runtime

| | |
|---|---|
| texts accepted before | the emitter's 18 texts are the same bytes, so the old theorems stand; the new `accepts` takes them too |
| the 18 texts under both trees, 4,372 runs with other inputs, allowances and stops | exit, error output and all bytes equal |
| `a1_match` where a rule fits | the same C lines |
| `a1_project` for a value or a stop | the same bytes |
| `r_begin`, `taken` | one request more before `root`, only if a definition has no head of variables only; refused: exit 3, `root` doesn't start |
| `r_clean` after a failure | the parameters' cells are empty by then, and clean-up takes empty cells |
| `r_exit`, `r_done` | after `root` the arguments are given back; a fault there gives exit 2 and counts as a limit, as in `close_run` |
| first and event lines | `head_coverage` and `possible_effects` say more for programs without cover. The theorem doesn't look at them |

There are 27 suppositions of `Assumed` and 3 of `Starts`; none becomes false. With the patch: 28 and 3. INFERENCE: the new one is true of the unpatched runtime too, since that refuses such an image, and its search faults, which counts as a limit.

## Open
- The comment in Begins.lean said 26 properties where there are 27; the patch says 28.
- What the theorem doesn't say of a failure: `held`, the accesses, and the line of the search. An argument's text names its choice without the count (`option.1(1)`), as a result's does.
- NOT RUN: Windows and its compiler, the predecessor's tests (`a1_unmatched.py` and the others), the older planted faults of check.py on the new folder, edition 3's texts.
- INFERENCE: this patch may go in before the compiler's; only the patched emitter prints the new text `gap`.

Scripts: `emit.py` (texts), `gap.py`, `frozen.py`, `both.py` (18 texts, two trees), `beside.py` with `starts.py` (beside LoomE4), `hard.py` (storage, full file, sanitizers), `edit.py` (makes the Lean patch).

## Read by the author of this delivery

A subagent made this part. I read the change of `Source`, `Assumed`, `Rules`, `Right` and `Begins` line by line; `r_unmatched` says what the page says of a call that no rule fits, and no more than the proof uses. I carried it over to the weaker suppositions of [02](02-suppositions.md) and to the folder of [06](06-folder.md): [lean/no-rule.patch](lean/no-rule.patch) goes on top of the folder patch, and then there are 30 suppositions, 27 and 3. The numbers 28 and 3 above, and `rules/E4-text-no-rule.patch`, belong to the folder as text-theorem-six left it. Of the new patch the proof and the texts with rules were built; its audit, fingerprints and planted faults were NOT RUN again on the new folder, whose lists of texts must first learn of `gap`.

The card names the branch `claude/cloud-2026-12-23-second-reader`. It doesn't exist; `A-FINAL.patch` is on `claude/cloud-2026-12-24-second-reader`, at f120bd91.
