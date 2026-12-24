# Install

PROPOSED. Nothing is installed. Windows is NOT RUN.

**Base:** main at `9100b7f1`, the ten patches in `series/` and the eleventh in `page/` of `claude/cloud-2026-12-24-last-form` at `314deb4e`, `e3/01` to `e3/05` of `proofs-joined` at `f1b422fe`, a stand-in for the freeze of edition 4, and the whole list of `third-reader` at `6d472874` with a yes to all. Every patch of that list goes on unchanged after the eleven of last-form; its `apply.py` takes last-lines-four's eight, so I put them in by hand. With the stand-in the tree is `d564bdc83a831ce3e9640ec6288cd6391de267e4`.

| | Patch | Needs | Question for the owner |
|---:|---|---|---|
| 1 | `w-proofs-09-11-12-14` | nothing | none |
| 2 | `w-2-pages` | 1 (it goes in without, but would then say too much) | May the pages of programs 09 and 12 say that their proof holds for both editions? |
| 3 | `v-0-rounds-and-bounds` | nothing; only with 4 or 5 | none |
| 4 | `v-allowance-of-13` | 3. **In place of** fractions-read's v, never beside it | May the page of program 13 say how much allowance is always enough? |
| 5 | `x-allowance-of-09` | 3 | May the page of program 09 say how much allowance is always enough? |
| 6 | `y-1-proof-24` | 1 | none |
| 7 | `y-2-inequalities` | 6 (it goes in without, but its page speaks of the proof) | May the shelf get a program that checks whether linear inequalities have a solution, and whether a claimed best value is the best? |

~~~
git apply --index NAME.patch
git commit -F NAME.msg
~~~

All seven give the tree `459d0cb45cd7f1946b440242cb547927f264a5d5`, also with 3, 5, 4 before 1, 2. 1, 6 and 7 alone give `b507e33547dc08169490884d7e9201e2a4a5e808`. Digests: [patches/SHA256SUMS](patches/SHA256SUMS).

**It will clash** with the patches of `algebra-read` at `8e34f461` (none of the five applies, before or after these; made for an older list) and with fractions-read's u in the lists that every new program changes: the shelf's page, its catalogue, the digest in `run.py`, the README, the audit and the fingerprints of `E4-shelf`. Whatever goes in second has to be fitted and tested again. NOT RUN together.

**Test**

| Command | Must end with |
|---|---|
| in `reference/lean/E4-shelf`: `checks/check.py --fresh` | `kernel again: 140 files passed` |
| in `reference/lean/E3-shelf`: `checks/check.py --fresh` | `kernel again: 111 files passed` |
| after a build in `E4-shelf`: `checks/check.py --faults " 24"` | `6 of 6 as they should be` |
| `examples/run.py all --evaluator EV` | 55 `MATCH` |
| `docs/start/check_pages.py` | `… as printed, 0 not` |

If the freeze changes a price: 14's formula and 12's two prices in patch 1 fall with `same_runs`, and the check says so. 3 to 5 speak of edition 3 and stay. Of 6 no theorem names a price; the pages of 7 do.
