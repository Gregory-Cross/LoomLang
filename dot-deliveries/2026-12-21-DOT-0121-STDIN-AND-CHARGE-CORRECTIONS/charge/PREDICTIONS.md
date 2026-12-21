# 0121 arithmetic charge predictions

The two desk models and the public 0102 schedule retain 2,048 arithmetic instances (50 width groups), 400 deficit projections, 480 labelled matrix positions, and four two-event sequences. Expect matrix counts 160 work refusal / 160 construction refusal / 80 interrupt / 80 commit; 320 funded scans and 36 repeated numerical-grant positions; the three stopped second events preserve predecessor debit `[28,2]` and prefix `[first]`. The unchanged `FIXTURES.json`, `CHARGES.json`, `WIDTH-DOMAINS.json`, and `WITNESS-SAMPLES.json` must be byte-identical to the corresponding public originals; do not rewrite them.

Fourteen original model faults must still cause a first comparison refusal at the original fields; 13 original mutation records must be unchanged. The one corrected case in that population, `ignore-deficit-collapse`, remains at `deficit_image` with only the bad serialized value replaced. In the Sub(7,2) fixture `[6,"Sub","W-1","D",false]`, quote widths are 1 through 3, raw interval flag 1, and `C=3`. There is no scan. The deficit image collapses to `{0}`. Refusing a malformed one-endpoint interval does not test the requirement being examined. Use the well-formed but noncanonical representation `{"interval":[0,0]}` versus the required `{"set":[0]}`.

| Comparison input | Exact comparer | Same comparer with only exact Sub deficit encoding disabled |
|---|---|---|
| Canonical singleton (unchanged positive) | Accepts | Accepts |
| Corrected degenerate interval, same complete row except deficit encoding | Refuses at `deficit_image` | Accepts |
| Original interval-as-endpoints fault (Sub(8,7), `C=0`) | Refuses first at `possible_widths` | Refuses first at `possible_widths` |
| Only that fault’s deficit field, keeping all other fields exact | Refuses at `deficit_image` | Refuses at `deficit_image` |

The diagnostic comparison still checks well-formedness and the full finite member set, including interior points; it does not just skip the field. All other fields remain exact. The positive and both versions of the interval-interior contrast are needed to isolate what the corrected negative establishes. The comparison floor is this desk checker; these are not implementation changes or statements about a native detector's first guard.

Cap: one serial stdlib process per command, 1 GiB virtual memory, 30 seconds wall time, 524,288 bytes per data file (32,768 bytes for the fixture), 2,048 width cases, 480 main positions, 4 sequences within the 12-sequence/3-step limits, 14 scheduled faults and 4 targeted comparison controls built from existing rows. C, native, reference, existing project harness and installation all NOT RUN.
