# Replay frozen shortest-path certificate evidence

SOURCE: bound 0302 workshop and 0330 matching example, exact card base E3 EDITION. The actual regular reference evaluator Linux ELF SHA-256 `c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad` from restored 0302 toolchain (OCaml4.14.1, GMP6.3.0, Zarith1.13, GNU m4 1.4.19; exact regular tree and prior Linux compatibility shim, no evaluator source edit here). Old regular a3b-pair wire naming is what ran, not conformance to later draft names or descriptor. Run on Linux by Dot, never an installed or accepted Loom run. Check exact output binding hashes, read scripts and copy the complete packet to writable new scratch. No existing project file needs editing. The checker utility compiler and tariff model are adapted from the bound 0330 source, new shortest-path logic from this card.

Set absolute `EVAL` to rebuilt evaluator, `LOCK` to the existing shared native build lock (standalone machine use its own lock), `DESKLOCK` to the desk check lock. Before running, verify evaluator hash and all file SHA. In a fresh scratch copy:

```bash
sha256sum "$EVAL"
ulimit -v 1048576
python3 -B checker.py > regenerated-program.json
cmp regenerated-program.json PROGRAM.json
python3 -B fixtures.py > regenerated-panel.json
cmp regenerated-panel.json PANEL.json
python3 -B model-run.py "$DESKLOCK" model-all.jsonl
mkdir records-replay
python3 -B replay.py "$EVAL" "$LOCK" model-all.jsonl main native-main.jsonl records-replay
python3 -B replay.py "$EVAL" "$LOCK" model-all.jsonl scale native-scale.jsonl records-replay
```

Model uses exact row charges and separately checks static event-bound derivation. Finite primary model uses sufficient funds; scale probes under ten-million work, 20s per model probe. `model-run.py` preserves failing quote's required work prefix, not an actual paid price. `replay.py` purchases each completed priced case using its exact W/C predicted grant, revalidates exact start SHA, compares actual result and sum/event count. Ordinary observer, one native child at a time, one shared lock per bounded group (~4.5 active seconds or at most100 cheap starts, release after any slow child), memory cap1GiB per child, 5-second child timeout and 128MiB stdout/stderr cap, total active budget300s main/120s scale. Child failures/caps, timeouts and unlaunched model over-budget offers are separate statuses, not passes. A capped raw trace is hashed but not interpreted as a completed proof; paid totals unknown. Both phases append each actual row before continuing. Source model grid ladder 16..8192 then binary bracket, native affordable grid plus largest measured fit, not all binary probes. Program does not alter limits in response to observed results.

`RUNS-INDEX.json` lists exact JSONL chunk paths and SHA/byte lengths plus aggregate original stream hashes. Concatenate chunks in listed order into fresh scratch to recreate model/native ledgers. Per-row exact document SHA, raw stream SHA/length and terminal evidence. `examples/RECORDS.json` contains exact compressed stdout/stderr raw sample hashes and original input JSON. Concatenate base64-decoded gzip chunks in listed order, verify compressed hash, decompress, verify raw hash and length. Not all large or cap raw streams retained in publication; exact starts are reproducible from the panel/source and model grants, exact original hashes retained. Reader independent graph inputs, frozen hand deductions and actual terminal metadata in `reader/`; exact 10 reader start JSON files included. Reader original runner is provenance and uses its original relative workspace layout; portable replay may execute supplied start JSON directly using counted stdin and same profile/16MiB, 1GiB, five-second, shared-lock bounds (do not modify inputs). External machine/Windows builds not run.
