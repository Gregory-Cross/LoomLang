# Replay on Linux by Dot — author evidence

The supplied input tree is arranged by each bound repository path. Verify every row in INPUT-00.json through INPUT-05.json (path, full commit, SHA-256, length) first; none of the unlisted files is required by these commands. Preserve the original input tree read-only.

Set Q to the verified input packet root (its inputs/ contains the exact staged files), D to this delivery, W to a **new** empty scratch root, LOCK to the shared heavy-job lock, LEAN to official Lean 4.34.0, and put OCaml 4.14.1 (including ocamlopt) on PATH. Linux only. One heavy job at a time; no Windows/installation claim.

The evaluator is built from the card's final eight last-lines-four patches; the scope is reference/ocaml and compiler/m2/editions only. The other paths of the proof-install chain were not built as an integrated shelf package; our proofs use the separately bound 0612 RamseyMath file and Lean core, not unlisted imports. The patch operation is on new copies in scratch; check regular source locks and exact regular staged bindings before compilation.

```sh
mkdir -p "$W/tree/reference" "$W/tree/compiler/m2" "$W/lean-src" "$W/olean"
cp -a "$Q/inputs/reference/ocaml" "$W/tree/reference/"
cp -a "$Q/inputs/compiler/m2/editions" "$W/tree/compiler/m2/"
cp "$Q/inputs/.gitattributes" "$W/tree/"
for p in "$Q"/inputs/cloud-deliveries/2026-12-24-last-lines-four/series/[1-8]-*.patch; do
  ( cd "$W/tree"; git apply --check --include='reference/ocaml/**' --include='compiler/m2/editions/**' "$p"
     git apply --include='reference/ocaml/**' --include='compiler/m2/editions/**' "$p" )
done
flock -w 180 "$LOCK" timeout 150 python -B "$W/tree/reference/ocaml/linux-quickstart.py" "$W/ref-build" build
sha256sum "$W/ref-build/evaluator"
python -B "$D/generate.py" "$W/prog"
python -B "$D/panel.py" "$Q" "$W"
for x in scale-new flip malformed scale-old; do
  python -B "$D/run.py" "$W" "$LOCK" "$W/$x.jsonl" --group "$x"
done
```

The quickstart script is the named public source, read before use. It stages 18 regular source files, applies its documented List.find_index/filter_mapi compatibility module (no semantic-language pricing change), then compiles its explicit module order. The quickstart itself employs a 1GiB address-space limit and per-compile timeout120s; the outer build timeout is150s. Each run.py process holds the slot for exactly one observer launch, 4GiB VAS, 60s timeout, 512MiB stdout byte cap, 8MiB line and 1MiB stderr cap. Compare actual completed record total bytes to the independent decimal 200MB criterion. The cap is intentionally above the criterion; incomplete streams are not passing. Every streamed private event is parsed transiently to compare paid cumulative pairs and committed prefixes; no event bodies are retained or published.

Separate Lean checks:
```sh
cp "$Q/inputs/dot-deliveries/2026-12-24-DOT-0612-A-RAMSEY-GRAPH-CHECKED/proof/RamseyMath.lean" "$W/lean-src/"
cp "$D/AnchorEnum.lean" "$D/BaseCatalogue.lean" "$D/GraphEdits.lean" "$W/lean-src/"
for m in RamseyMath AnchorEnum BaseCatalogue GraphEdits; do
  "$D/lean-build.sh" "$W" "$LEAN" "$LOCK" -o "$W/olean/$m.olean" "$m.lean"
done
```

The Lean wrapper uses one thread, 8GiB VAS, 65,536 KiB stack, timeout150s and shared lock wait180s. GraphEdits was independently author-proved using a tighter 4GiB/100s/1024KiB stack cap (see GRAPH-EDITS.md); no extra imported packages. The first AnchorEnum draft had a branch simplification error; R1 source/log are retained, R2 is the successful proof, not an axiom or a skipped goal. The finite catalogue checks use `decide +kernel`, not native_decide. The built regular executable SHA-256 was 72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8; EVALUATOR-SOURCES.json records staged and pre-stage source bindings. All 18 regular locks were independently rechecked after build. There is no requirement that another host's linker produce the same binary bytes. No native C compiler/runtime or visitor GUI was built or run for this card.

The early freeze SHA files retain the exact content hashes; historical local filenames in them are rewritten to delivery-relative logical labels, not new source hashes. Generate/plan/run code stayed fixed after their own respective freezes. Compare program.json, CATALOGUE.json, PLAN.json and CASES.json with the recorded hashes before reproducing runs. Whole stdout SHA and sizes are in the run-ledger files; an unfinished prefix SHA is labelled incomplete, never a whole-record agreement. Public result witnesses are mathematical graph coordinate lists, not private record lines.
