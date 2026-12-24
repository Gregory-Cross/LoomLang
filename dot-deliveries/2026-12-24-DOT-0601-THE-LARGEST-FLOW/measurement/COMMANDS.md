Reproduction from card's exact bound inputs only. Python -B keeps no bytecode in package. Rebuild E4 in owned temporary directory using stage shell: applies only reference/ocaml hunks from final eight-patch series, no fuzz, source-lock check, official OCaml4.14.1. Use one shared build/run slot; set paths appropriately on a fresh machine. Never bypass the lock. 4GiB VM/60s per evaluator child, 512MiB stream and 1MiB single-line limits; quickstart build own1GiB/64MB file cap; outer120s. Stream records into SHA256/paid/hash only; no raw public output.
~~~sh
python -B generate.py
python -B panel.py freeze
python -B panel.py finder
work=$(mktemp -d)
./build-e4.sh "$work"
export EVALUATOR601="$work/eval4/evaluator"
python -B panel.py run
python -B faults.py freeze
python -B faults.py run
~~~
The initial R1 graph had inherited E4 admission refusal; preserve ledger PANEL-R1-REFUSED.jsonl and original source byte hashes. R2 exact source repair and panel corpus frozen separately; do not conflate runs. Panel resumes by family/size/arm, defers if shared lock exceeds180s; stop larger per family/arm after first incomplete, no retuning.
Lean official 4.34.0, -j1 -s65536, 8GiB AS,120s per child, one slot. CACHE-BINDINGS lists 14 exact source+cached object identities checked against bound 0591/0585/last-lines-four; actual proof modules built in order Program, Math, Meaning, Raw, Typed, MainRaw, Balance, Whole. Independent program identity uses bound Printer.inc + read_json.py (not author generator), and exact source theorem graph. proof/Dump.lean prints canonical constructor stream; compare with Python read_json.py program.json, retain bytes/hash only. The pure math helper controls use exact Math source, no Loom assumption. Whole folder prior default compat failure is not repaired by this card; new proof extension separate and never an installation claim.
For reproduction, place work scripts, graph JSON files, sample network and cycle certificate together in a card scratch work directory whose sibling inputs and workshop lock/tool path match the staged exact-input layout; adjust paths to the intended shared lock and official executable, not to a different source. OPERATOR NOTE: initial polling lock starvation corrected by blocking same flock/SIGALRM wait cap (see LOCK-RETRY), no bypass. The actual initial sample completed with original polling; remaining panel resumes by key under revised acquisition only.
