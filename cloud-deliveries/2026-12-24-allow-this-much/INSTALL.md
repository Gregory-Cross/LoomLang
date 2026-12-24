# Install

PROPOSED. **Base:** the series of `claude/cloud-2026-12-24-after-the-freeze` at commit `3598fc32`. That branch was still at work; if its series has changed, run the two `git apply --check` first.

| Patch | Needs | Who decides |
|---|---|---|
| `series/01-allowances-03-14` | that series, 12 patches | review |
| `series/02-allowances-18-19` | 01 (the order is free, but this is the one tested) | review |
| `owner/a-allow` | both, and the owner's patches b and c there | the owner: it changes pages for visitors |

In a clone in which that series is in:

~~~
git apply --index series/01-allowances-03-14.patch
git commit -F series/01-allowances-03-14.msg
~~~

and so on. All three on top of all nine owner's patches give the tree `247b1f049364d615f25b4662c7c84a71545d7982`; 01 and 02 on the twelve alone give `a6427cf87f2056f5435a7f3c30a5c3e004e31399`. SHA256SUMS has the digests of the patches. If git changes line ends, they don't apply.

**Test after that** (Linux; Windows is NOT RUN):

| Command | Must end with |
|---|---|
| in `reference/lean/E3-shelf` and in `E4-shelf`: `checks/check.py --fresh` | `kernel again: … passed` |
| there, after a build: `checks/check.py --faults allowance` | all `as they should be` (with these patches the whole list has 87 and 71 faults, not 85 and 69) |
| `python3 examples/allow.py all` | 24 lines with a proved number, 22 with `no proved number` |
| `python3 docs/start/check_pages.py` | `0 not` |
| `checks/allow_runs.py CLONE BUILD 1` (this folder) | no line with `WRONG` |
| `checks/formulas.py CLONE` (this folder) | `360 values, 0 differ` |

**If the owner says no to a-allow:** the proofs stay and nothing else changes.
**If the shelf gets no 18 and 19** (their patch b): a-allow doesn't apply; the command itself would still work, the pages would have to be fitted.
