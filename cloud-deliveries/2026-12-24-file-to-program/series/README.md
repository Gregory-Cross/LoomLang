# The patches

PROPOSED, nothing is installed. **After the freeze of edition 4.** No page, price or frozen file changes.

| | On top of | Needs |
|---|---|---|
| `20-file-to-program` | `series/17` to `19` of `algebra-read` | 17 |
| `21-shelf-from-files` | 20 | 20, and the folder `E4-shelf` |
| `22-text-from-file` | `e4/E4-text.patch` of `text-theorem-five` | 20 |

The tree they were made on: main 9100b7f1; the ten patches and the eleventh of `last-form`; `e3/01` to `05` of `proofs-joined`; the sixteen of `last-reader`; 17 to 19 of `algebra-read`; none of the owner's letters. (The patches of `three-proofs-read` are on main already.) Trees: before `1f071b18563be884119e0d8af4327432b11c0da2`, after 21 `16cfbf3037a2d769803d7476a9e249a2d878a0fe`, after the text patch and 22 `f8fe358681abce35dc15b296c9dad5d268d73a62`. Main has moved since (e2c7b8b): fitting to it is NOT RUN.

    sha256sum -c SHA256SUMS
    git apply --index PATCH && git commit -F MESSAGE

Tests: in `reference/lean/E4` `checks/build.py`, `compare.py`, `later.py`, `testset.py`, `checks/Statements.lean`, `checks/faults.py "a file: "` (9 of 9); in `E4-shelf` `checks/check.py`; `lake build` in `E4-text`, if 22 is taken.
