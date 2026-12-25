T is the lead's scratch directory, P its pell-helper folder, and LOCK the shared build slot. Exact bound Pell new-file sections were staged from proofs-joined E3/03 and E4/02 (no unbound E4 core required by own pure proofs). The exact E4 data graph is separately extracted from e4/02 and its SHA checked by gen-shape.py/pell-model.py.

    python -B gen-shape.py "$EXACT_GRAPH" PellShape673.lean
    python -B pell-model.py "$EXACT_GRAPH"

The 8 radicands and expected result were frozen before model execution. Pure Lean modules build in dependency order, core-only Lean4.34, address-space cap 8 GiB, timeout 100s each, single shared slot max wait 180s; actual toolchain supplied by owner. No previous E4 olean imported.

    export LEAN_PATH="$P/olean:$P"
    flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; timeout 100s "$@"' bash "$LEAN" -j1 -s65536 -o "$P/olean/PellLedger673.olean" PellLedger673.lean

Repeat serially for PellWidth673, PellTariffs673, PellShape673, PellCaps673, PellLocal673 when preceding dependencies are kernel checked. Logs record success or failure; no cap outcome counts as a proof. No actual E4 run, no compiled/Windows claim.
