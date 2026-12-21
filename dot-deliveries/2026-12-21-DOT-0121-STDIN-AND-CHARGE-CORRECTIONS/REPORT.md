# 0121: stopped-stdin and arithmetic charge corrections

**SEALED for bounded desk author evidence.** No compiler, launcher, runtime, specification, contract or installation changed. Both corrected checks passed generation and a separate read-only byte replay. The source pin is LoomLang `928720a550f0a51cc93b88a417163b16562f5a94`.

## Stopped stdin (0101)

**SOURCE.** `compiler/m2/machine/launcher.py:110–113,310–322,353–362`: the stock writer must join the sender, require no send error and an exact count with EOF, and verify the transferred digest before assigning `completed_process`. More capture checks intervene before that assignment. Cleanup then records `final` from observed worker termination and snapshots the other send fields. A stopped primary status does not undo earlier field assignments (`:120–138`).

**INFERENCE.** Nine prior matrix rows supplied `completed=same` and exact bytes but at least one false marker. They are excluded writer shapes under the stated fixed-wire premises. False `final` contradicts the earlier required successful join; with `final=true` and an exact count, false `EOF` contradicts the earlier EOF conjunct. On bad bindings the join still comes first when `final=false`; within the joined-sender gate, no error and exact count precede EOF, and the digest comparison is later. The old annotations fail at zero-based rows **12, 15, 18, 24, 27, 30, 36, 39 and 42**.

**SOURCE (this desk run).** All 60 original comparer inputs and results are unchanged. Each of nine matched controls removes only `completed`. The stopped comparer uses the spawn identity as the default (`compiler/m2/a1_compare.py:462–465`), so each still gives cleanup PASS with the row withheld and no first difference. The writer's completion premise is now absent; this removes the specific contradiction, not the need for evidence of reachability. See [stdin report](stdin/REPORT.md) and [run log](stdin/RUN.log).

## Charge frontier (0102)

**SOURCE / INFERENCE.** For the Sub(7,2) work refusal, the quote allows widths 1–3 and construction grant 3 maps each to zero. The source projects the endpoints and emits a set singleton when they coincide (`compiler/m2/development/a1_charge.py:21–39`). The old negative used the malformed one-endpoint `{"interval":[0]}`. The corrected negative uses the well-formed, noncanonical `{"interval":[0,0]}` against `{"set":[0]}`. They denote the same singleton.

**SOURCE (this desk run).** With the full row held fixed except that encoding, the exact checker refuses at `deficit_image`; removing only exact representation comparison for that field makes the same comparison accept. The canonical singleton accepts in both modes. The original interval-interior fault still refuses at `possible_widths`, and a version isolating its deficit field still refuses with that representation comparison disabled. All 14 scheduled faults, 480 matrix positions, 2,048 width cases, 400 deficit projections, and four predecessor sequences replayed. The four unaffected positive/schedule files are byte-identical to the public original. See [charge report](charge/REPORT.md) and [run log](charge/RUN.log).

**OPEN (historical provenance).** The earlier claim of a separate root cross-check remains an author assertion. The sealed public 0102 files do not supply a separately attributable command, bound and output for that run. The captured commands there belong to the portable author checker; this packet does not grant independent credit or retrofit that provenance.

## Evidence boundary

The [errata](ERRATA.md) maps all prior public members to their current disposition. [Input bindings](INPUT_BINDINGS.json) list the exact public files at each commit. [Output bindings](OUTPUT_BINDINGS.json) seal this packet. No actual launcher, C adapter, production or native process, old sparse comparison, historical reference capture, or installation was run. The diagnostic comparisons are not changes to the project comparer or runtime.
