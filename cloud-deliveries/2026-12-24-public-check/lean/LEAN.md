# The Lean text of edition 4, checked from outside

Subject: commit e2c7b8b8788e181c22b5c64bac4867cfd2c03094, a fresh clone from GitHub, 2026-12-25 UTC, Linux x86-64, 4 processors, 16 GB.
`$S` in the logs is the scratch folder of this run. Logs are in `logs/`; `logs/SUMMARY.tsv` has command, exit code, wall time and clock time of each run.

## Verdict

- SOURCE · All nine checks of `reference/lean/E4/README.md` pass, and all 66 planted faults are noticed (control passes, the one growth is told).
- SOURCE · No difference found between a Lean definition (price, bounds, construction, digit ranges, names, division schedule) and the page of edition 4 beyond those that OPERATIONS.md declares.
- SOURCE · The only axioms are propext, Classical.choice and Quot.sound.
- Five places in the prose are stale, or say more than the theorem behind them (section 4). None changes a price or a result.
- This is evidence from one machine and no acceptance.

## 1. Installation

- SOURCE · `elan.lean-lang.org` and `release.lean-lang.org` answered 403 here: this session's network rules, not the repository. elan came from its GitHub release. The pinned toolchain `leanprover/lean4:v4.34.0` came from the GitHub release `lean-4.34.0-linux.zip` of leanprover/lean4 (SHA-256 5f14e0f3762058a529b1598f4355e6787c5f155be1bcce72ae288b9c35e3adb4, computed here and compared with nothing) and was put in place by `elan toolchain link`. `lean --version` says 4.34.0, commit 293d5d0c0c3f3dded4688b3ccd6a33939ac5102b.
- So elan's own download of the toolchain is NOT RUN to its end.

## 2. The checks of the README, in its order

| No. | Command | Exit | Time | Printed | README expects | Met |
|---|---|---|---|---|---|---|
| – | `lake build` | 0 | 170.3 s | Build completed successfully (90 jobs) | builds both folders and e4run | yes |
| 1 | `quotes.py` | 0 | 0.1 s | 69 found in 4 pages, 0 faults | each quoted sentence stands in its page | yes |
| 2 | `pins.py` | 0 | 0.1 s | the 4 files are the pinned ones, the page of edition 3 the one they name | the page is the one read against | yes |
| 3 | `build.py` | 0 | 64.6 s | 2386 theorems, none beyond the three axioms; 7 programs; kernel again: 46 files passed; at most 1911 MB | no warning, no sorry, no further axiom, proofs checked again | yes |
| 4 | `compare.py` | 0 | 0.6 s | 132 documents, 360 events, 0 with a difference; 28 of 28 | 132 documents have their old answers | yes |
| 5 | `later.py` | 0 | 0.3 s | 305 documents, 0 differences; 203 events with digits; 53 of 53 rows and stops | 305 documents, digits included | yes |
| 6 | `edition3.py` | 0 | 0.0 s | 54 files, 43 read here, all pinned; names Pell.lean as new and 4 changed files not read here | borrowed files unchanged, new ones named | yes |
| 7 | `lake env lean checks/Statements.lean` | 0 | 1.4 s | statements: 740, the pinned ones | every theorem says what it said | yes |
| – | `lake build @loomE3/LoomE3` | 0 | 15.3 s | Build completed successfully (37 jobs) | – | yes |
| 8 | `lake env lean checks/Beside.lean` | 0 | 1.8 s | 536 theorems of edition 3: 484 same, 22 other, 30 without a counterpart (all `Pell`) | same, other words, or not at all | yes |
| 9 | `testset.py` | 0 | 12.0 s | 895 documents, all same (cut 252, failure 3, interruption 176, refused 182, report 30, return 252) | 895 beside the frozen records | yes |
| – | `faults.py` | 0 | 1109.7 s (four parts) | 66 of 66 noticed, control and "told" pass | each fault noticed by its check | yes, run in four parts |

- SOURCE · `faults.py` as the README gives it was started and **stopped by me** after about 17 minutes, with 9 of its 68 cases printed, all ok (`logs/10a…`). Another run of mine was loading the machine then. It was not run to its end in that form.
- SOURCE · Then the same unchanged script ran as four processes, each under `taskset` on its own processor and with a quarter of the titles as arguments. Every case ran: 16 + 16 + 17 + 17 = 66 faults noticed, exit 0 four times (`logs/10b…`; 1109.7 s in all).
- SOURCE · The reason for the slowness: `../E3/checks/build.py` pins every process to the lowest allowed processor (`sched_setaffinity(0, {min(...)})`). `faults.py` starts four cases at once and most call `build.py`, so on Linux all of these share one processor.
- SOURCE · Without the page (`--pages` an empty folder) checks 1, 2, 9 and `faults.py` say so and exit 1, as the README promises. `lake exe whole LoomE4/Names/Memory.lean` works.
- SOURCE · With the reference evaluator, built from this commit with OCaml 4.14.1 elsewhere in this session: `later.py --evaluator` 305 documents, 0 differences; `compare.py --evaluator` 132 documents, 0 differences.
- NOT RUN: Windows, macOS, `build.py --fresh`, `later.py --write`, `edition3.py --write`, the checks of `../E3` by themselves.

## 3. Beyond the README

**Words that could hollow a theorem.** SOURCE · Search of all `.lean` files of E3 and E4, then an own audit (`logs/own-Mine.lean`, `logs/20b…`).
- No `sorry`, `axiom`, `native_decide`, `implemented_by`, `extern` or written `opaque`.
- `unsafe` stands once: `main` of the printing tool `Whole.lean`.
- `partial` stands in the reader of documents (`Decode`), in the programs `E4run` and E3 `Main`, in `borrow` and in two comparison tools. From 39 main theorems, types and proofs, 6115 constants are reached; none of Loom's own is opaque, partial, unsafe or replaced. Only `Decode.documentOfBytes_ok` speaks of partial functions, and it says only that bytes are read as UTF-8. The README lists the reader as not proved.
- `@[csimp] nstep_eq_lazy` replaces a step in compiled code only, and it is a proved equality.

**Definitions against the page.** SOURCE · I read Price, Steps, Digits, LongDivision, LongProduct, Rules, Refused and Names/Run against tables E4-a to E4-c and DIVISION-PRICE.md. I also wrote table E4-b a second time in Python from the page (`logs/own-grid.py`) and compared it with Lean's values for all x, y below 70 and the seven operations: row, work, construction, least and greatest of S, value (not for `shl`), digit ranges. With the lengths of 36 division schedules that is 34336 lines, 0 differences. Rows of a wrong kind were only read.
- Names: quotient m+1, remainder m+2, tuple m+3; ⟨0, x⟩ takes one number, its 0 is the standing zero, x keeps its name. As E4-c.
- Division schedule: load, rounds, remainder, emission as in section 1 of DIVISION-PRICE.md, and its length is N = KB+2K+3B+1.
- Declared differences, confirmed: a certified left shift has a written price here; the set {1, m} of `mul` appears as its two ends; no incomplete run is modelled.

**Digests.** SOURCE · `sha256sum` of the tree equals `checks/pins.json` for all four files, and the page's own table for MEMBERS, DIVISION, descriptor and E3:

| File | SHA-256 |
|---|---|
| E4/EDITION.md | f7514f6f3b91c88a05c4272e160fa9e4676fe785ad1bd18631bfe9a24766274d |
| E4/MEMBERS.md | 2c9dc07434fed3eef837f999719e2cc0a856a87ee6a36f8d074f9cba4a61f41c |
| E4/DIVISION-PRICE.md | b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46 |
| E4/descriptor.json | f710a34be9c0699142fc6ef76c5bbe5489d4e0761cda597ba5ef549be6b6fc59 |
| E3/EDITION.md | 08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc |

`reference/ocaml/PROGRAM-INPUT.md` is now b8729ae8…, not the 628b74ef… of the page's table. The page says this may happen and gives a Git object; `git show c1f40aeb…` gives exactly 628b74ef…. The program.ml that `later.py` names (9c683884…) is the one in the tree.

**Faults of my own** (`logs/own-ownfaults.py`, `logs/30…`). SOURCE · 9 planted, each noticed by at least one check; the control passed.

| Fault | lake build | later (305) | testset (895) |
|---|---|---|---|
| product: working space 7p for 8p | fails, LongProduct:390 | 51 differ | 58 differ |
| right shift: 3p for 4p | fails, Halves:45 | 58 differ | 57 differ |
| far right shift: 2 steps for 1 | fails, Checks4:45 | 20 differ | 23 differ |
| **left shift: p from R+3 for R+2** | **passes, build.py too** | **0 differ** | 6 differ |
| zero divisor: work 1 less | fails, Checks4:54 | 43 differ | 21 differ |
| `or`: room min(a,b) | fails, Width:459 | not built | not built |
| `sorry` in Steps | warns; build.py fails | 0 | 0 |
| an added axiom, used | passes; build.py fails | 0 | 0 |
| one character of DIVISION-PRICE.md | pins.py fails; quotes.py passes | – | – |

INFERENCE · The fourth shows that p in the price of `shl.natural` is guarded by the test set alone: no theorem and none of the 305 documents fixes it.

## 4. Where the text is stale or says more than is proved

1. SOURCE · README: "for 1001 programs with inputs and allowances". The three comparisons it lists have 132 + 305 + 895 = 1332 documents, all distinct. 1043 of them reach a run (56 + 304 + 683). I could not derive 1001; the number did not change when the test set grew from 843 to 895.
2. SOURCE · THEOREMS.md, section 6: "Edition 3 has 506 statements with proofs". Check 8 counts 536 since `Pell.lean` came. 484 and 22 still hold, and `beside.txt` has 506 lines.
3. SOURCE · README, "a run ends in one of these ways" (four), and THEOREMS.md, "All statements hold for all programs". Lean's `End` has a fifth, `malformed`, for a program that the edition refuses beforehand. A program that reads an unbound variable, with allowance (5, 5), ends so (`logs/23…`). `run_exactly_one` is true of it, but with that fifth end. The four are exhaustive only with the hypotheses of `admitted_never_malformed`. Edition 3's pages say this; none of edition 4's three does.
4. INFERENCE · README: for `and`, `or`, `xor` the listed steps "do the job", and OPERATIONS.md: "what it reads and writes gives the result". `bitwise_steps_enough` takes the finished result n, lists places of n, and puts n's own digits together again. No step reads a digit of x or y or computes one from them, as the machines for division and product do. What is proved is the count R+1 and that the places cover the result.
5. SOURCE · THEOREMS.md 25 supposes only that given values "have different names if they differ". `one_name_one_value` needs `Good`: also one name for each content, and literals, input, empty tuple and none installed with their parts. The README states the sentence with no condition. The page demands this of every document, so nothing is wrong for a document that is let in.

Smaller: README, "The record then shows between which bounds its construction would have been". On the page only sized rows write bounds (`width_evidence`); a paired row (`divmod.zero`, `divmod.short`, `shl.zero`) shows the exact pair, and a certified shift writes its ends as powers.

## 5. Where the instructions leave a visitor alone

- No link or command for elan, and no word on what to do if Lean's release host can't be reached.
- No times and no memory: the first build took about 3 minutes, one audit needs 1.9 GB, and `faults.py` far longer than all the rest together, four audits at once.
- Nothing says what a pass looks like. Check 6 prints "changed, not read here" and check 8 lists 30 theorems "without a counterpart"; both pass. Only the paragraph after the list explains it.

## 6. PROPOSED

- Replace 1001 by a number that a script prints, or by "1332 documents, 1043 of them runs"; give 506 its date or say 536.
- Name the fifth end in README and THEOREMS.md, or say "every program that the edition lets in".
- Say of the bitwise steps "the places are enough", or give them a machine as for the product.
- Add one document to `later.jsonl` in which bits(2(R+2)) differs from bits(2(R+3)), for example a left shift at the last unit of work, or a theorem on the exact work of `shl.natural`.
- Give each parallel case of `faults.py` a processor of its own.
- Add expected last lines, times and memory to the README's list.
