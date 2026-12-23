# 0343 results log (2026-12-23, Linux x86_64, copies of 3240bc18 in scratch)

**Apply.** The author's README.patch applies to 3240bc18 without offset; both postimages equal the author's `patched/` files byte for byte. README.md and reference/ocaml/README.md did not change between cb15f11 and 3240bc18 (three files under compiler/m2 did).

**Links** (`check_links.py`, both READMEs together)

| Tree | internal | with anchor | external, not opened | broken |
|---|---:|---:|---:|---:|
| 3240bc18 | 36 | 4 | 2 | 0 |
| author's patch | 41 | 7 | 2 | 0 |
| take-these.patch | 41 | 6 | 2 | 0 |
| planted: `IDEAS.md` → `IDEA.md`, `#tests` → `#testz` | 41 | 6 | 2 | 2, both named, exit 1 |

**Words** (`git --word-diff`; moved text counts on both sides)

| Patch | README.md | reference/ocaml/README.md |
|---|---|---|
| author | +561 −262 (1622 → 1919) | +186 −8 (2662 → 2842) |
| take-these | +321 −138 (1622 → 1818) | +0 −3 |

**The README's example** (`run_example.py`, evaluator built for Linux). Start G01 (input 2, W=2, C=0): `{"later_readable_state":{},"public_actions":[],"stop":{"axis":"work"}}`. Start G05 (W=5, C=0): `{…,"result":2}`. All 56 runs of `b3` give the digest bound in run.py.

**The playground** (`play.cjs`, headless Chromium, `file://…/playground/index.html`): 17 examples in the list, 0 requests that are not `file:`, 0 page errors, the right arrow key steps, "To the end" gives "Result: 5. Paid in all: 2 work and 0 construction."

**`playground/test/build_reference.py` on Linux**

| OCaml | Outcome |
|---|---|
| 4.14.1 | fails: `Unbound value List.find_index` |
| 5.2.1 | fails: `Unbound value "List.filter_mapi"` |
| 5.4.1 | not built; `list.mli` of its release has no `filter_mapi` |
| 5.5.2 | passes: 13 suites, 904 runs, all digests as recorded, 3.9 s |

5.2.1 and 5.5.2 were built from the official release archives.

**`run.py`.** `fresh_output` with a missing parent folder: `FileNotFoundError` (it calls `out.mkdir()` without `parents`). `existing_directory` on a missing build folder: `FileNotFoundError`, so `run` stops by itself after a failed build. On Linux `run.py build` prints "the recorded toolchain requires Windows", exit 1. Locks: 191 distribution entries, 25 link inputs.

**Patches.** take-these.patch: applies to 3240bc18, reverses, exact postimages. optional-after-linux-quickstart.patch: applies after it; its one new link is broken until `reference/ocaml/LINUX-QUICKSTART.md` exists, and valid with that file.
