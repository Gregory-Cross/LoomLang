# Install

PROPOSED; nothing is installed. Tried on Linux only.

Base: main at `8ba9ad83`, then what `last-reader/apply.py --rehearse --owner all` puts on it (it brings the eight patches of edition 4, the other patches that must be in before, a stand-in for the freeze, the sixteen of the series and the owner's ten: tree `97fc6860…`), then patches 01 to 06 of second-lines (tree `71782c40…`). Then, in this order, `git apply --index patches/NN-….patch` and a commit with the text of `NN-….msg`:

| Patch | What | Needs | Tree after it |
|---|---|---|---|
| `01-show-alive-delivered` | the tool of show-alive, unchanged | edition 4 | `76f40ae3…` |
| `02-show-alive-mends` | mends of the tool and more of its test | 01 | `d5db93a2…` |
| `03-count-in-the-browser` | `alive.js` and its test | 02 | `fab50994…` |
| `04-page` | the page: numbers, curve, peak, switch, words | 03 | `4196cbef…` |
| `05-words` | a line in RECORD.md, a passage in the playground's README | 04 | `5390f581…` |

01 and 02 can go in alone. Of second-lines, 08 fits after these five; **07, 09, 10 and 11 don't, and they don't fit the base without mine either**: the series of last-reader changed the same places in README.md, PROVED.md and the proofs of the shelf. They must be fitted there. Until 07 is in, the front page goes on saying that the browser runs edition 3 only. (An earlier commit of this page said that they fit; that was wrong.)

| Test | Must end with |
|---|---|
| `python3 docs/start/alive_test.py BUILD` | `7 runs as by hand` |
| `node playground/test/alive.mjs` | `all as it should be` |
| `node playground/test/alive.mjs --reference BUILD/evaluator` (30 s) | the same, `0 differ` in three parts |
| `node playground/test/edition4.mjs`; `compare.mjs` | as before |

Back: `git revert`, the last one first.
