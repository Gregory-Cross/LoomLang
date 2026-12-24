# Install

PROPOSED; nothing is installed. After the list of `claude/cloud-2026-12-24-one-list`, on its branch `after-the-freeze`, with or without last-form's eleventh patch: both tried.

| Patch | What | Question for the owner | Needs of the list |
|---|---|---|---|
| `series/1-proofs-23-24` | the theorems on both programs, in the folder of proofs | none | p and s |
| `series/2-program-23` | program 23, its page and the script for solver files | May program 23 go on the shelf: it checks a proof that some conditions can't all be met? | b, c, f, k, l |
| `series/3-program-24` | program 24 and its page | May program 24 go on the shelf: it checks that a polynomial is never negative, because it is a sum of squares? | b, c, f, k, l |
| `series/3-program-24.without-23` | the same, if 23 gets a no | the same | the same |

~~~
git apply --index PATCH
git commit -F PATCH_NAME.msg
~~~

`series/SHA256SUMS` has the digests. Patch 1 can go in alone: the check then says that the shelf lacks the two. Without the letters named a patch doesn't apply; its places in the pages have to be fitted.

| Test | Must end with |
|---|---|
| `reference/lean/E4-shelf`: `checks/check.py` | `kernel again: 172 files passed` |
| there: `checks/check.py --faults 23`, then `24` | 5 of 5, and 4 of 4 `as they should be` |
| `examples/run.py all --evaluator EV` | 58 `MATCH` |
| `docs/start/check_pages.py` (Linux) | `582 as printed, 0 not` |

Windows is **NOT RUN**.
