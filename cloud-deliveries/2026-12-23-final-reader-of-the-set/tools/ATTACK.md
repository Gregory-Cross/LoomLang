# Attack on the tools of the set, commit c9f530b (Linux, 4 processors, Python 3.13.18 unless said)

I read run.py, seal.py, sentences.py and cases.py whole. Every attempt below was run (SOURCE) unless marked. The base is a copy with an empty `open.json`, sealed by `seal.py final` for dcb7e11 with compiled programs: `sealed`, then `PASS` with the evaluator of main. The earlier list (`work/attack.md`) was read only after mine was drafted; what it has too is marked =.

## A. To get PASS or `sealed` for something wrong (26)

Evaluators: `scripts/players.sh`, each a small ELF program around the right evaluator.

| # | What is wrong | Seen | Fault? |
|---|---|---|---|
| 1 | right output, then killed by a signal | FAILED, `exit -9` | no |
| 2 | a child of it writes one more line after it has ended | FAILED, 10 lines for 9 | no |
| 3 | byte order mark before the record | FAILED | no |
| 4 | a zero byte after the record | FAILED | no |
| 5 | members in another order | FAILED, named so | no |
| 6 | a lone LF on output beside a refusal | FAILED | no |
| 7 | exit 0 for refusals | FAILED | no |
| 8 | exit 3 for reports | FAILED | no |
| 9 | one wrong name in `subject_reference` only | FAILED, 10 answers | no |
| 10 | `ordinary` minds a selection with visit 0 | FAILED, one document | no |
| 11 | program that may not be started | FAILED | no |
| 12 | digest forgotten, `renamed` in its place | FAILED, nothing run | no |
| 13 | output closed; full disk for the output | exit 0 without a word; exit 120 | no, PASS is word and exit (=) |

Sealing, `final`: `scripts/sealing.sh`, one file for each in `scripts/attempts`.

| # | What is wrong | Seen | Fault? |
|---|---|---|---|
| 14 | cases.py lost its last lines and runs nothing | **sealed, PASS** | **F1** |
| 15 | run.py lost them: the evaluator was never asked | **sealed**; later exit 0 without a word | **F1** (the real cases.py would probably notice: NOT RUN together) |
| 16 | sentences.py lost them | **sealed, PASS** | **F1** |
| 17 | a rule in the words of a heading ("A literal costs nothing"), and one row changed | **sealed, PASS, no CAREFUL** | **F2** |
| 18 | two rows of the price table changed places, and one row changed | **sealed, PASS, no CAREFUL** | **F2** |
| 19 | sealed as final by hand with an open point | **PASS** | **F4** |
| 20 | `--without-compiled`, and `compiled.json` lists nothing as not run | sealed, PASS; `check` doesn't say that compiled programs weren't run | **F3** |
| 21 | every tested sentence names one unfitting document | sealed, PASS | limit: only a reader sees it |
| 22 | the price of add is bound as `WORD` | sealed, PASS | limit, the same |
| 23 | another evaluator than that of the commit, and wrong answers stored that fit it | sealed, PASS | limit, stated in seal.py. The digest is printed but not kept in set.json |
| 24 | a row with only `written`; a blank reason for `--without-compiled` | REFUSED both | no |
| 25 | a poisoned `__pycache__` beside seal.py, changed descriptor | REFUSED by the run on the copy | no |
| 26 | page of an older commit, set elsewhere in the repository | sealed for the page named | no: beside another page it is DAMAGED |

## B. To have a right evaluator, or a right set, refused (17)

| # | Unusual | Seen | Fault? |
|---|---|---|---|
| 1 | writes in pieces of 40,000 bytes | PASS | no |
| 2 | needs 2 s for each answer | PASS, about 5 minutes | no |
| 3 | leaves a helper in another session, without a pipe | PASS | no |
| 4 | words of a refusal end with CR LF | PASS | no |
| 5 | wants HOME | FAILED, its own words shown | no, README says the environment is empty |
| 6 | Python 3.11, 3.12 (=) | PASS | no |
| 7 | locale C, no environment | PASS, renamed | no |
| 8 | one processor | PASS | no |
| 9 | 64 open files; 24 | PASS; FAILED "Too many open files" (=) | no |
| 10 | ordinary user, set read-only, TMPDIR nowhere | PASS | no |
| 11 | the same without -B | PASS | no |
| 12 | program without a slash, relative, through a link, blank and ⟨é⟩ in its path (partly =) | PASS | no |
| 13 | set through a link | PASS | no |
| 14 | digest in capitals | PASS | no |
| 15 | names given as `*` | PASS, all ran | words: README says such a run ends "with exit 3 at best" |
| 16 | fresh names 16 times; eight runs at once | 16 and 8 PASS | no |
| 17 | seal.py called from another folder, relative program, short commit | sealed | no |

## Faults and repairs

`scripts/repair.py SET` holds each as exact old and new text and puts them into a copy. With them: `cases.py` 147 cases, 0 wrong; a whole `seal.py final` with compiled programs ends `sealed`. Each new case fails when its repair is taken out (`scripts/plant.sh`; at most 200 processes, ordinary user).

| Fault | Weight | Repair | Case |
|---|---|---|---|
| F1 seal.py takes exit 0 of a check for good, though it ran nothing | medium | the last line must be the one that a whole run prints | "sealing: cases.py ends with exit 0, but no case ran" |
| F2 CAREFUL is said only if no row changed. So at the coming seal, where rows change, a changed heading, order or link stays unsaid | medium | compare with the page of the seal before, name headings, order, links | "sealing: what no row of sentences.jsonl shows is named" |
| F3 `check` hides why the set was sealed, and so that compiled programs weren't run | small | it prints `sealed because:` | none, one line |
| F4 a set sealed as final by hand passes with open points | small | `load` refuses it | "a set sealed as final by hand while points are open" |

After the repairs attempts 14 to 16 are REFUSED ("ends with exit 0"), 17 and 18 are sealed with CAREFUL and the place named.

PROPOSED, not repaired: keep the evaluator's digest in set.json (23). White space inside a line of the page still changes without a word when a row changes too.

## README, where a stranger needs more

1. Step 2: `moved.py` ends in a traceback unless the clone has the three older branches: say `git fetch origin '+refs/heads/claude/*:refs/remotes/origin/claude/*'`.
2. Step 5: say how to get OCaml (`apt-get update; apt-get install ocaml-nox`, 4.14.1 here).
3. Step 6: the page one folder up must be the one of COMMIT, so check out that commit first, and copy `set/` there.
4. Sealing the same thing twice gives another seal, since `before` is part of it. So a second person compares and doesn't seal again.
5. set/README.md: names that cover every document can pass (B 15).
