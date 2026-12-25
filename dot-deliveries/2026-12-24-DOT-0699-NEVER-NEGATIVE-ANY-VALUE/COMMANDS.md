# Evidence commands and bounds

No native evaluator run, parser, malformed shape, stress or
other operational probe was performed for this card. The earlier
30 healthy Linux captures are read only as exact bound public
artifacts. Verified 926 named input files and all 117 payload
files of the explicitly bound 0695 manifest; matched 13 core
and 14 old proof object hashes and their named source/borrow
hashes. INPUT-CHECK.json and CACHE-VERIFIED.json record this
verification. Source authority: frozen base
245002522a91d8e6eb3c36109ffcab9914420c83, exact previous graph
and Lean proof (0695 branch commit
709a8681d39c86efef39b4685933bfb2a8f33ac1), two-certificates
draft 26344396f715cb9a51c393e30e9aef17e329e802. No other
source or private evidence. Old .olean objects reused only
after exact matching. New proof sources are included in lean/.

Lean 4.34.0, core-only, Linux. Dependency order for the new
base proof modules, with paths chosen from your verified
local artifact:

    export LEAN_PATH="$NEW_OLEAN:$VERIFIED_0695_OLEAN"
    for mod in TightPlace TightPoly TightSquare TightWhole Short699 Compare699 SquareFineLocal; do
      flock -w 600 "$SHARED_LOCK" bash -c 'ulimit -v 8388608; ulimit -t 120; exec timeout 150s "$@"' _ \
        "$LEAN_4_34" -j1 -s65536 -o "$NEW_OLEAN/$mod.olean" "lean/$mod.lean"
    done

This is the exact per-module command pattern used serially
from the fresh scratch root. Use the checked-module ledger
to distinguish actual success from candidate text or earlier
elaboration failures. Limits 8 GiB virtual address, 120 s CPU,
150 s wall per Lean command, one heavy lock; no time/memory
cap reached in final base proof. No sorry or additional axioms
in kernel-pass modules.

Numerical calculation used Python 3.12.16 on the frozen prior
ordinary panel and symbolic arithmetic family only, one shared
lock, per-process 1 GiB/30s CPU/60s wall:

    flock -w 600 "$SHARED_LOCK" bash -c 'ulimit -v 1048576; ulimit -t 30; exec timeout 60s "$@"' _ \
        python -B analyze.py "$BOUND_0695_DELIVERY" "$OUTPUT"

All 30 paid pairs and old formula input grants match the
previous bound native summaries. No old raw events were read
or copied. The growth table is pure formula arithmetic and
not a native benchmark. Frozen before comparison: FREEZE.md,
SHORT-FORM.md, TIGHT-FORM.md, analyze.py. Analysis results
are in COMPARISON*.json/CSV and GROWTH.csv.

The supplemental SquareFineLocal check passed. The two candidate full fine-join modules are .lean.txt files and are not part of the verified closure.
