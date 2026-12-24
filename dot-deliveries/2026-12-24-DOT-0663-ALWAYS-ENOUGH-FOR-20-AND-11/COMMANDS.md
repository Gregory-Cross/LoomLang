Use only explicit named staged public inputs after checking lengths/hashes in INPUT_BINDINGS shards. Copy base E3 and E3-shelf into fresh scratch, bound 0650 program13/proofs into code, bound 0646 Close646.lean into code, plus supplied Rounds/Weight2 and author proof sources. Empty olean directory; build.py recursively resolves exact imports. No unbound sources, no Git writes. One shared slot per module, 600s acquisition, 300s execution, 8GiB VAS, -j1, -s65536; Lean4.34 core.
```
python3 -B build.py "$WORK" "$LEAN434" "$LOCK" Weight2 Allowance13_646
python3 -B build.py "$WORK" "$LEAN434" "$LOCK" Short13 Common663 Weight663 Graph13_646
python3 -B build.py "$WORK" "$LEAN434" "$LOCK" Graph11_663 Price11 Reader11 Panel11_0 Panel11_1 Panel11_2 Panel11_3 Panel11_4
python3 -B build.py "$WORK" "$LEAN434" "$LOCK" Price13_663 Panel13_0 Panel13_1 Panel13_2 Panel13_3 Panel13_4
python3 -B build.py "$WORK" "$LEAN434" "$LOCK" Tariff11
python3 -B build.py "$WORK" "$LEAN434" "$LOCK" Short13Short
```
Graph JSON copies graph13.json and graph11.json from exact public examples in code folder. R0 price11 and tariff11 source preserved, R1 final. Alternate root uses same declarations in different proof modules; do not import old and alternate roots into one Lean file simultaneously. For pure arithmetic use allow11.py, allow11_r2.py against exact graph11 file; compare13.py, respective panel11.py/panel13.py generation, price_model.py against exact public program JSON and frozen PANEL file; check_panel.py compares public logical values and exact pairs in Lean logs to model. These scripts use no arbitrary eval or captured internal records. Native reference builder and installed command NOT RUN. No added command registration.
