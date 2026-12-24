# Install

PROPOSED, nothing is installed. **After the freeze of edition 4**, on top of the whole list of `claude/cloud-2026-12-24-last-reader` with all of the owner's ten: tree `97fc686079569f3e4f4613b7d31674e12cbae390`, commit by commit in this order.

| | Patch | Needs | Owner |
|---|---|---|---|
| 1 | `series/17-reader-that-ends` | the sixteen of last-reader | no |
| 2 | `series/18-proofs-12` | 1, for its place only | no |
| 3 | `series/19-proofs-23` | 2 | no |
| 4 | `owner/k-factors-or-none` | 2 | question k |
| 5 | `owner/l-linear-equations` | 3 and 4 | question l |
| 5′ | `owner/l-without-k`, if k is refused | 3 | question l |

```sh
(cd series && sha256sum -c SHA256SUMS) && (cd owner && sha256sum -c SHA256SUMS)
git apply --index PATCH && git commit -F MESSAGE        # the .msg beside each patch
git rev-parse 'HEAD^{tree}'
```

| Choice | Tree |
|---|---|
| all five | `b1fd1857615f512a3810d4c38eaaeeb47aa2c1d5` |
| 1 to 4 | `d83f82007536ef8fa06629a7afc8cfc212dd65ad` |
| 1 to 3 and 5′ | `e50e4a241d822a803e720dee87681c0c82ec3873` |
| 1 to 3, without any of the ten letters of last-reader | `cfa702a94eb8ab01ce173b3fd943495247a4242a` |

With edition 4 in the form of `guard-exit` (exit 3 at the limit on open calls) all five apply as well; that form touches none of these files. The patches weren't tested further there. Other refusals among the ten letters: k and l need b, c, g and h of that list in place; without them they must be fitted.

**Numbers on the shelf.** The new program is 23, since 21 and 22 are taken by `four-new-programs`. If those come too, `examples/README.md`, `run.py`, `catalogue.json` and in the shelf's proofs `Audit.lean`, `check.py`, `README.md` and `fingerprints.txt` are touched by both, and must be fitted once.

**Tests**, `py -B` on Windows, `python3 -B` on Linux; EV is the built evaluator:

| In | Command | Must end with |
|---|---|---|
| `reference/lean/E4` | `checks/build.py`, `checks/compare.py` and `checks/later.py` as its README says | `kernel again: 49 files passed`; no difference |
| `reference/lean/E3-shelf` | `checks/check.py` | `kernel again: … files passed` |
| `reference/lean/E4-shelf` | `checks/check.py`, then `checks/check.py --faults " 23"` and `--faults " 12"` | `kernel again: … files passed`; `… as they should be` |
| the root | `examples/run.py all --evaluator EV` | 56 `MATCH` |
| the root, Linux | `docs/start/check_pages.py` | `480 as printed, 0 not` |

**Back:** nothing is pushed: `git reset` to the commit before. After a push: `git revert`, the last one first.
