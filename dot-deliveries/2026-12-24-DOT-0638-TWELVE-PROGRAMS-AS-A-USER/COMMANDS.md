# Exact bounded replay (Linux user trial)

Q is absolute card packet root with the 427 exact bound paths under Q/inputs; D this delivery; W a new empty scratch; LOCK one shared heavy job lock. Check INPUT_BINDINGS and all shards (SHA/bytes/commit) first. The first/ texts are the sealed page-only originals; do not edit them before replay. Tool source from the exact public written-form branch was read only after freezing all12.

    mkdir -p "$W/tree/reference" "$W/tree/compiler/m2" "$W/docs" "$W/empty"
    cp -a "$Q/inputs/reference/ocaml" "$W/tree/reference/"
    cp -a "$Q/inputs/compiler/m2/editions" "$W/tree/compiler/m2/"
    cp "$Q/inputs/.gitattributes" "$W/tree/"
    for p in "$Q"/inputs/cloud-deliveries/2026-12-24-last-lines-four/series/[1-8]-*.patch; do
      (cd "$W/tree"; git apply --check --include='reference/ocaml/**' --include='compiler/m2/editions/**' "$p"; git apply --include='reference/ocaml/**' --include='compiler/m2/editions/**' "$p")
    done
    flock -w 180 "$LOCK" timeout 150 python -B "$W/tree/reference/ocaml/linux-quickstart.py" "$W/ref-build" build
    TOOL="$Q/inputs/cloud-deliveries/2026-12-24-written-form/tool/loomtext.py"
    for group in first changes reader; do
      python -B "$D/run-trial.py" "$W" "$TOOL" "$D/$group" "$W/$group-results.jsonl" "$LOCK" "$W/docs/$group"
    done
    python -B "$D/run-manual.py" "$W" "$D/run-trial.py" "$TOOL" "$D/manual" "$LOCK" "$W/manual-results.jsonl"
    python -B "$TOOL" price "$D/first/08-first-multiple.loom"

Replay uses one lock per doc+ordinary reference launch. Tool subprocess 30s timeout and 4GiB VAS; reference 60s timeout, 4GiB VAS, cap128MiB stdout, 8MiB line, 1MiB stderr, lock wait180s. Quickstart build internal1GiB and overall150s capped. Fresh exact final E4 scope applies eight named patches, legitimate whitespace fixture warning, no source fallback. Built reference OCaml4.14.1 regular Linux List compatibility module only; executable SHA256 72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8. All18 source locks raw + regular rechecked, REFERENCE-SOURCES.json.

The doc outputs in docs/ are public resolved source starts (not records), exact tool stdout including LF; manual starts written independently, no graph translation copy. Raw runtime record bytes hashed on the fly and not stored; paid pair independently accumulated while streaming and checked. Result display and totals only in the public ledger. No native compilation, installed run or independent executable check claimed. No 0622 translator available in explicitly bound current card inputs (its public output raw files not listed). That part NOT RUN. No patches to written-form, source or page.

The exact price follow-up commands were individually locked and bounded the same tool way; output source line and indicative aggregates only, no record exposure. paid command NOT RUN. The independent reader's frozen originals were re-run by author; reader did not itself execute. The reader packet used only page and questions, no answer/tool code.
