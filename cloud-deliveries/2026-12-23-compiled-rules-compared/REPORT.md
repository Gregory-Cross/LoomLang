# Compiled programs with rules, compared with the reference evaluator

Commit under test: ab2a4884. The comparison was made by an agent that built neither side. It is evidence for a review and grants no acceptance.

## Differences found

**SOURCE. No program with rules that ran gave a wrong record.** All differences below are about which programs or documents are taken. In edition 3 the compiled program refuses something that is right (F1, F2). In edition 1 it runs something that is faulty (D1 to D6).

| | What happens | Smallest program | Cause (under `compiler/m2`) | Repair, PROPOSED |
|---|---|---|---|---|
| F1 | A definition without parameters that has an analysis with an arm: the whole program ends with exit 2, `Admission shape`. The evaluator runs it. Nothing can call such a definition, but the edition allows it. It happens with rules and without | first two starts of `standing/a1_compared_repaired.json`, 3 lines of output | `runtime/a1_analysis.h:179` refuses an arm's variable in cell 0. Without parameters, cell 0 is the right one | `patches/F1-arm-in-cell-0.patch` |
| F2 | A case in the pool with the number 2^64 - 1 ends with exit 3, `a case number beyond a machine word`. It does fit, and a body or a head may use the same number | third start of the same file | `runtime/a1_runtime.c:475`: `clamped` gives this number also for every larger one | `patches/F2-largest-case-number.patch` |
| D1 | Edition 1: a string with an escape is taken | `edition1/smallest/1-*.json` | `machine/a1_emit.py:116` returns early for edition 1. `integration/child.c:120` lets the image take escapes | all six in `patches/E1-six-more-refusals.patch` |
| D2 | Edition 1: `-0` is taken as 0 | `2-minus-zero.json` | `machine/a1_emit.py:116`. The image itself refuses it | |
| D3 | Edition 1: an unknown member in the program or in a definition is taken | `3-*.json` | `machine/calls.py:147-157` checks it for edition 2 only. `read()` in `a1_emit.py` never does | |
| D4 | Edition 1: `"parameters":"p"` is taken as a list | `4-*.json` | `machine/a1_emit.py:189` | |
| D5 | Edition 1: a `fixture_key` that belongs to another start, or names no edition, is taken | `5-*.json` | `integration/child.c:549` reads it and nothing checks it | |
| D6 | Edition 1: a reading with a definition that has not one parameter gives a report. The evaluator refuses | `6-*.json` | `machine/calls.py:430`, `runtime/a1_runtime.c:1807` | |

One smaller find in the tests, T1 (SOURCE): `lines` in `development/a1_case.py:43` uses `splitlines()` on text. That also splits at U+2028, which a name may contain, and then the test stops with an error. PROPOSED: `text.split("\n")`; the same call stands in other tests.

**What the repairs were tried with (SOURCE).** The three patches apply together. With F1 and F2, all 123 programs that differed agree. The project's own tests pass on Linux: `a1_analysis.py` whole, `e3_offer.py` whole, `a1_rules.py` with its 447 starts and the first half of its twins. With all three, the 1,816 recorded streams of editions 1 and 2 that agree without them still agree. All 97 edition 1 differences go away.

## Still open

- The patches need an independent review. Nothing ran on Windows or with the pinned compiler. The assembly checks are NOT RUN.
- With the edition 1 patch, `development/runtime_finds.py` and `development/a1_release.c` need a proper `fixture_key` in the documents they write (INFERENCE, by reading; NOT RUN).
- After that patch, an image can still give a report for a hand-made offer if a definition that nothing calls has two parameters. The image doesn't know that number. The compiler refuses the document.
- For the owner: `a definition by rules that may not match` is also said where no call can fail, for example for a definition that nothing calls. The evaluator runs both examples that were tried. The refusal is loud and meant so (commit 49c09ddd), but its words promise a little too much. PROPOSED: "a definition by rules without a head of variables only".
- For the owner: edition 1 programs may have only plain names (letters, digits, `_`, `-`). The evaluator also runs others, such as `é`. The edition's page doesn't say so.
- For 41 of the faulty documents of edition 1 the compiler stops with a Python error instead of a clear refusal. No program comes out.
- The profiles b4-pair, b8-pair and b11-pair: NOT RUN.

## What was compared

| Part | Amount | Result |
|---|---|---|
| The Linux evaluator against the 13 bound suites | 904 runs | all equal |
| The rig against the 447 starts of `a1_rules.json` | evaluator and both build modes | all SHA-256 equal |
| Drawn programs with rules | 3,600, both observers, both modes, whole records | 123 differ: 79 are F1, 44 are F2 |
| Drawn again where something was rare | 300 with wide case numbers, 300 with little grant | 0 differ |
| Planned stops and grants one short | 300 programs, 33,050 cases, 132,200 compiled runs | 0 differ, and every case really stopped |
| Edges by hand (`results/edges.txt`) | 25 programs | 1 stops at the limit of 64 frames, as the edition says |
| Changed programs of edition 3 (refusals) | 3,600 | 43 are F1, 2 reach the limit of frames |
| Faulty documents of edition 1 | 1,000, and 100 healthy ones | 97 differ (D1 to D6), healthy ones equal |
| Other optimization (`-O0`, `-O2`, `-O3`) | 250 programs, of which the compiler refuses 8 | 0 differ |

The largest number of frames in the 3,600 programs was 46, so the limit of 64 played no part there. A stop at that limit is never counted as agreement.

**What really happened** in the 3,600 programs (`results/campaign.txt`; for each program `campaign-main.jsonl.gz`): 21,165 searches and 72,226 heads tried. 12,008 times a later head would have fitted, too. There were 6,278 jumps in 954 programs; 339 of them went to an earlier rule than the one before. Heads failed 46,093 times at depth 0 and 67 times at depth 4 or below. 124 variables lay inside a none that no event paid for. A separate matcher in `tools/facts.py`, written for this work, found the same first rule as the evaluator every time.

**Refusals in edition 3.** Whenever the evaluator refused a changed document, the compiler or the image did, too. No program was taken that shouldn't be. Two kinds of refusal need a remark: F2, and the words about rules that may not match.

## Planted faults

SOURCE. 24 faults of logic were planted (`tools/planted.py`). **21 were seen by the comparison. The other three (15, 17, 19) never reached it: the compiler's own checks refused them.** The first 150 programs were silent on three others, and that told what to draw next:

| Silent at first | Drawn next | Then seen by |
|---|---|---|
| 14, dead rules count as live | rules after the head of variables, with a body that would be refused | 11 of 100 |
| 16, only the first place is asked whether rules may fail | definitions that fail in the second argument | 8 of 100 |
| 20, wide numbers compared as doubles | case numbers close together near 2^53, 2^63 and 2^64 | 9 of 100 |

In edition 1, 21 of 22 planted faults were noticed. The last one takes away a check that a newer check behind it repeats.

## The fifty standing programs

`standing/a1_compared.py` and `a1_compared.json` have the form of `a1_rules.py`. The project's own runner, `a1_analysis.main`, runs them. SOURCE, on Linux: 200 runs, 19 planted faults in the C text and 50 counts of frames and jumps, 0 failures, 45 seconds. The start for fault 16 has no image, so it can't stand in this table. The three starts for F1 and F2 wait behind `REPAIRED = False`; with the repairs they pass, without them all 12 runs fail.

## What was changed for Linux

- Evaluator: Ubuntu's OCaml 4.14 lacks `List.find_index` and `List.filter_mapi`, so a small module gives them. The sources have the locked hashes.
- Compiled programs: the C text is unchanged. `shim/` stands in for `<windows.h>` and `<io.h>`; its two headers are from the branch `claude/cloud-2026-12-22-runtime-under-sanitizers`. gcc 13.3 with `-O1`. No sanitizers and no memory faults.
- The project's tests run through `tools/on_linux.py`, which replaces the pinned compiler and the start of a child process from outside.

## The worries of WORRIES.md

SOURCE. W34 came true in part (F1), and W28 at one number (F2). W26 and W27 concern the refusal named above. W37 holds as the edition states it: only the limit of frames. The rest were looked for and not found. Least evidence, INFERENCE from the counts: W16 deep inside a bare none (51 programs), W07 at depth 4 and below (25 programs), W12 for C words and odd marks (one theme, 150 programs, and a quarter of the others in part).

## Run it again

`export LOOM_WORK=<scratch folder>`, then in `tools/`: `build_evaluator.py $LOOM_WORK/ev`, `check_evaluator.py $LOOM_WORK/ev/evaluator`, `check_rig.py`, `campaign.py OUT.jsonl 0 3600`, `stops.py OUT.jsonl STOPS.jsonl 300`, `mutants.py OUT2.jsonl 0 3600`, `edges.py`, `on_linux.py ../standing/a1_compared.py NEW_FOLDER`. `LOOM_M2` names a repaired copy of `compiler/m2`; its neighbour `compiler/m1` must be there for the project's own tests. Edition 1 has its own `NOTES.md`.

Lessons: a silent planted fault is the best guide to the next draw; three of 24 stayed silent on 150 varied programs, and three small extra draws showed them (`results/planted-second-set.txt`).

New ideas: PROPOSED: run the project's own development tests on Linux in public continuous integration by way of `tools/on_linux.py`; give every edition the same reader checks in `a1_emit.start`, since D1 to D3 are checks that later editions already have; let the image carry each definition's number of parameters, which would settle F1 and the open rest of D6 at once.
