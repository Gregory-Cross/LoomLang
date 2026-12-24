# Install

PROPOSED; nothing is installed. Tried on Linux only. **Windows is NOT RUN.** These seven patches take the place of `watch-the-peak/patches` and of A: don't install those beside them.

**Base:** main at `9100b7f`, edition 4 by the series of guard-exit, its freeze, then the one list of third-reader. [checks/base.py](checks/base.py) builds it. If the list hasn't been fitted to `9100b7f` yet, put [fit/a-two-editions.patch](fit/a-two-editions.patch) in the place of its `a-two-editions`.

Then, in this order, `git apply --index patches/NN-….patch` and a commit with the text of `NN-….msg`. Digests: [patches/SHA256SUMS](patches/SHA256SUMS).

| | Patch | Who has read it | Needs | Tree after it |
|---|---|---|---|---|
| 01 | `show-alive-delivered` | watch-the-peak | edition 4 | `22fc0576` |
| 02 | `show-alive-mends` | read here | 01 | `dccd4980` |
| 03 | `count-in-the-browser` | read here | 02 | `2b5ce453` |
| 04 | `page` | read here | 03, letter n | `b3576368` |
| 05 | `words` | read here | 04 | `aeeb6028` |
| 06 | `peak-up-to-the-stop` | **nobody but me** | 05 | `34ebf595` |
| 07 | `ten-patterns` | **nobody but me** | letter a; not 01 to 06 | `56602f60` |

The trees hold for a yes to all letters and the stand-in for the freeze. All seven also apply with a yes to a and n only, and on last-reader's list with patches 01 to 06 of second-lines. 07 alone applies on both lists.

**The owner's questions**, one for each:

- **Peak (01 to 06):** May the page in the browser show how much a running program holds at once, although no edition limits that yet?
- **Patterns (07):** May the visitors' pages get ten small patterns to copy, written in today's JSON?

Neither waits for the question in watch-the-peak's OWNER.md (does a caller whose last act is a call still wait?): the page shows both ways of counting and says that it is open.

**Test.** BUILD is the folder with the built evaluator.

| Command | Must end with |
|---|---|
| `python3 docs/start/alive_test.py BUILD` | `7 runs as by hand` |
| `node playground/test/alive.mjs` | `all as it should be` |
| `node playground/test/alive.mjs --reference BUILD/evaluator` (some minutes) | the same, `0 differ` in three parts |
| `node playground/test/edition4.mjs` | `all as worked out by hand` |
| `python3 docs/start/check_pages.py` (some minutes) | `… as printed, 0 not` |

**No to one:** leave out its patches; the other doesn't need them. **Back:** `git revert`, the last one first.
