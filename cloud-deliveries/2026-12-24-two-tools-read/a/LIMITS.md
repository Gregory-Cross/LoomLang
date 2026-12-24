# A. The test of the limits

**STOP, for one reason: nobody but the author has run it.** The reading found nothing that must change. OCaml isn't on this machine and its installation was refused here, so the runs on main and on edition 4, and faults planted in the evaluator, are **NOT RUN**. One run of `limits.py` on each tree, ending in `PASS`, and one planted fault that ends in `FAILED`, turn this into a go. WINDOWS.md steps 1 to 5 are exactly that, for main.

## What was checked instead

| Check | Result |
|---|---|
| `limits.patch` applies | SOURCE: yes, on main and on main + three-installs (without 04 and x-mend) + series 1 to 8. The five folder names of that tree are those of INSTALL.md |
| The seven texts that the copy replaces, in the **staged** sources of both trees (`stage.py`, made with the `run.py` of the tree; its digests agree) | SOURCE: each stands exactly once, in both. No other number in these sources is a limit that a start meets, but the 8,000,000 digits of edition 4 |
| The text that step 4 of WINDOWS.md plants | SOURCE: once, in both |
| The judgement of `limits.py`, with a stand-in for the two evaluators (`judge.py`) | SOURCE: below. It tests the Python of the test and nothing of the evaluator |

## Can it be green when a limit isn't met?

Eight faults in the stand-in, six seen:

| Fault | |
|---|---|
| the copy takes one place more on `b8-pair` | seen |
| the copy names the place before the refused one | seen |
| the evaluator of BUILD takes one byte more | seen |
| it refuses at 100,000 with a number of its own | seen |
| `linked-exact` differs between the two evaluators | seen |
| the evaluator of BUILD ends with exit 0 and no record at 64 containers | seen |
| **neither evaluator writes a record for `linked-exact`** | **green** |
| a second limit of 50,000 on the entries of `b8-pair` | green; the author says so |

- The new one: two empty outputs with exit 0 count as "the same bytes", and at the real number only `ordinary` is asked. It hides a lost record, not a missed limit, and the suites of `run.py` would see it. `one-line.diff` closes it (PROPOSED, seen red in the stand-in, needs no haste).
- **Another evaluator than the one beside it:** for eight limits no longer. For the other five (places and entries on `b8-pair`, contexts, events, visits of an admission) an evaluator with another real number still passes. The file says that these five are left out, but not that this is the consequence.
- The two words allowed for "faults of reserved values" (`bound of 24 entries` on main, `more than 24 faults` on edition 4) don't hide a missing limit. INFERENCE from both sources: the faulty value is remembered after its first visit, so the limit on entries can't answer in the place of the limit on faults.

## My reading of the 22 lines

Right. The number comes from `CUTS`, whose text must stand in the source, so a changed number stops the test. The refusal must name the real number, except for containers and nodes, whose words name none. Records at the real number aren't compared with anything, only that there is one.

Two sentences to correct some time, neither a reason to wait:

- README, once edition 4 is in: "the other numeric ones that a start can reach" is then one too many, the width of a number. The head of `limits.py` says where that one is tested.
- LIMITS-READ.md: the longest argument has 8,988 characters since the 22 lines, not 2,200. Windows allows 32,767.

## WINDOWS.md

**NOT RUN in PowerShell**: it isn't here, and its download was part of the refused step. From reading:

- No block calls a command `r`; `"$W\n"`, `"$W\b"` are safe, since the escape sign of PowerShell is the backtick.
- **`core.autocrlf=true`**, tried with Git on Linux: a checkout, `git apply` and `git archive COMMIT FOLDER` change nothing, thanks to `* -text`. `git archive COMMIT:FOLDER` does: it doesn't see `.gitattributes` and writes CR LF into the patch. Then `git apply --check` ends with 1 and nothing is written. So it can stop step 1, but can't spoil it.
