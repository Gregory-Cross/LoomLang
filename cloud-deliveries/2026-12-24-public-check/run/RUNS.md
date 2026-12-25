# Runs of a visitor on Linux

SOURCE unless marked otherwise: every number is copied from an output. Written 2026-12-25 00:33 UTC.

**Subject**: commit `e2c7b8b8788e181c22b5c64bac4867cfd2c03094`, a fresh clone from GitHub (15 s), its files unchanged at the end (`git status --short` prints nothing).
**Machine**: Ubuntu 24.04.5, x86_64, 4 processors, 15 GB, Python 3.13.18. Another job ran beside mine, so the times are upper bounds.
**Words**: WORK is my scratch folder, WORK/visitor the clone, WORK/loom-linux the build. `$EV` is `WORK/loom-linux/evaluator {key} {observer} program-stdin {bytes}`.

## 1. Build

| Command | Exit | Result | Time |
|---|---|---|---|
| `apt-get update; apt-get install -y git python3 gcc ocaml` | 0 | OCaml 4.14.1 (Ubuntu package 4.14.1-1ubuntu1); 137 MB fetched, since git, Python and GCC were there already | 19.6 s |
| `python3 reference/ocaml/linux-quickstart.py ../loom-linux build` | 0 | regular image | 3.1 s |
| `... ../loom-linux run docs/start/first.json` | 0 | `Result: 7`, `36 work and 3 construction`, as the page says | 0.1 s |

No opam, bubblewrap, 32-bit library or network is needed after the clone. **NOT RUN:** OCaml 5.x. The package server of opam can't be reached from this machine. So of "4.14 or later" only 4.14.1 is tried.

## 2. Edition 4

"Renamed" is the option `--renamed` of `run.py`, described in `compiler/m2/editions/E4/tests/README.md`. Each document runs under `ordinary` and `linked-exact`, so half of the runs belong to each observer.

| Command | Exit | Selected / passed / failed | Time | Remark |
|---|---|---|---|---|
| `python3 -B run.py --check` | 0 | 895 documents, 509 small | 0.5s | whole |
| `python3 -B run.py --cmd "$EV"` | 0 | 1018 / 1018 / 0 | 2.0s | 509 + 509 runs |
| `python3 -B run.py --set large --jobs 4 --cmd "$EV"` | 0 | 1790 / 1790 / 0 | 2.4s | 895 + 895 runs |
| `python3 -B run.py --set large --jobs 4 --renamed --cmd "$EV"` | 0 | 1790 / 1790 / 0 | 3.8s | 888 of 895 documents get other names, the others have white space of their own |
| `python3 run_test.py` | 0 | 62 / 62 / 0 | 39.6s | a second run took 49.0s |
| `python3 -B compiler/m2/development/a4_texts.py --cmd "$EV"` | 0 | 128 / 128 / 0 | 1.1s | texts that are no JSON |
| `python3 -B run.py --set large --jobs 4 --cmd WORK/w/probe/evaluator {key} {observer} program-stdin {bytes}` | 0 | 1790 / 1790 / 0 | 31.4s | the probe image, see section 3 |

The small set was also run with Python 3.11 and 3.12: 1018 of 1018 match with each. **NOT RUN:** Python 3.8, the least version that the README names.

## 3. Editions 3, 2 and 1, and the evaluator's own tests

| Command | Exit | Selected / passed / failed | Time | Remark |
|---|---|---|---|---|
| `python3 -I -B run.py check` | 0 | 434 documents | 0.4s | whole, final seal |
| `python3 -I -B run.py evaluator WORK/loom-linux/evaluator 9100782e00667fea4664cd59ec805f34e37a42be920a3b8ff1f48738e51fe6e8` | 0 | 868 / 868 / 0 | 2.6s | 434 documents, both observers: `PASS` |
| `python3 -I -B run.py evaluator WORK/loom-linux/evaluator 9100782e00667fea4664cd59ec805f34e37a42be920a3b8ff1f48738e51fe6e8 renamed` | 0 | 868 / 868 / 0 | 2.6s | `PASS, renamed` |
| `python3 -I -B cases.py` | 0 | 168 / 168 / 0 | 82.6s | tests of the runner |
| `python3 -I -B sentences.py ../EDITION.md` | 0 | 716 sentences | 0.1s | 196 can't be tested, 520 tested |
| `python3 -I -B compiler/m2/editions/E3/tests/run.py compiled WORK/visitor be2a65e79293dfa763cdac829763c9b72019d810e83c61bc42aac6866ab2f315` | 3 | 434 documents: 421 agree, 0 differ, 13 NOT RUN by the tool itself | 11.2s | compiled programs, built with the GCC of Ubuntu. Exit 3 is `NOT A PASS`: 12 need rules that may end without a match, 1 more than 64 open calls |
| `python3 -B probe.py WORK/visitor WORK/w/probe` | 0 |  | 4.2s | my script: `run.py` stages the probe sources, compiled as the quickstart does. No page describes this |
| `python3 -I -B run.py evaluator WORK/w/probe/evaluator 4d9be1a15abd005b7728fc6c2ebd976321310c389593eefe77faec47570bfb2c --probe` | 0 | 868 / 868 / 0 | 8.9s | `PASS, probe` |
| `python3 -I -B run.py evaluator WORK/w/probe/evaluator 4d9be1a15abd005b7728fc6c2ebd976321310c389593eefe77faec47570bfb2c --probe renamed` | 0 | 868 / 868 / 0 | 9.2s | `PASS, probe, renamed` |
| `python3 reference/ocaml/linux-quickstart.py ../loom-linux suites` | 0 | 936 / 936 / 0 | 3.9s | 13 sets, all `PASS`; 10 runs must be refused and are |
| `python3 -I -B reference/ocaml/tests/kept.py WORK/loom-linux/evaluator` | 0 | 42 programs, PASS | 15.7s |  |
| `python3 -B run.py -- ../../../loom-linux/evaluator` | 0 | 140 / 140 / 0 | 4.1s | contrib, edition 3 |
| `python3 -B contrib/second-set/test_runner.py` | 0 | 15 / 15 / 0 | 2.6s |  |
| `python3 -B contrib/record-diff/test_diff.py` | 0 | PASS | 9.0s |  |
| `python3 -B WORK/e12.py WORK/visitor WORK/loom-linux/evaluator` | 1 | 901 / 900 / 1 | 9.4s | editions 1 and 2: the frozen starts under `compiler/m2/frozen/A1/addenda`, records, exits and stderr. The one difference: `gate-base`, `linked-exact`: the same refusal, exit 2 and no record, with words added since (`; the profile "unregistered" is unknown, check its spelling`). 8 runs NOT RUN: their frozen answer is that of a compiled image at a limit |
| `node playground/test/compare.mjs --reference WORK/loom-linux/evaluator` | 0 | 0 differ | 11.1s | the playground against the evaluator; one line of messages differs from the kept output |
| `python3 playground/test/build_reference.py --ocamlopt /usr/bin/ocamlopt --out WORK/w/pgref` | 1 | 0 / 0 / 1 | 0.5s | **fails**, VISITOR.md 1 |
| `python3 -B reference/ocaml/tools/source-gate/selftest.py` | 1 | 0 / 0 / 1 | 0.1s | **fails**, needs Windows paths |
| `python3 -B reference/ocaml/tools/source-gate/selftest.py` | 1 | 0 / 0 / 1 | 0.1s | with `LOOM_OCAML_TOOLCHAIN` at a folder of links: OCaml 4.14.1 lacks `-bin-annot-occurrences`. So NOT RUN in substance |
| `python3 -B reference/ocaml/run.py build --toolchain WORK/tc --out WORK/w/refb` | 1 |  | 0.1s | `run.py: the recorded toolchain requires Windows`, as the README says |

**NOT RUN:** `reference/ocaml/tools/written-order` (each stage needs inputs of the authors); `contrib/evaluator-rust`; `reference/lean` (another checker); steps 3 to 6 of E3's FREEZE.md (Windows images and private records). Its steps 1 and 2 give the stated names and no difference.

## 4. The pages of docs/start

| Command | Exit | Selected / passed / failed | Time | Remark |
|---|---|---|---|---|
| `python3 docs/start/check_pages.py` | 0 | 103 / 103 / 0 | 41.8s | types every printed command into an empty folder |
| `python3 docs/start/test_run_sheet.py` | 0 | 259 / 259 / 0 | 14.0s |  |
| `python3 -B WORK/hand.py WORK/visitor WORK/hb WORK/w/hand` | 0 | 469 / 469 / 0 | 7.9s | `hand.py`: what check_pages.py leaves out: the edits that the pages ask for, one start for each of 45 messages, the worked prices of SHEET.md and RECORD.md, and the relative links and anchors of the visitor pages, editions 3 and 4, examples and contrib |
| `node pg.cjs WORK/visitor` | 0 | 4 of 4 as stated | | Chromium, from the disk: 17 examples; example 2 gives 7 for 36 and 3; example 3 stops at the addition; first.json; no-solution.json gives `contradiction.0(⟨⟩)` for 6682 and 455; no request to the network |

The first row of the table in LONG-LOOPS.md for 200 numbers: the page doesn't say which list. The first 200 entries of loops/sum-2000.json give just its numbers, 36192 / 3600 and 8389616 bytes. The second row, 102 million bytes: NOT RUN, its program isn't given.

One thing on a page isn't so though no script sees it: VISITOR.md 7. Rows of MESSAGES.md without a start of mine: the two bounds of 100,000, and the causes `structural-selection`, `choice-descriptor-outside-program`, `undeclared-pattern-choice` and `pattern-alternative-out-of-range`.

## 5. Kept tests of the compiler

`compiler/m2/development` has 84 files, `compiler/m2/integration` 15.

**Run on Linux, all pass:**

| Script and arguments | Exit | Outcome | Time |
|---|---|---|---|
| `a2_record.py` | 0 | 52 records, 39 refused, 0 bad | 0.3s |
| `a4_descriptor.py` | 0 | 10 rows, 11 twins seen, 0 failed | 14.0s |
| `a4_ends.py --reference WORK/loom-linux/evaluator` | 0 | 2 starts, 12 runs, 0 failed; the images NOT RUN | 0.8s |
| `a4_limit.py WORK/loom-linux WORK/w/a4limit` | 0 | 23 cases, 3 twins seen, 0 failed | 12.9s |
| `a4_page.py` | 0 | 18 rows, 80 twins seen, 0 failed | 12.4s |
| `a4_storage.py --reference WORK/loom-linux/evaluator` | 0 | 7 starts, 64 runs, 0 failed; the images NOT RUN | 1.3s |
| `a4_texts.py --cmd "$EV"` | 0 | 128 of 128 | 1.1s |
| `a4_texts.py --writer` | 0 | 128 of 128 | 1.0s |
| `a1_frames.py WORK/w/a1_frames` | 0 | pass; prints 12 counts, such as 149 `jumps` | 0.7s |
| `a1_shapes.py compiler/m2/editions/E1/mixed/MIX4.json` | 0 | pass; needs a start with an `add`, and says so nowhere | 0.3s |
| `arm_shapes.py` | 0 | pass | 1.3s |
| `broken_off_test.py` | 0 | 8 tests | 18.9s |
| `call_shapes.py` | 0 | pass | 0.2s |
| `choice_shapes.py` | 0 | pass; 488 frozen starts, 19 programs, 20 refused forms | 0.2s |
| `e3_gaps.py --evaluator WORK/loom-linux/evaluator` | 0 | 118 starts, 474 cases, 0 failed; the images NOT RUN | 3.7s |
| `e3_offer.py --emitter` | 0 | 323 cases, 0 failed, 3 not supported yet; the images NOT RUN | 5.1s |
| `export_shapes.py` | 0 | pass; 311 frozen records, 48 wrong lowerings | 10.1s |
| `form_values.py` | 0 | pass; 3530 changes | 12.0s |
| `long_rows_test.py` | 0 | 9 tests | 1.1s |
| `plan_runs.py` | 0 | pass, all parts | 47.2s |
| `reader_divq.py` | 0 | 12 cases, 0 failed | 0.2s |
| `reader_movslq.py` | 0 | 19 cases, 0 failed | 0.1s |
| `rule_shapes.py` | 0 | pass | 0.5s |
| `stream_compare_test.py` | 0 | 11 tests | 5.5s |
| `test_a1_recording.py` | 0 | 3 tests | 1.3s |
| `writer_refusal.py` | 0 | 291 documents, 0 wrong | 0.5s |
| `integration/p2_e4_test.py` | 0 | 13 tests, OK | 0.5s |
| `integration/p2_gate_test.py` | 0 | 19 tests, OK | 0.3s |
| `integration/p2_receive_e3_test.py` | 0 | 8 tests, OK | 0.2s |
| `integration/p2_receive_test.py` | 0 | 19 tests, OK | 0.9s |
| `integration/p2_runs_test.py` | 0 | 17 tests, 2 of them skipped: no frozen table of E3 in the tree | 0.7s |
| `integration/p2_verify_test.py` | 0 | 29 tests, OK | 0.6s |
| `machine/resolution_capture_test.py` | 0 | 17 tests, 1 of them skipped for the same reason | 0.3s |

**Started, and they can't work here. All count as NOT RUN:**

| Script | Reason |
|---|---|
| `a1_analysis a1_case a1_compared a1_deep a1_form a1_hand a1_jumps a1_kinds a1_log a1_offer a1_order a1_release a1_rules a4_compared a4_ends a4_set a4_storage bundle_files e3_offer e3_shared e3_stops` with a new folder | exit 1: the pinned MinGW `gcc.exe` isn't there |
| `a1_checker a1_e2_rows a1_sparse gate_trial long_rows runtime_finds`, `profile_names NEW_FOLDER` | exit 1: Python module `_winapi`, Windows only |
| `a1_sized` | exit 1: asks an error for `winerror`; its text says Windows only |
| `a1_e3_rows` `rows`, `faults`, `reopen`, `stand-in` | exit 1: `_winapi`. With stand-ins for the Windows modules, the first three end with exit 3, `NOT RUN: there is no frozen table of E3 in this tree` |
| `profile_names --reference EVALUATOR` | exit 1: `_winapi`, although nothing of Windows is used. With stand-ins (my bypass, scratch only): 13 names, 27 rows, 0 failed |
| `test_a1_import` | exit 1: `_winapi`. With the same bypass: 1 test, OK |
| `compiler/check_pins.py` | exit 2, `INCOMPLETE`, `unexpected scanner tool entry for gcc.exe`: it takes `C:\...` paths apart by the rules of the system that it runs on |

**NOT RUN, not started:** `c_forms` (pinned GCC, pycparser 3.12), `stream_compare` (Windows, an image), `strict_labels` (a plan and an image), `twins_anchors` (two sealed inputs that aren't here), `a1_differential verify` (output of a compiled program; `generate` works, exit 0). `integration/m2_run.py` (an image). Without a program of their own, used by the others: `a1_charge a1_recording stack_report stream_reference twins`, `p2_gate p2_oracles p2_receive p2_receive_e3 p2_resolve p2_runs p2_verify`. The rest are data and C files.

## 6. Planted faults

`faults.py` changes one place in a scratch copy of the staged sources and links again, the way of `a4_limit.py`. The build of the quickstart refuses a changed source (exit 1, `raw source mismatch: program.ml`), so that pin was bypassed, in scratch only. Failing runs, by observer:

| Fault | Small: ordinary | Small: linked-exact | Large: ordinary | Large: linked-exact |
|---|---|---|---|---|
| none | 0 | 0 | 0 | 0 |
| mul: price 1 too high | 23 | 23 | 58 | 58 |
| shr: no far row in the quote | 8 | 8 | 23 | 23 |
| divmod: the labels quotient and remainder swapped | 9 | 7 | 43 | 40 |
| divmod: the remainder takes its number first | 9 | 7 | 43 | 40 |
| divmod: the tuple is (r, q) | 9 | 7 | 43 | 40 |
| or gives xor | 5 | 5 | 18 | 18 |
| xor gives or | 8 | 8 | 25 | 25 |
| divmod by 0 gives (x, 0) | 4 | 4 | 10 | 10 |
| shl.zero: price 4 too high | 13 | 13 | 29 | 29 |
| a long division costs 1 less | 20 | 18 | 56 | 53 |

All 10 faults are seen by both sets under both observers, always as `different`, never `incomplete`, and the unchanged copy passes. INFERENCE: `linked-exact` sees fewer for divisions since a few documents end in a report under it.

| Fault in an answer or a page | Seen as |
|---|---|
| one digest in `expected.tsv` | `THE SET ISN'T WHOLE, nothing was run`, exit 1, `gap03, ordinary` named |
| a wrong record of `gap03` for both observers, with `expected.tsv` and `SHA256SUMS` made to fit (bypass, scratch only) | `--check` calls the set whole; `--set large`: 1788 match, 2 different, exit 1. The small set doesn't hold `gap03` and passes |
| `RUN.md` says 37 work in place of 36 | `check_pages.py`: 102 as printed, 1 not, exit 1 |

Scripts in this folder: `hand.py`, `pg.cjs`, `e12.py`, `faults.py`, `plant.py`, `probe.py`.
