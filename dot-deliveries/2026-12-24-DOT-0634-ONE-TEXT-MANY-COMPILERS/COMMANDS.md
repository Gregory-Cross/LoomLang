# Replay — exact scoped public inputs, no native image

Set Q to the absolute directory of the 640 bound inputs (Q/inputs), W to a new empty scratch directory, D to this delivery, LOCK to your single shared job-lock path. Check every row of INPUT-nn.json at the exact full commit/hash/length first. No missing-source workaround. PATH includes existing official OCaml 4.14.1 and GCC 14.2.0 on qualified Linux. Scripts read before running, no user PC or installed claim.

```sh
mkdir -p "$W/tree/reference" "$W/tree/compiler/m2"
cp -a "$Q/inputs/reference/ocaml" "$W/tree/reference/"
for p in runtime machine editions; do cp -a "$Q/inputs/compiler/m2/$p" "$W/tree/compiler/m2/"; done
cp -a "$Q/inputs/examples" "$W/tree/"
cp "$Q/inputs/.gitattributes" "$W/tree/"
for p in "$Q"/inputs/cloud-deliveries/2026-12-24-last-lines-four/series/[1-8]-*.patch; do
 ( cd "$W/tree"
   git apply --check --include='reference/ocaml/**' --include='compiler/m2/editions/**' --include='compiler/m2/machine/**' --include='compiler/m2/runtime/**' --include='examples/**' "$p"
   git apply --include='reference/ocaml/**' --include='compiler/m2/editions/**' --include='compiler/m2/machine/**' --include='compiler/m2/runtime/**' --include='examples/**' "$p" )
done
python -B "$D/plan.py" "$W"
cmp "$W/PLAN.json" "$D/PLAN.json"
flock -w 180 "$LOCK" timeout 150 python -B "$W/tree/reference/ocaml/linux-quickstart.py" "$W/ref-build" build
sha256sum "$W/ref-build/evaluator"
python -B "$D/reference.py" "$W" "$LOCK" "$W/ref.jsonl"
python -B "$D/syntax.py" "$W" "$Q" "$LOCK" "$W/syntax.jsonl"
```

Quickstart's exact regular stage source locks (18 raw and staged) verified, List compatibility module unchanged from bound script, build internal 1GiB VAS, timeout150s total. Individual reference captures 4GiB VAS, 60s timeout, 512MiB output, 8MiB line, 1MiB stderr; one slot per launch with 180s lock wait. Individual syntax-only checks 4GiB VAS/30s, same lock. Reference whole bytes streamed, not persisted; output SHA/aggregate declared. No raw stderr bodies. R1 ledger's bytes are explicitly **input bytes** due to metadata overwrite; R2 fixes and remeasures exact same starts, unaffected digest/line/ending/paid fields identical.

No full compiler source is available: compiler/m2/integration/child.c absent and patch3 changes its existing lines; compiler/m2/machine/call_twins.py absent, mandatory import in a1_emit.py. Neither appears in this card's direct path/hash table. Neither recovered from prior task scratch nor substituted. Scope of patch application excludes unrelated compiler directories and missing child path. The actual final whole compiler chain, native image, ordinary C record comparison, O-level optimizer machine code and timing NOT RUN. Available syntax-only checks use exact source concatenation as bundle code specifies (only known five units), no emitted program or child. No full-text test/qualification. 
