# Install

PROPOSED. Nothing is installed. **Windows is NOT RUN.** All patches are made on the tree that `after-the-freeze`'s `apply.py` builds with `--owner all`; that delivery's INSTALL.md comes first.

| Patch | Needs | What it does |
|---|---|---|
| `series/13-proofs-21-22` | series 01 to 12 | the proofs of both programs, in `reference/lean/E4-shelf`. Doesn't touch the visitors' pages |
| `owner/j-colours` | owner's a to i | puts [program 21](owner/j-colours.patch) on the shelf |
| `owner/k-circuits` | j | puts program 22 on the shelf |
| `owner/l-repeat-42-points` | owner's b | `stream-loop.py` takes a number of seconds, and page 20 gives the command for the 42 points |

In a clone made by that script, in this order (`git apply` stops at the first difference and then changes nothing of that patch):

~~~
git apply --index series/13-proofs-21-22.patch
git commit -F series/13-proofs-21-22.msg
~~~

and the same for j, k and l. 13 fits with and without the owner's patches. l fits without the others.

**If the owner says no** to 21 but yes to 22: k changes three lists that j changed before (`examples/README.md`, `catalogue.json`, `run.py`), so it has to be made anew. No to both: 13 may still go in; the check then says that the shelf lacks the two.

**Test**

| | Command | Must end with | Here |
|---|---|---|---:|
| A | in `reference/lean/E4-shelf`: `checks/check.py --fresh` | `kernel again: 116 files passed` | 11 min 20 s, other work beside |
| B | there, after `lake build`: `checks/check.py --faults 21`, then `22` | `5 of 5 as they should be`, twice | 5 min each |
| C | `examples/run.py all --evaluator EV` | 50 `MATCH` | 25 s |
| D | `docs/start/check_pages.py` | `168 as printed, 0 not` | 2 to 3 min |
| E | `docs/start/stream-loop.py FOLDER examples/20-ramsey-graph/graph-42.start.json 900` | `Result: ramsey.0(⟨⟩)`, 23089655 work | 220 s |

**Another delivery adds a program too?** Then the digest of `catalogue.json` in `run.py` and `checks/fingerprints.txt` have to be made anew by whoever comes second.

**Back:** `git revert` of the four commits, the last one first.
