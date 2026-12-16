# FC/O1 author evidence

**SOURCE:** Linux x86-64 native regular images. All 12 before suite records match the installed runner’s recorded stdout identity; the after image is byte-identical by invocation in exit, stdout and stderr in all 888 purchases. This includes FC21 (all 132 B16 purchases, 66 documents). Both captures use the installed suite’s argv population.

| Installed suite | Purchases | Before recorded identity | After vs before |
|---|---:|---|---|
| add-grid | 36 | match | identical |
| b13 | 72 | match | identical |
| b13-author | 32 | match | identical |
| b14 | 86 | match | identical |
| b15 | 84 | match | identical |
| b16 | 132 | match | identical |
| b2 | 36 | match | identical |
| b3 | 56 | match | identical |
| b4 | 82 | match | identical |
| b6 | 76 | match | identical |
| b8 | 102 | match | identical |
| baseline | 94 | match | identical |

**SOURCE:** FC-SPEC R1 EXPECTED, O1 EXPECTED-O1 and the two reviews define the expectations below. Compare detailed predicates and their 367 recorded checks in the regular archive’s comparison.json, semantic.json and raw indexes. FC37 is judged on O1’s new after column; the malformed FC38 still fails at form. “Derived byte witness” denotes comparison with a precisely predicted or shortened witness, not merely an exit-code pass.

| Control · observer when expanded | Expected after | Actual exit | Actual stdout bytes | Actual first diagnostic |
|---|---|---:|---:|---|
| FC01 | admission: /signatures/f0/parameters/1/sort/1: expected string | 2 | 0 | admission: /signatures/f0/parameters/1/sort/1: expected string |
| FC02 | admission: /signatures/f0/parameters/1/sort/2/0/1: expected string | 2 | 0 | admission: /signatures/f0/parameters/1/sort/2/0/1: expected string |
| FC03 | admission: /signatures/f0/parameters/1/sort/1: expected string | 2 | 0 | admission: /signatures/f0/parameters/1/sort/1: expected string |
| FC04 | id-base.out | 0 | 1105 | none |
| FC05 | admission: /signatures/f0/parameters/1/sort/2/0/1: expected string | 2 | 0 | admission: /signatures/f0/parameters/1/sort/2/0/1: expected string |
| FC06 | literal-base.out | 0 | 1105 | none |
| FC07 | admission: /signatures/f0/parameters/1/sort/2/0/1: forward parameter reference | 2 | 0 | admission: /signatures/f0/parameters/1/sort/2/0/1: forward parameter reference |
| FC08 | admission: /sorts/s8/indices: expected position | 2 | 0 | admission: /sorts/s8/indices: expected position |
| FC09 | admission: /program/nodes/n9/2: wrong array length | 2 | 0 | admission: /program/nodes/n9/2: wrong array length |
| FC10 | admission: /store/0/1/end/kind: invalid end for account | 2 | 0 | admission: /store/0/1/end/kind: invalid end for account |
| FC11 | admission: /store/0/2: wrong array length | 2 | 0 | admission: /store/0/2: wrong array length |
| FC12 | admission: /common/slice: expected slice 1 | 2 | 0 | admission: /common/slice: expected slice 1 |
| FC13 | id-base.out | 0 | 1105 | none |
| FC14 | nesting bound reached (reader tool limit) at byte | 2 | 0 | nesting bound reached (reader tool limit) at byte 3057 (/program_id/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0/0) |
| FC15 | admission: /sorts/s8/indices: position outside local tool range | 2 | 0 | admission: /sorts/s8/indices: position outside local tool range |
| FC16 | id-base.out | 0 | 1105 | none |
| FC17 | admission: /program/nodes/n2/0: unsupported occurrence | 2 | 0 | admission: /program/nodes/n2/0: unsupported occurrence |
| FC18 | admission: /membership_tests/s0/contract: unsupported test contract | 2 | 0 | admission: /membership_tests/s0/contract: unsupported test contract |
| FC19 | admission: /manifest_qualifications/r42: manifest qualification | 2 | 0 | admission: /manifest_qualifications/r42: manifest qualification |
| FC20 | admission: /sorts/s8/account/kind: unknown literal account | 2 | 0 | admission: /sorts/s8/account/kind: unknown literal account |
| FC22 | as before | 0 | 1242 | none |
| FC23 | byte-identical to FC22's stdout: the evidence copies only the six known record members | 0 | 1242 | none |
| FC24 | admission: /store/0/1/counted: reserved name | 2 | 0 | admission: /store/0/1/counted: reserved name |
| FC25 | admission: /store/0/1/reading: reserved name | 2 | 0 | admission: /store/0/1/reading: reserved name |
| FC26 | admission: /store/0/1/id: reserved name | 2 | 0 | admission: /store/0/1/id: reserved name |
| FC27 | admission: /store/1/1/role: reserved name | 2 | 0 | admission: /store/1/1/role: reserved name |
| FC28 | admission: /store/0/1/locator/visit: expected array | 2 | 0 | admission: /store/0/1/locator/visit: expected array |
| FC29 | admission: /store/0/1/locator/visit/0: expected natural | 2 | 0 | admission: /store/0/1/locator/visit/0: expected natural |
| FC30 | as before: a refused report | 0 | 1181 | none |
| FC31 | as before | 0 | 1253 | none |
| FC32 | admission: /membership_tests/s/test: missing field | 2 | 0 | admission: /membership_tests/s/test: missing field |
| FC33 | as before | 0 | 1242 | none |
| FC34 | admission: /signatures/f/parameters/0/sort/0: unsupported resolved sort | 2 | 0 | admission: /signatures/f/parameters/0/sort/0: unsupported resolved sort |
| FC35 | admission: /program/rule: expected object | 2 | 0 | admission: /program/rule: expected object |
| FC36 | admission: /context: expected array | 2 | 0 | admission: /context: expected array |
| FC37 | refused at b, ctx.i, empty public inventory/profile | 0 | 1084 | none |
| FC37/record | refused at b, ctx.i, empty public inventory/profile | 0 | 1167 | none |
| FC38 | admission: /program/nodes/z/1: invalid natural literal | 2 | 0 | admission: /program/nodes/z/1: invalid natural literal |
| FC39 | admission: /start: slash in key field | 2 | 0 | admission: /start: slash in key field |
| FC40 | as before: a refused report | 0 | 1181 | none |
| O1L/record | refusal at b, no partial profile/body | 0 | 1037 | none |
| O1L/report | refusal at b, no partial profile/body | 0 | 954 | none |
| O1B/record | byte-identical to before | 0 | 1798 | none |
| O1B/report | byte-identical to before | 0 | 1345 | none |
| O1P/record | byte-identical to before | 0 | 1595 | none |
| O1P/report | byte-identical to before | 0 | 1282 | none |
| O1A/record | byte-identical to before | 0 | 1037 | none |
| O1A/report | byte-identical to before | 0 | 954 | none |
| O1S/record | refusal at b, no partial profile/body | 0 | 1037 | none |
| O1S/report | refusal at b, no partial profile/body | 0 | 954 | none |
| O1N/record | refusal at b, no partial profile/body | 0 | 1037 | none |
| O1N/report | refusal at b, no partial profile/body | 0 | 954 | none |
| O1C/record | refusal at b, no partial profile/body | 0 | 1037 | none |
| O1C/report | refusal at b, no partial profile/body | 0 | 954 | none |
| O1I/record | byte-identical to before | 0 | 2851 | none |
| O1I/report | byte-identical to before | 0 | 1920 | none |
| O1T/record | byte-identical to before | 0 | 3107 | none |
| O1T/report | byte-identical to before | 0 | 2135 | none |
| O1E/record | refusal at z, private order preserved | 0 | 2713 | none |
| O1E/report | refusal at z, private order preserved | 0 | 1894 | none |
| later-local-dependent/report | hold both/local mapping; exact O1A-equivalent stream | 0 | 954 | none |
| later-local-dependent/record | hold both/local mapping; exact O1A-equivalent stream | 0 | 1037 | none |
| later-result-dependent/report | keep later profile and row, omit only membership; derived exact byte witness | 0 | 1345 | none |
| later-result-dependent/record | keep later profile and row, omit only membership; derived exact byte witness | 0 | 1798 | none |
| empty-before-forward/report | hold y; do not evaluate its later local; exact O1A-equivalent stream | 0 | 954 | none |
| empty-before-forward/record | hold y; do not evaluate its later local; exact O1A-equivalent stream | 0 | 1037 | none |
| forward-before-empty/report | reached forward-reference error | 2 | 0 | admission: /signatures/f/parameters/1/sort/1/0/sort/2/0/1: forward parameter reference |
| forward-before-empty/record | reached forward-reference error | 2 | 0 | admission: /signatures/f/parameters/1/sort/1/0/sort/2/0/1: forward parameter reference |
| earlier-awaiting/report | earlier no-decision at z; derived byte witness / shortened control | 0 | 1921 | none |
| earlier-awaiting/record | earlier no-decision at z; derived byte witness / shortened control | 0 | 2760 | none |
| earlier-awaiting-short/report | earlier no-decision at z; derived byte witness / shortened control | 0 | 1921 | none |
| earlier-awaiting-short/record | earlier no-decision at z; derived byte witness / shortened control | 0 | 2760 | none |

**SOURCE:** Supplemental author tests: 79 extra edge cases passed. The native probe replay gave one pass at every parsed B16 document on all 132 purchases, plus 47 passes and 24 path-bound failures over 72 supplemental invocations. FC14 stopped in the parser, before any form event. B16 stdout is unchanged; 76 indexed probe sequences reordered beyond the new form event, but the original event/detail multisets were preserved. The two raw streams and exact observable checks are indexed in the probe archive.

**SOURCE:** Independent private cross-check re-read the complete spec, addendum and reviews against this exact one-file diff, ran 398 own capped invocations using the produced images, checked all 888 regular raw captures and independently reconstructed both probe sources. PASS for packaging; those runs do not substitute for a team review/rebuild.

**SOURCE — NOT RUN:** The recorded Windows / MinGW build and Windows executable/lock reseal were not run from Linux; no builds or writes on acer1. The production runner and probe site tables still bind the old edition. Changed-mode production source-gate acceptance was not run against newly team-rebound artifacts. The Linux probe remapping is separate author evidence. No test or review here confers adoption or qualification.
