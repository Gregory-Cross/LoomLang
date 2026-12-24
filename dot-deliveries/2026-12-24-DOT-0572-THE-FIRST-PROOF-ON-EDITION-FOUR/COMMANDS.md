# Reproduce the author checks (Linux)

Card's base and cloud inputs must be fetched at exact pins and SHA-256 checked
first. INPUT_BINDINGS.json + five shard files bind all 799 individual records.
In scratch, copy bound reference/lean/E3 files; apply the Lean E3 path projection
of three-installs in card order, omitting 04. Apply eight edition-four-final
series patches to the E4 edition and Lean paths only (no other files, no install
scripts, no compiler or PC changes). Stage the named prime-proof 01/03 patches
for Shelf.Meaning, Reading and Prime; source matching for E3 cached dependencies
in E3-CACHE-BINDINGS.tsv. E4-STAGE-SHA256.tsv binds staged Lean4 source.

Use Lean 4.34.0 with core only. Actual wrapper q0572/work/lean.sh:
one shared lock, file wait 180s, -j1 -s65536, virtual 8 GiB and 120s per module.
Compile E4 in dependency order from staged reference/lean/E4:
Borrow, LoomE4.Value, Program, Price, Run, Width, Total, Allowance, Refused,
Admission, Rules. These are all a fresh E4 build; Borrow elaborates the exact
earlier E3 text in the new namespace, not using its old theorems as axioms.
Use LEAN_PATH for the fresh olean roots. E3 reference cached core and Meaning/
Reading are exact source-bound; the five Prime modules were recompiled.

Compile new e4/Shelf4/Meaning.lean, Reading.lean, Prim.lean, Prime/Program.lean.
Compile exact E3 pure mathematics under Shelf/Prime/Lucas.lean (e3/ copy is
the original bound file). Compile e4/Shelf4/Prime/Arithmetic, Lucas (import
wrapper), Tree, Proved. If replaying E3 equivalence, compile the reference
Prime/Program, Arithmetic, Tree and Proved with old E3 imports, then Bridge and
Audit. PrimitiveControls is standalone kernel checks only.

For the generator:
python -B e4/generate.py <bound 0568 programs/08.json> e4/Generated/P08.lean
(and similarly P10 and P12). To use delivered P12, concatenate the two plaintext
parts in order and hash the result as P12-REASSEMBLE.json. The independent
reader e4/read_json.py generates a flat UTF-8 length-prefixed constructor
encoding. Run each generated Lean file with --run; only exact leading axiom
audit lines are removed before comparing stdout bytes. e4/compare.py does this
for 08,10,12; see generator-compare.jsonl. No author output is reused as
expectation. Three supplemental source graph fixtures names.json (escaped
control stress, not wire admissible), names-page.json (raw UTF-8 page names),
all-ops.json (all seven including shared operand) checked similarly. The
generator accepts extracted resolved graph data rather than a full wire offer.

python -B e4/faults.py <bound 0568 programs/08.json>
runs an independent unmetered source graph interpreter with explicit call-depth
64 and 100k site budget. It is not a native evaluator, price proof, or admission
gate. Output in logs/faults.log. Exact kernel controls in PrimitiveControls.
No native compiler/evaluator, full installation, or PC writes/runs.
