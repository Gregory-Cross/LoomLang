# Install

PROPOSED. For each patch: `git apply --index PATCH`, then `git commit -F MESSAGE`; the message has the patch's name with `.msg`. Digests: [SHA256SUMS](SHA256SUMS). The tree of `reference/lean` after each patch: [logs/trees.txt](logs/trees.txt).

**Edition 3, now.** On `main` at `8ba9ad83`, then way A (eleven patches) of three-proofs-read, then `words.patch` of proofs-go: `e3/01` to `e3/06`, in this order.

- `e3/06`, the guard, can be left out or come later. Nothing else rests on it.
- These take the place of `a/` of twelve-and-four-read and of `table/` and `page/` of table-code-page-read. Don't install both.

**Edition 4, after its freeze.** On top of `e3/01` to `e3/05` at least, and the eight patches of `last-lines-four/series`: `e4/01` to `e4/06`.

- Unlike before, edition 4 now needs `e3/03`: the proof on program 10 for every input has moved there.
- `e4/06` adds five lines to `reference/lean/E4/THEOREMS.md`. Leave it out if that file must not change after the freeze.
- These take the place of `b/` and `c/` of twelve-and-four-read and of `code-e4/` of table-code-page-read.

Then, in `reference/lean/E3-shelf` and in `reference/lean/E4-shelf`:

~~~
python3 -B checks/check.py --fresh
python3 -B checks/check.py --faults
~~~

and once in the folder of the repository, on Linux, after `docs/start/RUN.md`: `python3 docs/start/prove/check_page.py`.

**The public sentences** of three-proofs-read and of twelve-and-four-read still apply after `e3/`, each only if the owner says yes (tried: `public/shelf`, `page-13`, `page-11`, `front-13`, `front-11`; `page-12`, `shelf-12-after-shelf`).
