# Which pinned digests change on top of edition 4

SOURCE: every file that the four steps change was looked up by its old SHA-256 and BLAKE2b in the whole tree.

| File | What changes in it | Step |
|---|---|---|
| `reference/ocaml/run.py` | `SOURCE_LOCK`: `core.ml` | 1 |
| | `SOURCE_LOCK`: `json.ml`, `nat.ml` | 2 |
| | `SOURCE_LOCK`: `program.ml`; `SITE_TABLES`: `program`; `GUARD_SITES` | 3, 4 |
| | `REGULAR_SOURCES`, `PROBE_SOURCES`: `core.ml` | 1 |
| | the same: `program.ml` | 3, 4 |
| | `REFERENCE_IMAGES`: both. **Only the PC can make them** | 1 to 4 |
| `reference/ocaml/src/program-sites.json`, `guard-sites.json` | `source_sha256`, and the places | 3, 4 |
| `reference/ocaml/tools/source-gate/guard_tree.ml` | the texts of `add_string`, `check_names`, `to_decimal` | 2 |
| `reference/ocaml/tools/source-gate/scope-rules.json` | three rules: `json.ml`, `nat.ml` and their lines | 2 |
| `compiler/m2/development/stream_reference.py` | `RUNNER_SHA256`, the digest of `run.py`. **Written on the PC** after the images; not in the patches | 1 to 4 |

**Nothing changes in** the bound records, the bound lines of the probe, or any folder under `compiler/m2/editions`. `FREEZE.md` of edition 3 names the `run.py` of its day and stays.

**Old digests that stay, rightly:** `json.ml` and `nat.ml` in the six files of `reference/ocaml/tools/written-order`, a record of an earlier change; it already names older texts of `core.ml` and `program.ml`. And `nat.ml` in rules of `scope-rules.json` that were out of use before.

The number of digests in code stays 572. `check_pins.py` itself: **NOT RUN**, it needs the PC.
