# Independent E12 full-cutoff R2

Parent authorized separate rerun with state guard 2,000,000 instead of 600,000; external 4GiB virtual-memory cap and 180s timeout unchanged. Frozen R2 code diff is exactly CAP literal; SHA aa2a003a964b0af0d8f05f4cb69332f8736f5e8c3392320dcf197e0b2dda89ac, freeze manifest reader-E12-R2-freeze.sha256 verified before/after. Original aborted E12 full attempt SHA 1e3addda22e9a7c79b6e333c7a8b3b5ff3c5554d3fd00b30176ca9da4240bd7b and finite W24 JSONL SHA 354a6fe5deb57eeea71c11c34315ac272984823b3c02bbb39b297df76df84321 remain unchanged.

Command: flock loom-workshop-r5/build.lock bash -c 'ulimit -Sv 4194304; timeout 180s python -B q0548/reader_search_r2.py 12 28' > q0548/reader-E12-R2.jsonl

**COMPLETE.** Exit0, all widths1–28 plus final target table. 5,716 distinct integers with minimal excess≤12, 5,432 even; zero strict violations. 7,793,720 visits, peak 693,248 states, summed in-script 28.336754s. No state/VM/time limit hit. W24 original exact map and R2 restricted to width≤24 compare 4,580/4,580 equal, zero additions/removals/differing excess. New exact sorted map TSV (n, excess) reader-E12-R2-map.tsv SHA 41592d11545a7c8966c01dba7900f059b80af49713c2e0c2d152bfe691bcbc57. Full JSONL SHA 0a4f5649448fa3a90b6200c482052ddfc786872010eccf258fd78be343445cad. Lead table not inspected before run; exact map supplied for independent comparison.

The complete finite census covers all targets through width28 within excess≤12 (no required overshoot beyond width28). With the card's finite-cutoff theorem 2E+4, the completed independent enumeration excludes counterexamples for all sizes with bounded excess≤12, subject to theorem and enumeration correctness; unrestricted law still OPEN. No extrapolation to excess≥13 or evaluator/Lean theorem from this run.
