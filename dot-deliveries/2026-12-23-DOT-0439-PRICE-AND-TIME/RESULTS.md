## New panel execution status
SOURCE: 132 primary and 16 reader starts (=148 combined) frozen before any current measurement. First and R1 attempts have zero child-result rows; no evidence an evaluator launch occurred in those attempts, lock wait in bounding measured windows. R2 attempt started 16:55:28 UTC with identical combined order, no changed input bytes or price model, zero rows at normal 180s lock-wait expiry. One final R3 attempt used the separately frozen highest-value 56-case subset in FINAL-INDEX.json, no new inputs or model changes; recorded launch/end/exit in R3-START.utc, R3-END.utc, R3-EXIT.txt. At final tally 2026-12-23T17:01:01.027555+00:00: 56 child-result rows; 92 NOT RUN; statuses {'COMPLETE': 54, 'TIMEOUT': 2}. NOT RUN means no recorded completed child measurement, not normal evaluation refusal; caps and errors are separately named. Whole-panel lock time excluded from per-child measured time. These data cannot establish a universal worst case or timing model. Four-size comparisons are covered only where all four entries completed. RESULTS.tsv lists every frozen start (including NOT RUN), exact raw SHA in RETRY-INDEX.json, individual wall and CPU, W,C and bytes etc. Ratios left blank when W=0 or incomplete. First byte is a startup/admission+serialization proxy, not isolated admission. Full native ledger success not independently expected for every generated start; COMPLETE only verifies process exit0 and parse/terminal record, not semantic equivalence. No native correctness or safety claim based on this timing harness. Conditional W/C arithmetic matched 54 of 54 complete ledger parses; any difference is retained, not tuned.

| Family | size | status | W | C | wall ms | first byte ms | bytes | RSS KiB |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| reader-success-0-7 | 128 | COMPLETE | 2 | 0 | 3.565 | 3.311559000167108 | 3672 | 8084 |
| reader-success-1-7 | 128 | COMPLETE | 2 | 0 | 4.359 | 4.022368000050847 | 3672 | 7992 |
| reader-success-0-9 | 512 | COMPLETE | 2 | 0 | 3.781 | 2.991192000081355 | 3672 | 8000 |
| reader-success-1-9 | 512 | COMPLETE | 2 | 0 | 4.833 | 4.469908000146461 | 3672 | 8000 |
| reader-success-0-11 | 2048 | COMPLETE | 2 | 0 | 3.388 | 3.1107429999792657 | 3675 | 8008 |
| reader-success-1-11 | 2048 | COMPLETE | 2 | 0 | 3.371 | 3.196460000026491 | 3680 | 8008 |
| reader-success-0-13 | 8192 | COMPLETE | 2 | 0 | 4.948 | 4.6047580001413735 | 3675 | 8012 |
| reader-success-1-13 | 8192 | COMPLETE | 2 | 0 | 6.300 | 5.657845999849087 | 3680 | 8012 |
| reader-0-7 | 128 | COMPLETE | 0 | 0 | 3.338 | 3.1873039999936736 | 1571 | 8016 |
| reader-1-7 | 128 | COMPLETE | 0 | 0 | 3.051 | 2.9263520000313292 | 1571 | 8024 |
| reader-0-9 | 512 | COMPLETE | 0 | 0 | 2.955 | 2.8304190000199014 | 1571 | 8024 |
| reader-1-9 | 512 | COMPLETE | 0 | 0 | 3.330 | 3.1335570001829183 | 1571 | 8024 |
| reader-0-11 | 2048 | COMPLETE | 0 | 0 | 2.818 | 2.654732000110016 | 1573 | 8024 |
| reader-1-11 | 2048 | COMPLETE | 0 | 0 | 3.575 | 3.316372999961459 | 1575 | 8024 |
| reader-0-13 | 8192 | COMPLETE | 0 | 0 | 2.505 | 2.3708179999175627 | 1573 | 8024 |
| reader-1-13 | 8192 | COMPLETE | 0 | 0 | 5.332 | 5.002840000088327 | 1575 | 8024 |
| doubled-0-4 | 16 | COMPLETE | 30 | 12 | 6.906 | 2.7511069999945903 | 35002 | 8024 |
| doubled-1-4 | 16 | COMPLETE | 30 | 12 | 4.610 | 2.4251069999081665 | 42490 | 8080 |
| doubled-0-5 | 32 | COMPLETE | 37 | 15 | 4.978 | 2.6474240000879945 | 42955 | 8108 |
| doubled-1-5 | 32 | COMPLETE | 37 | 15 | 6.747 | 4.533010999921316 | 58187 | 8140 |
| doubled-0-6 | 64 | COMPLETE | 44 | 18 | 5.791 | 3.794796999954997 | 50908 | 8192 |
| doubled-1-6 | 64 | COMPLETE | 44 | 18 | 8.579 | 2.606014999855688 | 81628 | 8240 |
| doubled-0-7 | 128 | COMPLETE | 51 | 21 | 8.255 | 4.928411000037158 | 58861 | 8384 |
| doubled-1-7 | 128 | COMPLETE | 51 | 21 | 7.377 | 2.9164059999402525 | 120557 | 8392 |
| pre-pad-12500 | 12500 | COMPLETE | 0 | 0 | 4.391 | 4.252090999898428 | 1579 | 8776 |
| pre-decimal-12500 | 12500 | COMPLETE | 0 | 0 | 1231.596 | 1231.0170809998908 | 1587 | 12300 |
| pre-many-pool-12500 | 12500 | COMPLETE | 0 | 0 | 4.139 | 3.9826899999297893 | 1589 | 8776 |
| pre-dead-defs-12500 | 12500 | COMPLETE | 0 | 0 | 8.297 | 8.142388000123901 | 1591 | 8776 |
| pre-pad-25000 | 25000 | COMPLETE | 0 | 0 | 3.563 | 3.3873590000439435 | 1579 | 8776 |
| pre-decimal-25000 | 25000 | COMPLETE | 0 | 0 | 4392.271 | 4391.166895999959 | 1587 | 16024 |
| pre-many-pool-25000 | 25000 | COMPLETE | 0 | 0 | 6.503 | 6.2053730000570795 | 1589 | 8776 |
| pre-dead-defs-25000 | 25000 | COMPLETE | 0 | 0 | 5.019 | 4.8812560000897065 | 1591 | 8776 |
| pre-pad-50000 | 50000 | COMPLETE | 0 | 0 | 3.029 | 2.8925960000378836 | 1579 | 8776 |
| pre-decimal-50000 | 50000 | TIMEOUT | 0 | 0 | 8003.223 | — | 0 | 17000 |
| pre-many-pool-50000 | 50000 | COMPLETE | 0 | 0 | 8.542 | 8.262097999931939 | 1589 | 8776 |
| pre-dead-defs-50000 | 50000 | COMPLETE | 0 | 0 | 8.099 | 7.9145889999381325 | 1591 | 8776 |
| pre-pad-100000 | 100000 | COMPLETE | 0 | 0 | 3.296 | 3.1594950000908284 | 1581 | 8776 |
| pre-decimal-100000 | 100000 | TIMEOUT | 0 | 0 | 8002.723 | — | 0 | 18980 |
| pre-many-pool-100000 | 100000 | COMPLETE | 0 | 0 | 14.251 | 13.98732999996355 | 1591 | 8876 |
| pre-dead-defs-100000 | 100000 | COMPLETE | 0 | 0 | 20.098 | 19.765757999721245 | 1593 | 8876 |
| get-first-32 | 32 | COMPLETE | 6 | 0 | 3.813 | 3.2399839997196977 | 9091 | 8876 |
| get-last-32 | 32 | COMPLETE | 10 | 0 | 3.446 | 2.9396289996839187 | 8936 | 8876 |
| get-first-64 | 64 | COMPLETE | 6 | 0 | 3.554 | 3.1567629998789926 | 9091 | 8876 |
| get-last-64 | 64 | COMPLETE | 11 | 0 | 4.053 | 2.8163799997855676 | 8936 | 8876 |
| get-first-128 | 128 | COMPLETE | 6 | 0 | 3.392 | 2.994579000187514 | 9097 | 8876 |
| get-last-128 | 128 | COMPLETE | 12 | 0 | 3.289 | 2.845320000233187 | 8945 | 8876 |
| get-first-256 | 256 | COMPLETE | 6 | 0 | 4.589 | 4.196695000246109 | 9097 | 8876 |
| get-last-256 | 256 | COMPLETE | 13 | 0 | 3.643 | 2.9029790002823574 | 8954 | 8876 |
| literal-128 | 128 | COMPLETE | 2 | 0 | 2.997 | 2.787303999866708 | 3789 | 8876 |
| literal-256 | 256 | COMPLETE | 2 | 0 | 3.274 | 3.064602999984345 | 3827 | 8876 |
| literal-512 | 512 | COMPLETE | 2 | 0 | 6.754 | 6.466126000304939 | 3904 | 8876 |
| literal-1024 | 1024 | COMPLETE | 2 | 0 | 4.546 | 4.345725999883143 | 4061 | 8876 |
| context-128 | 128 | COMPLETE | 2 | 0 | 6.157 | 5.972561999897152 | 4045 | 8876 |
| context-256 | 256 | COMPLETE | 2 | 0 | 3.041 | 2.7462930002002395 | 4301 | 8876 |
| context-512 | 512 | COMPLETE | 2 | 0 | 4.510 | 4.2973390000042855 | 4813 | 8876 |
| context-1024 | 1024 | COMPLETE | 2 | 0 | 3.301 | 3.111961999820778 | 5840 | 8876 |

