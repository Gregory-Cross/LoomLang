# The patch

[patch/21-judge-of-the-proofs.patch](patch/21-judge-of-the-proofs.patch), PROPOSED, nothing installed. It is the 21st of third-reader's series: it goes on
after `series/20`, and stands on the ten patches of last-form and `e3/01` to `e3/05` of proofs-joined. All 36 apply one after the other (tried). It touches only `reference/lean`;
no theorem, proof or definition of ours changes. The owner's patch `i` still applies after it (tried with `git apply --check`); no other of the owner's patches touches `reference/lean`.

~~~
git apply --index 21-judge-of-the-proofs.patch
git commit -F 21-judge-of-the-proofs.msg
~~~

| | |
|---|---|
| new in `E3/checks` | `Export.lean` (128 lines), `Judge.lean` (254, of which about 80 are the old writing of fingerprints), `judge.py` (42), `false.py` (the kept tests) |
| gone | `Fingerprint.lean`, and every call of `leanchecker` |
| changed | `fingerprints.py` asks the judge; `build.py` and `check.py` call it last; the lists of `E4` and the shelves; the READMEs |

`build.py` is still the check of `E3` and `E4`, `check.py` that of the shelves. Each ends with `kernel again: N files passed, from nothing; …`. **The numbers N on
third-reader's INSTALL.md change**, since the files under a folder count now: 35 for `E3`, 63 for `E4`, 85 for `E3-shelf`, 176 for `E4-shelf`; there `69` and `131`. The faults of the shelves end as before.

## Time and memory

SOURCE, Linux, `--fresh`, one thread each, four folders side by side on four processors. Memory: the largest resident sum of all processes. *Files* is the part that is
Lean's library mapped from the disk; the system can drop it when memory is short.

| | Before | After |
|---|---|---|
| `E3` | 312 s, 2.5 GB | 271 s, 1.8 GB |
| `E4` | 530 s, 3.8 GB | 535 s, 1.9 GB |
| `E3-shelf` | 562 s, 3.9 GB | 501 s, 3.6 GB (2.1 its own) |
| `E4-shelf` | 828 s, 3.9 GB | 709 s, 2.4 GB |

The times of the two rows differ by what else ran beside them, so read them as "about the same". The "after" was measured before the last small mends (the order
audit first, then the judge; more names in the lists).
**4 GB free are enough for each, one at a time**; `E3-shelf` is the tight one, by a single step of program 12's proof, and was as tight before.

The judge alone: `E3` 23 s, `E4` 56 s, `E3-shelf` 117 s, `E4-shelf` 130 s.

## Planted faults, on the final tree

`E3` 31 of 31 (those of checks 3 and 5) and the folder without a fault passes; `E4` 43 of 43 (those of check 3); `E3-shelf` 85 of 85; `E4-shelf` 77 of 77 (eight more need the owner's patch b). An honest file passes in both shelves. In the shelves the audit now comes before the judge, so most faults are noticed by the audit; that the fingerprints notice by themselves is tested in `false.py`.

NOT RUN: Windows, macOS; the faults of the checks that this patch does not touch (`compare`, `later`, `quotes`, `pins`, `testset`); `--fresh` once more after the last small mends (the folders passed without it). The scripts use no shell; `Export.lean` compares real paths as text, which on Windows is untested.
