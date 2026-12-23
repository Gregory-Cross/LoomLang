# SOURCE size branches (E3, not E4)
Bound compiler/m2 paths; lines are source positions.
- machine/a1_emit.py:26 and runtime/a1_runtime.c:1579 — 64 simultaneous frame levels including root; attempted non-tail call beyond 64 stops. Test depths 63,64,65,128.
- runtime/m1_nat.c:24–45,76,96,108–116 — decimal conversion base 10^9 chunks; limbs 32 bits, 64-bit accumulation, grouping; test decimal length 8,9,10,18 and widths31,32,33,64,65,128,20000.
- runtime/a1_nat.c:9,31,50,84 — quote size overflow check; ceil width/32 allocation and bit extraction/carry crossing limb. Test corresponding widths, carry/borrow and same/different widths.
- runtime/a1_order.h:37–43 — equal-width versus unequal-width digit read price; compare width32,33 and pairs (32,32),(32,33).
- runtime/a1_records.c:12,18–35,253,574,777 — 4m byte record cap, buffer initial256, geometric growth, combined 8m; record size depends on event/observer; no direct equality between input size and record length.
- runtime/a1_records.c:843–858,875–897,919 — projection limit4m bytes; structural access/depth default derived power-of-two cap; traversal cursor initial16 then doubling. Use nesting 15,16,17,32 and repeated tuple refs; derived defaults not altered.
- machine/a1_emit.py:87,156,173,199 and machine/calls.py:168 — frame/offer/site count cap8m; machine/calls.py:24,752,798 — storage bounds signed64/64 cells and checked accumulation; these large format/host boundaries not exhaustively reached.
- runtime/a1_runtime.c:1089–1100;1248,1270–1277,1362,1388,1406–1411,1439–1467,1485–1495,1525,1573,1599,1651–1662 — ticket table and finite work/account/quote/formed/visit/activation/ordinal/retain counters bounded by A1_LIMIT=(2^62)-1 or SIZE_MAX. Cannot exercise counter limits by simply drawing large normal programs.
- machine/a1_bundle.py:115–123 and machine/calls.py:803–834 — frame storage recurrence over DEPTH, bounds depend on actual graph. Probe wide argument lists and nesting separately. 
- machine/launcher.py:42,71,391 — signed pinned executable cap128MiB, stream read/write chunks65536; Linux stand-in does NOT exercise Windows launcher. machine/live_channel.py:12 and runtime/live.c:115 fixed4096 live-line buffer; no live tests in ordinary child lane. machine/record_units.py:34–52 COFF and export columns65536, long-name scan1024, child stream8000000. Windows image and carrier route NOT RUN.
INFERENCE: this is a source inventory of explicit prominent thresholds plus structural dimensions, not exhaustive proof of every path or allocator branch. Size 200 tuple, 40 arguments, 60 names etc. are probes, not specified implementation ceilings. 

## Later source-scan additions (not part of independent reader freeze)
- runtime/a1_runtime.c:408–440 — admitted root path/label/ground walk maximum 100,000, > throws named tool error. NOT RUN near boundary.
- runtime/a1_runtime.c:544–568 — table_size starts 16, doubles until ≥2*count; separately sizes catalogue and handles. Catalogue count threshold NOT RUN (tuple width is not catalogue count).
- runtime/a1_runtime.c:1752 — image node count range 2..8,000,001 and nonzero capacity; NOT RUN at cap.
- integration/child.c:14,55 — offer byte cap 8,000,000; initial dynamic capacity 16 with doubling. Full carrier cap NOT RUN.
- machine/choices.py:189–192 — uncovered rules without unconditional head; choice numbers ≥2^64 refused; rule case reproduced, numeric threshold NOT RUN.
- reference/ocaml/PROGRAM-INPUT.md:10,18,56,68 — 8m document bytes, 64 simultaneous JSON open containers, 100k completed site/scope pairs and call-context evaluations (different from native frame limit); source-documented control dimensions, NOT RUN at these boundaries.
