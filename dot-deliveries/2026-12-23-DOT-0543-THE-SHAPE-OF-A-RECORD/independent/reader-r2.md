# Independent R2 retest: PASS WITH NIT

Same six original frozen hand lines, byte-identical SHA b9f13ce0d088516b06d634c629954e0e1de6aca1838a7340edd3c64665eecf91. Original reader-results.jsonl remains unchanged SHA 6fa5eb4911f89cb3b19e8ff58195a2ee496026f2770d986f43d9e5c67e82ad28. R2 intentionally replaced the prior schema at delivery/E4-schema.json (old freeze's schema hash consequently differs, specimen/freeze/page hashes still match). New schema SHA cc0d40625a8cb97237c99a77a54f08f1867addc6c4a79034fd8e5fd767222f37; checker SHA 231c1dffe5d283c9f2fe3081ab138eeda8c507ca20b9ba15d9cb4c9005ecb7e6. SECOND-FREEZE.md names source-based fix. New read-only prediction frozen prior to run, reader-r2-freeze.txt SHA 1790913716e3638a16e7296dad99041ced66ab245027b182e47760a55cbde78b.

| Line | R1 | Expected R2 | Actual R2 |
|---|---|---|---|
| 1 natural ordinary return | YES | YES | YES |
| 2 linked unmatched compound failure | YES | YES | YES |
| 3 linked interruption, no accesses | YES | YES | YES |
| 4 result + stop | NO | NO | NO |
| 5 linked missing available | NO | NO | NO |
| 6 ordinary stop with illicit natural read | YES | NO | NO |

All six predictions correct; R2 control6 now rejected while 3 healthy projections remain accepted. R2 schema public-projection field private_projection_accesses is conditional on root projection.stop: constant [] if present; array of projection-access if absent. Direct validation against public-projection variant reports line6 "$/private_projection_accesses alternatives: $/private_projection_accesses constant", confirming exact intended new rejection rather than incidental unrelated failure. Line4 also hits that new condition before exclusive outcome (it has both stop and result access), still NO. Whole-root check_line instead reports for lines4/6 "$ alternatives: $ members missing ['report'] extra ['private_projection_accesses', 'projection']" from last unrelated pre-entry variant. This is a diagnostic nit: discrimination by kind or most informative alternative would make a generic shape checker easier to debug; no false decision in this panel.

Retested with same Python check_line import/load loop, no specimen or schema edits. R2 digest-only reader-r2-results.jsonl SHA 05200e6053a1ce8e84a0977ce119c630dd7d25d0e1e90ccfc95ed813bd2770f7. Six handcrafted line shapes only; no underlying run/context/canonical archive semantics or evaluator claim. Other R2 conditional changes not challenged by these projection examples.
