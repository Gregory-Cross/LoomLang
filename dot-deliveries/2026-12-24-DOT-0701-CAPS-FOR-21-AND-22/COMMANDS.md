# Reproduction and bounds

SOURCE: base 245002522a91d8e6eb3c36109ffcab9914420c83,
whole-list draft e2562bc2b876da2b99ac0c9ecbe8cf859327e243,
series/23-proofs-21-22.patch exact input. INPUT-CHECK.json
records all 875 public input SHA-256 matches plus the extracted
graphs and source files. The exact E4 core objects and four
generic source proof objects reused from 0687 were separately
matched to its explicitly bound source/object/borrow ledger
(CACHE-VERIFIED.json). Extract the named Program.lean definition
expressions, replace their shelf meaning import with LoomE4.Rules,
and omit trailing shelf-specific value lemmas; no graph expressions
changed. Circuit's earlier 17 definitions are from the bound
one-shelf 05-proofs-18.patch. Lean 4.34.0 core-only.

When replaying passed Lean modules, set the actual verified
source/olean directory variables first, and use the exact final
module source hashes and dependency order from CHECKED-MODULES.json.
Per module (from the scratch root):

    export LEAN_PATH="$NEW_OLEAN:$BOUND_E4_OLEAN"
    flock -w 600 "$SHARED_LOCK" bash -c 'ulimit -v 8388608; ulimit -t 120; exec timeout 150s "$@"' _ \
      "$LEAN_4_34" -j1 -s65536 -o "$NEW_OLEAN/$MODULE.olean" "lean/$MODULE.lean"

The one potentially longer main local source check used a 300s
wall / 240s CPU bound, 8 GiB VAS, same one-heavy shared lock.
No proof run crossing a cap counts as a pass. A fresh full base
core rebuild and independent review NOT CLAIMED.

Native fresh build: bound base reference/ocaml/linux-quickstart.py,
regular Linux compatibility shims, exact source lock, no evaluator
semantic change or installed Windows run. OCaml 4.14.1, GCC 14.2.0,
Python 3.12.16, Zarith available in the workshop. Outer virtual
address bound 4 GiB, CPU120s, wall150s; script itself sets 1 GiB.
All work in new scratch, under shared lock.

    flock -w 600 "$SHARED_LOCK" bash -c 'ulimit -v 4194304; ulimit -t 120; exec timeout 150s "$@"' _ \
      python -B "$BOUND_BASE/reference/ocaml/linux-quickstart.py" "$NEW_NATIVE" build

The panel consists of 60 ordinary mathematical values frozen
before native evaluation. Use the exact extracted graph JSON files
from the named public patch and the bound base examples/run.py
ordinary nested value adapter (kind=value, a4-pair). This is not
a claim about a later shelf frontend. No custom adapter semantics,
no fault or malformed shape. The in-memory captures are parsed,
hashed and discarded: no raw private event stream included.
The bound acquire helper limits each child to 1 GiB, 30s,
64 MiB stdout and 1 MiB stderr. Outer panel 1 GiB, 180s CPU,
250s wall, shared lock.

    flock -w 600 "$SHARED_LOCK" bash -c 'ulimit -v 1048576; ulimit -t 180; exec timeout 250s "$@"' _ \
      python -B replay.py "$BOUND_BASE" "$EXACT_GRAPH_DIR" "$NEW_NATIVE/evaluator" "$PANEL_DIR"

To regenerate mathematical panel, use python -B panel.py
with a fresh output directory (creates a sibling PANEL-FREEZE.json).
Verify those hashes and the exact bound graph hashes before replay.
PANEL.log is the recorded native summary; PANEL-TABLE.csv includes
all expected/actual endings, grants and actual paid pairs. No
new native experiment is required to read those results.
