# The five operations in Lean: review

SOURCE = seen in a file or a run here, INFERENCE = argued, PROPOSED = my choice. "The author" wrote `extension/EXTENSION.patch`. I wrote no part of it. My corrections are `1-CORRECTIONS.patch`; nobody has read them.

**Verdict: PASS WITH NITS.** No definition, price or theorem of the extension is wrong. Its claim about edition 3 is true, and with the corrections it is also said in full. One fault lies in the program `e3run`, not in the text: it crashed on some left shifts.

## 1 · "Exactly as before"

[BEFORE.md](BEFORE.md) was written and pushed before I opened the extension. Its twelve demands, beside the theorems:

| Demand | Found | Now |
|---|---|---|
| A1 step for step, from any state | `step_up`, `nstep_up`: yes, for every state | same |
| A2 both directions, A3 every start, allowance and schedule | `same_runs`: "if and only if", no hypothesis | same |
| A4 refusals, A5 records, member by member | follow from A1; site, visit, rows, axis, bounds, balances, operands go through unchanged | same |
| A6 names | `same_record`: for today's rule only | also for every other rule, so for `--earlier` (`same_record_any_rule`) |
| **A7 the map forgets nothing** | **not said.** If two rows went to one, `same_runs` could still hold and hide it | proved: `Program.up_inj`, `Outcome.up_inj`, `NOutcome.up_inj`; `same_run` has no "there is" any more |
| A8 the map says what it seems to say | read, constructor by constructor: yes | `Row.up_place`, `PrimOp.up_place` pin the order too |
| **A9 before entry** | `same_entry`: yes, but not whether the document's names are in order, which `e3run` prints and `one_name_one_value` assumes | `same_literals`, `same_names_in_order` |
| A10 reader and printing | only compared, and EXTENSION.md didn't say so | said; 3,132 documents, all that are not of the new profile, give the same bytes from the old and the new `e3run`, under both rules for names (`tools/old_and_new.py`) |
| A11 the copy is the old text | yes, see below | a check that runs by itself |
| A12 what is new is only new | `up_onto`: yes. **One old behaviour did change:** a document of the profile `a4-pair` was refused and is now read | said; all programs with a later operation are still refused under both old profiles, now tested |

**Is the map honest?** Yes. INFERENCE: with A1 and A7 together no difference can hide in a run.

**The frozen copy.**
- SOURCE: it is the real old text. I compared it with the build of main at 93fdc265 as terms of Lean's kernel, not as text (`tools/Frozen.lean`): 1,021 constants copied, 253 shared, none different. Seen to fail with one changed price in the copy and one in a shared definition.
- **What notices a change:** Lean, if today's text or the copy changes alone. **If both change alike, nobody did.** `checks/edition3.py` could, but no list of checks named it, and it needed a folder with the old text, which is gone once the extension is installed. Now it needs no folder: it holds two digests, and takes the old text from Git where the clone has it.
- After an installation a slip found in edition 3 must be corrected twice, in today's text and in the copy.

## 2 · Prices and digits

A subagent wrote `tools/pagemodel.py` from the corrected page alone, without seeing Lean, OCaml or another model. I ran it beside both programs (`tools/prices.py`), one event a document, with an ample grant, one unit short of each kind, and a random one.

| | Documents | Differences |
|---|---:|---:|
| evaluator, all seven operations: price, value, refusal, R, p, T, γ, and 6,847 lists of digit ranges | 10,384 | 0 |
| `e3run`, the five operations: price, value, refusal, bounds | 5,660 | 0 |

- With two planted faults in the model the tool reports 616 differences.
- **The digits read are not in the Lean text,** neither before nor now: the record is left out (CHOICES.md, 16). So page and evaluator agree on them, and the theorems say nothing of them.
- **R+1** is one line, `bitSteps`, as the author says. The page and the evaluator have R+1 too. The owner hasn't decided.

## 3 · The lines that the author names

| Lines | Verdict |
|---|---|
| `Edition3/Same.lean`, `Entry.lean`, `Record.lean`: maps and four theorems | right; what was missing stands in part 1 |
| quotes in `Price.lean` | right, against the page and by part 2 |
| `nstepLazy` in `Names/Run.lean` | **the step is right, the purpose half met.** It spares the result of a shift refused for work. One refused for construction, or stopped under its hold, still wrote its result first: `1 shl 2^40` with much work and little construction ended `e3run`, and with it the answers to all later documents of the file. The evaluator answers at once. Mended, and proved equal to the plain step as before |
| `checks/edition3.py` and `CHANGES` | right; all five changes are only names. When it runs: part 1 |

**Ten faults of mine** (`tools/ten.py`), proofs mended where one was touched: **5 were noticed by the extension's own checks, all 10 are now.** Not noticed were: an alike change in copy and text; `a4-pair` without analyses and rules; `a3a-pair` taking the later operations; `mul` read as a left shift; and the crash above, which was there. For each there is a check now. Two earlier drafts of the first fault were noticed by the author's examples and by check 4, so what these see is well guarded.
The folder's own faults: 55 of 55 after the corrections.

## 4 · Build and comparison

- Lean 4.34.0, from nothing: no warning, 1,883 theorems on Lean's three axioms at most, no `sorry`, no `native_decide`, the kernel again on 35 files. With the corrections: 1,948. `csimp` puts `nstepLazy` in the place of the plain step in the running program; that rests on a proved equality.
- **Drawn programs** (`tools/drawn.py`, my own generator, with loops, rules, lets and shared operands). Each program is run once in full and then stopped where its own events say: one unit of work short, one of construction short, at the exact price, by a schedule, at random.

| Operations | Programs | Runs | Differences |
|---|---:|---:|---:|
| the five | 1,300 | 7,800 | 0 |
| with the product | 600 | 3,600 | 0 |
| all seven | 1,200 | 7,200 | 0 |

With planted faults it reports 180 of 600 runs.

## 5 · In the folder of edition 3, or beside it?

**Beside it (PROPOSED):** a folder `reference/lean/E4`, made as a copy when edition 3 is frozen. Until then the patches wait.

- **It is nearly decided.** SOURCE, DECISIONS.md on main at 9703460: the Lean version of edition 3 "stands in `reference/lean/E3`". The extension turns that folder into the text of another language and leaves edition 3 as a copy without comments and without the pages' sentences.
- **More is coming.** The register also has a limit on what is alive at one time, a third allowance, for the edition after edition 3. That changes the state of a run, not only a table. In one folder the text of a frozen edition would be rebuilt around it.
- **The old text stays the old text.** `edition3.py` can then compare the copy with the real folder next door, and a change of either is seen.

**The price.** A second text of 10,700 lines, of which about 7,700 are the same. I tried it: with the library renamed it builds at once, in 35 seconds on four processors, and answers the documents of check 5. Check 3 runs twice. A slip in a shared part is mended twice, but a frozen text has few. Three names in `edition3.py` must follow the new library name (NOT RUN).

**The best argument against:** one text with a proof that the old one lives in it says more than two texts side by side. In a copy each better proof has to be carried over by hand, and the two drift apart in what isn't compared. That argument wins if edition 3 is not frozen soon, since then both texts move.

## 6 · Corrections

`1-CORRECTIONS.patch`, on top of `EXTENSION.patch`, which goes onto main as it is (`ALL.patch` is installed there, the very same tree). It has: the theorems of part 1 (`Same.lean`, `Record.lean`), the mended `nstepLazy`, `edition3.py` as check 6, three more documents and three questions on profiles in check 5, seven planted faults, and the words that were missing in EXTENSION.md, README.md and THEOREMS.md. It changes no definition of a price, a run or a name.

## 7 · Product and division

What the theorems should say was written first: [DIVISION.md](DIVISION.md). They say it now, word for word in substance.

| Matter | Theorem |
|---|---|
| product: the bounds of a refusal are true, and both occur | `mul_range`, `mul_attained` |
| division: x = y·q + r; for y > 0, r < y and no other pair; for y = 0, q = 0 and r = x | `divmod_right` |
| its construction is 3 and the two widths, within the bounds | `divmod_cons`, `divmod_range` |
| the counter is 1 plus the number of values formed | `counter_counts` |
| the k-th value formed is value k, inside a division too | `kth_value_formed` |
| every event pays as construction exactly the costs of what it forms (stronger than planned) | `construction_is_cost` |
| for edition 3 the old sentence, without a condition | `Edition3.kth_forming_event` |
| Euclid by division, for all pairs, exact price | `Euclid.solves` |

- `one_name_one_value`, `held_cost_paid`, `core_decides`, `dead_stays_dead` and `two_ways_one_run` stand word for word, as planned. Of the 415 statements on main 394 do.
- **One choice (PROPOSED):** a program that divides counts the standing zero among its literals, and the reader installs it. So `Good` needs no new condition.
- **"Right for all numbers"** speaks of the value. In Lean the value is defined as x·y, x / y and x % y. No digit schedule is modelled, so nothing is proved of the steps that the price counts.
- **Beside dot/0457.** I read its report after my text was finished. It reached the same rule, a list of the values formed by each event, in a module beside the text and without the theorems on whole runs. No contradiction.
- Checks: 2,032 theorems, 36 files, 305 stored documents, 64 of 64 planted faults.
- `checks/faults.py` stops with an error in the state after patch 2 alone (one fault still names the older line); patch 3 mends it.

Written 2026-12-23 19:31 UTC.
