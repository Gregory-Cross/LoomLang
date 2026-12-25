# The text theorem with rules, read by a third

| Question | Verdict |
|---|---|
| **Does it hold?** | **Yes, with a small change.** No supposition was found false of the real runtime. The proofs of rules, begin and digest say what the report says ([03](03-proofs.md)) |
| Is there another like `r_hand`? | **None found**, by reading all 30 and some 38,000 runs in states that drawn programs don't reach. That is no proof ([02](02-suppositions.md)) |
| What changes? | Three suppositions said "equal" of a whole of which a part is read, a fourth "exactly one": weaker now. `r_done` wasn't needed: gone. **29 are left, not 30.** All proved again |
| Was anything false? | **One explanation, and through it the public sentence:** the balance at the end isn't in the last line. Its member `available` gives the balance behind the *selected* payment. One must read `settled` in the line of each payment |
| Rules that may match nothing? | **Done, on top:** the compiler patch A-FINAL applies to today's main, changes none of the 18 texts, and the theorem reaches the new texts with one supposition more ([05](05-no-rule.md)) |
| The folder for main? | **Ready as a patch**, adds one folder, touches no other file. Theorem and four texts from nothing: under 3 minutes, 2.9 GB. All 18 texts: 5.5 GB instead of 12.3 ([06](06-folder.md)) |
| Does it meet file-to-program? | **For one document without a gap, proved here.** For every document in one premise that nothing computes yet ([07](07-join.md)) |

## The sentence, as it may stand

> Loom compiles a program to a C text. If our checking program says yes to that text, and a run of it with edition 4's runtime ends with exit code 0 and a last line of the kind `public-projection`, then the run made the payments that the language prescribes, one after another, and ended as it prescribes. This is proved in Lean, for programs that the language admits, from 29 stated assumptions about the C compiler and the runtime. The assumptions are tested, not proved. One of them is that each single payment is computed correctly.

What a visitor must believe, on one screen: [04](04-sentence.md). **It may stand once somebody has read the changed suppositions** (`c_run`, `c_follow`, `r_receive`, `s_report`): until then the sentence of text-theorem-six with 30, and with "the balance after each payment" for "the balances".

## The patches

| | |
|---|---|
| [folder/E4-text-main.patch](folder/E4-text-main.patch) | on main e2c7b8b8; the weaker suppositions, README, THEOREMS and the new check are in it |
| [lean/no-rule.patch](lean/no-rule.patch) | on top, with or without the compiler's patch |
| [lean/FromFile.lean](lean/FromFile.lean) | on top, once file-to-program's patch 20 is in |
| [folder/link-in-README.patch](folder/link-in-README.patch) | one sentence in the main README; may be left out |

## Open

1. **For the owner:** may the folder patch go in? Edition 4 was frozen meanwhile (main 24500252, which adds only `FREEZE.md`); both patches of [folder/](folder) apply there too, and the 18 texts are still the compiler's. My lean: yes, after one reader of `checks/Judge.lean`, `check.py`, `fingerprints.py` and the two pages. No byte of `compiler/m2/editions/E4` changes.
2. **Nobody but me and my two subagents has read** the changes here. The proof for rules that match nothing and the folder were made by subagents; I read the statements and proofs of the first, and the pages and check scripts of the second, not its `faults.py`.
3. The checking program doesn't ask whether the language admits the program. I made a text that it accepts for a document that the language refuses. No theorem is hurt, since they say it in a premise.
4. Its reader of documents isn't tied to the proved one. The cheap way: compare the two programs and refuse, 20 lines.
5. An image compares a digest that it is given and computes none. A Python program makes the start.
6. `compiler/m2/machine/LAYOUT.md`, from which the Lean text took its layout, isn't in the repository.
7. The new check of proofs isn't on main, nor its series. The folder has its own copies of three files; when the series comes, they should be shared.
8. **NOT RUN:** Windows, macOS, the pinned compiler, development mode; 52 of the 71 planted faults on the final folder (19 of 19 run were noticed); `--texts --fresh` in one go; audit, fingerprints and faults of `no-rule.patch` on the final folder; that each supposition is independent of the others (argued in 02, not proved).

## In numbers

| | |
|---|---|
| Random programs beside the Lean evaluator | 20,082 runs, 0 different |
| Plans with an allowance just short; odd programs and starts | 1,540 runs, 0 different where the text is accepted |
| The whole state after each call | 1,105 runs, 223,421 checks, 0 violations |
| Refused requests for storage | 14,986 runs, never exit 0 with another record |
| Sanitizers, gcc -O3, clang -O2 | 27 programs each, no report, the same bytes |
| Planted faults | runtime 12 of 12 (one only after I had added two programs); suppositions and join 9 of 9; one of my own in the folder's check: noticed |
| The folder patch, applied to a fresh clone and checked by me | no warning, 2,805 proofs through the kernel again, 0 fingerprints moved ([log](folder/logs/again.txt)) |

| Task | File |
|---|---|
| 1 | [01-blind.md](01-blind.md), pushed before I opened the Lean files. Not wholly blind: I had read the last reports |
| 2 to 7 | 02 to 07; trials in [trial/](trial/README.md), Lean in [lean/](lean/README.md) |

Written 2026-12-25T02:42:03Z. SOURCE, run or read here on Linux with Lean 4.34.0, unless marked. PROPOSED only, nothing for main. elan could not ask its server here, so Lean came from its release on GitHub (zip, sha256 5f14e0f3...35adb4).

Lessons: ask of every supposition not only "is it true" but "does the proof still go through if I weaken it"; that takes seconds, needs no trial, and found in an hour what 2.5 million checks can't show, that a supposition isn't needed at all (lean/weak.py). And read the comment beside a formula against one real record: the formula was right, the words were not (02, point 3).
New ideas: PROPOSED · let `textcheck4` ask `admitted` and `screened`, and compare its program with the proved reader's (reference/lean/E4-text) · name the last line's `available` in the page on records, since it looks like the balance at the end (docs/start/RECORD.md) · keep `joint.py`, real images beside the Lean evaluator, as a test for each change of the runtime (compiler/m2/development) · run every Lean check one file after another: a quarter of the memory for little more time (reference/lean/*/checks) · next proof: `a1_nat.c` and `a4_nat.c`, to take the arithmetic out of `r_step`
