# Install

PROPOSED; nothing is installed. For each patch: `git apply --index PATCH`, then `git commit -F MESSAGE` (same name, `.msg`). Digests: [SHA256SUMS](SHA256SUMS).

**Edition 3, now.** On `main` at `8ba9ad83`, in this order: way A (eleven patches) of three-proofs-read, `words.patch` of proofs-go, `e3/01` to `e3/05` of proofs-joined, `E3-guard` and `E3-sentence` of guard-and-writer (in place of `e3/06`). Then:

| Patch | Tree of the repository after it | Tree of `reference/lean` |
|---|---|---|
| `e3/1-first-five` | `e4a8e3c4ce436b9e2f3ccb1d78c9a019e1ebc901` | `865d118eef88` |
| `e3/2-page` | `78849ded323921a43fe3b5512bca9bf2fd8a0c50` | `2f5deccaa349` |

`e3/2-page` can be left out; edition 4 needs only `e3/1`.

**Edition 4, after its freeze.** The eight patches of last-lines-four, then all of the above, then `e4/01` to `e4/06` of proofs-joined and the twelve of one-shelf. Then:

| Patch | Tree of the repository after it | Tree of `reference/lean` |
|---|---|---|
| `e4/1-guard-on-one-shelf` | `6fd2eed2d908e3aecbb79973edf4b78e0df56feb` | `51c95f8b0307` |
| `e4/2-first-five` | `6094f14276615c00adba506151b4abd8192df9bc` | `667fb24a327f` |

- `e4/1` takes the place of `E4-guard` of guard-and-writer, which doesn't apply once one-shelf is in, and one-shelf doesn't apply after it. `E4-sentence` still applies.
- The trees that one-shelf's INSTALL.md lists for the whole repository were made with the old `e3/06` and without these patches, so they differ. That of `reference/lean/E4-shelf` is the same.

Then:

~~~
python3 -B checks/check.py --fresh      in reference/lean/E3-shelf and in E4-shelf
python3 -B checks/check.py --faults     there too, after a lake build
python3 docs/start/prove/check_page.py  in the folder of the repository, on Linux, after docs/start/RUN.md
~~~

**Back:** `git revert --no-edit` of the commits, the last one first.
