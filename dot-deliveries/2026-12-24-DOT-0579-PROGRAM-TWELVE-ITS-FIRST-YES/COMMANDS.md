# Reproduction and scope

Inputs verified before use from the card's staging: 563 exact named public files plus 250 manifest members (97 workshop, 153 prior card), each length/SHA-256. INPUT_BINDINGS.json lists ordered line shards of the single full manifest, reconstruction hash, length, per-shard lengths and hashes. The source-matched previous card's exact 0573 program Lean generation is preserved as two named source pieces; concatenate in order Program.lean.part1 then Program.lean.part2. Its SHA256 is ab1f8bdbe7103cb65e7ebc662ad76eec3376bbfd6ffc484e543b4cb7b94667be. The prior 0573 source identity/independent JSON dump binding is inherited (same program.json exact SHA); not regenerated/retested against source reader on 0579. Do not copy previous failed/superseded Lean proofs into the new package.

Current proof imports match bound 0573 final source members byte-for-byte. 43 rows of CACHE-BINDINGS.tsv list source and local compiled object hashes: previous 12 core modules from exact q0528 fresh-after cache, bound Meaning/Reading source postimages checked against exact prime-proof patch01, and 29 0573 final generated/proof modules. Base core source and cache hashes agree with 0573 cache manifest; actual source matching for 0573 compiled objects checked against exact 0573 member hashes, local object hashes recorded here. No unlisted project source was used. No unrelated patch-chain installation/build or native OCaml/C run. Lean object files not published.

The 0579 cloud scratch command wrapper sets LEAN_PATH to card-local exact imported object tree followed by the prior exact source-matched core cache, then obtains the shared flock for one run. All new checks use official Lean4.34.0, core Init only (and bound Loom), -j1 -s65536; virtual memory cap 8 GiB, per-run timeout 180s and lock wait 180s. The math-author preliminary proof runs independently used -j1 -s8192 and 4GiB / 120s, shared slot.

Shell recipe for each check from card scratch:
    export LEAN_PATH="$card/olean:$previous_exact_core/olean"
    flock -w180 "$shared/build.lock" bash -c 'ulimit -v 8388608; time timeout 180s "$@"' _ "$lean" -j1 -s65536 -o "$card/olean/Shelf/Poly/$module.olean" "$card/work/Shelf/Poly/$module.lean"

In dependency order, compile the 0579 modules:
  EisenLower EisenValue EisenClaim EisenDiv ShiftShape EisenRun RawEisen MathGauss Shift EisenTheorem FaultsMath
Audit declarations with Audit0579.lean (no -o necessary). Audit output is diagnostic of all theorem axioms; only permitted standard axioms and axiom-free declarations are accepted. Intermediate failed elaboration logs may report temporary sorryAx; those attempts did not produce accepted proofs. Do not publish cached objects.

Actual mutation panel: run make-mutants.py from the card's delivery directory while the exact reconstructed Program.lean is at work/Shelf/Poly/Program.lean; it asserts the original hash and unique literal matches; compare the regenerated MutationPanel.lean to the included final copy. Run it in the same wrapper (no -o) to execute actual Lean model runFor, schedule none, 100000 model step cap, W=C=1,000,000 except three allowance controls. No raw trace emitted, only outcomes, paid and event count. Actual model runs are not kernel proofs of every finite computation; independent mathematically explicit FaultsMath witnesses are kernel theorems. No required physical compiler/admission or byte-stream comparisons on this card.

Timing logs record real time inside the shared lock (not slot waits); virtual memory cap, not sampled peak RSS. Failed attempts listed separately, never counted as proofs. All outputs safe public source/proof logs, no user private records or paths.
