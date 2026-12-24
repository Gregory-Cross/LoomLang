# The evaluator's next change, in one package

**Ready to install, PROPOSED: four commits, on main at 4f07c55f or on the seven operations.** In every comparison here no byte of a record and no exit changed. On Windows nothing was run.

| Waiting patch | Verdict | What became of it |
|---|---|---|
| ledger (long-runs 1) | PASS WITH NITS | step 1 |
| text (long-runs 2) | **RETURN** | step 2, repaired. As delivered it makes the source gate fail: 35 open guards |
| slots (long-runs 3) | PASS | left out: no gain up to 10,000 entries |
| `TAKE.patch` (0378) | PASS WITH NITS | step 3, only the half that looks sites up. Its eleven corners are in the tests |
| messages (0404) | **RETURN** | step 4, two of its corrections in other words. As delivered it breaks suite `a3b` |
| limits (0394) | a report, no patch | both findings repaired in step 4 |
| `RECOMMENDED.patch` | content PASS, file **RETURN** | left out: it changes compiled programs, not the evaluator, and no longer applies |

[REVIEW.md](REVIEW.md) has the reasons, [INSTALL.md](INSTALL.md) the way in and back, [messages/](messages) the commit messages.

**Still open**
- **Windows, OCaml 5.5.2: NOT RUN.** That is both images, `check_pins.py`, the source gate, and the Windows parts of `step.py` and of the kept test. If one of them fails, `step.py` doesn't commit.
- **For the owner:** the source gate carries more rows as an open item, 2,975 after step 4. No guard is open. I counted with OCaml 5.3.
- **On OCaml 4.14 one kind of input ends otherwise:** a name of some 262,144 letters gave a stack overflow with exit 2 and now runs. With 5.3 the old evaluator runs it too, with the same record. INFERENCE: on the PC nothing changes.
- **`a1_compare.py` needs a row** when a start with more than 100,000 faults in the reserved roots is next recorded. The words of the evaluator changed there; those of compiled programs didn't.
- My repairs after the independent reading (below) had no second reader.

Statements are SOURCE, run or read here on Linux, unless marked.

## What it brings

| Program | Main | After step 4 |
|---|---|---|
| short, 5 sites | 0.002 s, 5.0 MB | 0.002 s, 5.0 MB |
| long, 15,000 turns, 526 MB of record | 20.8 s, 49.6 MB | 12.6 s, 8.0 MB |
| wide, one definition with 8,001 sites | 1.74 s, 12.0 MB | 0.45 s, 12.1 MB |

By step: [results/measured.txt](results/measured.txt).

## Old against new

| What | Runs | Differ in exit or record |
|---|---:|---:|
| Edition 3, 434 documents: both observers, plain and renamed, regular and probe | 3,472 | 0 |
| The 13 suites, regular and probe; also the probe's bound lines | 1,872 | 0 |
| All 2,424 start documents that the repository keeps | 4,848 | 0 of 4,845 judged |
| 6,000 drawn documents, a fifth of them changed older starts | 12,000 | 0 |
| 40 drawn programs: every grant, and a stop at every paid event | 12,390 | 0 |
| Probe image, parts of the last three rows, standard error included | 4,608 | 0 |
| Edition 4 on both images, 508 documents | 2,032 | 0 |
| Edition 4, 2,000 drawn and 609 kept documents | 5,218 | 0 |

- **Three runs weren't judged there,** since they last over 12 seconds. They are two documents: one was then compared whole (282 MB, one observer), the other in its first 1.2 GB.
- **Words** changed only where step 4 means it: an unknown profile, and too many faults in the reserved roots.
- The functions that write texts and numbers were also compared alone, on 651,399 values: 0 differ.
- The set, the suites and the kept test were run after each step alone. The large comparisons ran on the tree after step 4.
- The repository's tests that run on Linux say the same as on main ([results/repository-tests.txt](results/repository-tests.txt)), and so does `check_pages.py`: 85 of 85.

## The gaps in the stored tests

19 faults planted in the code that the patches touch. **13 of them pass both the set of edition 3 and the 13 suites.** The new kept test, `reference/ocaml/tests/kept.py`, sees 18; the nineteenth is seen by three suites ([results/faults.txt](results/faults.txt)).

| Gap | Faults that passed |
|---|---|
| the one you named: a wrong slot in a tuple of more than 6 entries | 1 |
| **names:** a site found by its hash, its first 8 bytes, or without regard to capitals | 3 |
| **escapes:** a quote, a backslash or a control character in a record | 5 |
| memory that grows with the run | 1 |
| words and places of messages | 3 |

The test takes about 5 seconds. Its answers were worked out from the rules, and the 50 stored records equal those of compiled programs.

## Both orders

The four steps before or after the seven operations end in the same tree, `37d089c4629926e7dcd66e86442be739d39e8725`. For "after" there are patches of their own. For "before", the first patch of the seven had to be moved; the other six apply unchanged. Both ways were gone through from the page, and the way back gives main's tree again.

A step stops at a failed test and can't be committed: tried with a failing kept test, also after an earlier pass of the same content.

## The independent reading

A subagent read the four patches, `step.py` and the kept test, and compared over 35,000 more inputs: no difference. It found what I had missed, and I checked and repaired it: `check_pins.py` would have refused the kept test because of two digests in its text; `undo` could take back somebody else's edit; an old pass could still count after a failed second try; the guide lacked two cases.

Lessons: a patch of a pinned source has to be run through everything that knows its text, also the tools that need the PC: the gate's pins and `check_pins.py` each would have stopped this at the PC (`results/source-gate.txt`, `tools/literals.py`).
New ideas: PROPOSED (1) one list in the repository of who binds which file: `run.py`, `guard_tree.ml`, `scope-rules.json`, `stream_reference.py`, `check_pins.py`, `a1_compare.py` (card writers); (2) let `check_pins.py` run its search for digests without the toolchain, so that Linux sessions see an unknown digest (tools); (3) names nearly alike, escapes and long tuples as documents of the next sealed set (tests); (4) let the source gate accept a second compiler version for a trial run marked as such (tools).
