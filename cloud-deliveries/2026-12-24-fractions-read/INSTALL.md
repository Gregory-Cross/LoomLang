# Install

PROPOSED. Two patches, each a question for the owner. They don't touch each other and go in in either order.

| Patch | Goes on | Needs |
|---|---|---|
| `owner/u-fractions` | the series of `claude/cloud-2026-12-24-third-reader` at `4577f843` with all its letters, then all patches of `claude/cloud-2026-12-24-for-visitors` | p, the page on negative numbers |
| `other/u-fractions.p-only` | the same, but with only 21 and p of for-visitors | the same. Other choices among q to t: NOT RUN; then u has to be fitted |
| `owner/v-allowance-of-13` | the third-reader series; with or without for-visitors | nothing |

~~~
git apply --index owner/u-fractions.patch
git commit -F owner/u-fractions.msg
~~~

and the same for v. Digests: `SHA256SUMS` in both folders. On the stand-in for the freeze of edition 4, both together give the tree `52de2a969f3f345693ec29e1a4f56c710bd02e8c`.

**Test**, on Linux; Windows NOT RUN:

| Command | Must end with |
|---|---|
| `python3 docs/start/fractions_check.py` (u) | `1411 as Python says, 0 not` |
| `python3 docs/start/check_pages.py` | `569 as printed, 0 not` with both |
| in `reference/lean/E4-shelf`: `checks/check.py` (u) | `kernel again: … files passed` |
| there: `checks/check.py --faults fraction` (u) | `3 of 3 as they should be` |
| in `reference/lean/E3-shelf`: `checks/check.py` (v) | `kernel again: 86 files passed` |
| there: `checks/check.py --faults "allowance of 13"` and `--faults "one round too few"` (v) | all noticed |

v adds 1829 lines of proof and some two minutes to the build of `E3-shelf`. If the freeze changes a price, u stays (it doesn't speak of prices, but for one line of its page that `check_pages.py` compares). v speaks of edition 3, which is frozen.

**Where the files come from.** `tools/fractions_gen.py` wrote `fractions.json` and `Shelf4/Fractions/Library.lean` from the words of the page. `tools/price_asm.py` made the files in `Shelf/Code/Price` from those of 0646: other names, no printed checks, and Lean's remarks on style switched off. No step of a proof is changed. `Allowance.lean` there is mine.
