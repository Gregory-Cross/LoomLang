# Price ledger: every frozen model and actual offer

**SOURCE (run data) / INFERENCE (price model).** Exact W,C,E below are fully funded predictions; actual columns are independent Linux regular captures, not inferred. MATCH means actual result,W,C,E and selected debit satisfy frozen comparison. CAP/DIFF/NOT RUN are not passes. Scale frontiers show lower bounds, not completed prices.

| ID | Expected | Model W | C | Paid events | Linux ordinary | Linked-exact |
|---|---|---:|---:|---:|---|---|
| empty-max-dense | largest matching | 621 | 49 | 185 | MATCH 0.034s | MATCH 0.034s |
| empty-max-sparse | largest matching | 621 | 49 | 185 | MATCH 0.033s | MATCH 0.034s |
| right-only-max-dense | largest matching | 1317 | 94 | 347 | MATCH 0.065s | MATCH 0.066s |
| right-only-max-sparse | largest matching | 1317 | 94 | 347 | MATCH 0.066s | MATCH 0.065s |
| left-only-max-dense | largest matching | 1988 | 133 | 560 | MATCH 0.066s | MATCH 0.065s |
| left-only-max-sparse | largest matching | 2003 | 133 | 575 | MATCH 0.066s | MATCH 0.065s |
| left-only-hall-dense | no complete matching | 1925 | 132 | 545 | MATCH 0.066s | MATCH 0.066s |
| left-only-hall-sparse | no complete matching | 1940 | 132 | 560 | MATCH 0.066s | MATCH 0.066s |
| isolated-max-dense | largest matching | 1384 | 94 | 384 | MATCH 0.066s | MATCH 0.067s |
| isolated-max-sparse | largest matching | 1298 | 89 | 369 | MATCH 0.065s | MATCH 0.115s |
| isolated-hall-dense | no complete matching | 1317 | 91 | 369 | MATCH 0.065s | MATCH 0.066s |
| isolated-hall-sparse | no complete matching | 1231 | 86 | 354 | MATCH 0.066s | MATCH 0.065s |
| unit-max-dense | largest matching | 1876 | 119 | 476 | MATCH 0.065s | MATCH 0.065s |
| unit-max-sparse | largest matching | 1867 | 119 | 490 | MATCH 0.066s | MATCH 0.066s |
| complete23-max-dense | largest matching | 4570 | 288 | 1053 | MATCH 0.117s | MATCH 0.116s |
| complete23-max-sparse | largest matching | 4490 | 280 | 1117 | MATCH 0.116s | MATCH 0.115s |
| bottleneck-max-dense | largest matching | 6361 | 401 | 1451 | MATCH 0.166s | MATCH 0.166s |
| bottleneck-max-sparse | largest matching | 5608 | 350 | 1376 | MATCH 0.166s | MATCH 0.166s |
| bottleneck-hall-dense | no complete matching | 5185 | 335 | 1257 | MATCH 0.166s | MATCH 0.166s |
| bottleneck-hall-sparse | no complete matching | 4432 | 284 | 1182 | MATCH 0.116s | MATCH 0.116s |
| alternating-max-dense | largest matching | 7596 | 487 | 1665 | MATCH 0.217s | MATCH 0.166s |
| alternating-max-sparse | largest matching | 6475 | 407 | 1539 | MATCH 0.166s | MATCH 0.166s |
| complete55-max-dense | largest matching | 13432 | 863 | 2800 | MATCH 0.318s | MATCH 0.266s |
| complete55-max-sparse | largest matching | 13097 | 803 | 3050 | MATCH 0.319s | MATCH 0.266s |
| ladder8-max-dense | largest matching | 20842 | 1379 | 4165 | MATCH 0.366s | MATCH 0.366s |
| ladder8-max-sparse | largest matching | 15828 | 991 | 3563 | MATCH 0.369s | MATCH 0.316s |
| mutation-000 | refused | 237 | 16 | 83 | MATCH 0.018s | MATCH 0.017s |
| mutation-001 | refused | 236 | 16 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-002 | refused | 242 | 17 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-003 | refused | 242 | 17 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-004 | refused | 237 | 16 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-005 | refused | 237 | 16 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-006 | refused | 237 | 16 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-007 | refused | 241 | 17 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-008 | refused | 252 | 18 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-009 | refused | 252 | 18 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-010 | refused | 253 | 18 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-011 | refused | 253 | 18 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-012 | refused | 261 | 19 | 83 | MATCH 0.017s | MATCH 0.017s |
| mutation-013 | refused | 260 | 19 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-014 | refused | 259 | 19 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-015 | refused | 267 | 22 | 85 | MATCH 0.017s | MATCH 0.018s |
| mutation-016 | refused | 267 | 22 | 85 | MATCH 0.017s | MATCH 0.020s |
| mutation-017 | refused | 260 | 20 | 85 | MATCH 0.018s | MATCH 0.017s |
| mutation-018 | refused | 260 | 20 | 85 | MATCH 0.020s | MATCH 0.020s |
| mutation-019 | refused | 260 | 20 | 85 | MATCH 0.018s | MATCH 0.017s |
| mutation-020 | refused | 268 | 21 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-021 | refused | 287 | 23 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-022 | refused | 287 | 23 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-023 | refused | 288 | 23 | 85 | MATCH 0.017s | MATCH 0.018s |
| mutation-024 | refused | 288 | 23 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-025 | refused | 300 | 25 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-026 | refused | 269 | 19 | 91 | MATCH 0.017s | MATCH 0.017s |
| mutation-027 | refused | 269 | 19 | 91 | MATCH 0.017s | MATCH 0.017s |
| mutation-028 | refused | 269 | 21 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-029 | refused | 269 | 21 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-030 | refused | 260 | 19 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-031 | refused | 260 | 19 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-032 | refused | 260 | 19 | 85 | MATCH 0.017s | MATCH 0.018s |
| mutation-033 | refused | 262 | 20 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-034 | refused | 275 | 22 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-035 | refused | 275 | 22 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-036 | refused | 276 | 22 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-037 | refused | 288 | 23 | 85 | MATCH 0.033s | MATCH 0.017s |
| mutation-038 | refused | 290 | 24 | 85 | MATCH 0.017s | MATCH 0.017s |
| mutation-039 | refused | 292 | 22 | 93 | MATCH 0.017s | MATCH 0.017s |
| mutation-040 | refused | 294 | 24 | 93 | MATCH 0.017s | MATCH 0.017s |
| mutation-041 | refused | 470 | 37 | 151 | MATCH 0.033s | MATCH 0.017s |
| mutation-042 | refused | 470 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-043 | refused | 866 | 59 | 241 | MATCH 0.033s | MATCH 0.033s |
| mutation-044 | refused | 779 | 55 | 226 | MATCH 0.033s | MATCH 0.034s |
| mutation-045 | refused | 903 | 63 | 249 | MATCH 0.034s | MATCH 0.033s |
| mutation-046 | refused | 1662 | 112 | 405 | MATCH 0.066s | MATCH 0.066s |
| mutation-047 | refused | 1962 | 134 | 459 | MATCH 0.066s | MATCH 0.066s |
| mutation-048 | refused | 1275 | 90 | 334 | MATCH 0.033s | MATCH 0.033s |
| mutation-049 | refused | 2517 | 170 | 561 | MATCH 0.065s | MATCH 0.065s |
| mutation-050 | refused | 4171 | 279 | 873 | MATCH 0.115s | MATCH 0.117s |
| mutation-051 | refused | 4332 | 300 | 873 | MATCH 0.115s | MATCH 0.116s |
| mutation-052 | refused | 554 | 46 | 170 | MATCH 0.033s | MATCH 0.033s |
| mutation-053 | refused | 296 | 23 | 93 | MATCH 0.017s | MATCH 0.018s |
| mutation-054 | refused | 469 | 37 | 151 | MATCH 0.033s | MATCH 0.017s |
| mutation-055 | refused | 469 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-056 | refused | 688 | 49 | 205 | MATCH 0.033s | MATCH 0.034s |
| mutation-057 | refused | 688 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-058 | refused | 713 | 48 | 209 | MATCH 0.033s | MATCH 0.033s |
| mutation-059 | refused | 1274 | 83 | 323 | MATCH 0.065s | MATCH 0.033s |
| mutation-060 | refused | 928 | 63 | 245 | MATCH 0.033s | MATCH 0.033s |
| mutation-061 | refused | 1279 | 90 | 334 | MATCH 0.033s | MATCH 0.065s |
| mutation-062 | refused | 1305 | 86 | 323 | MATCH 0.065s | MATCH 0.065s |
| mutation-063 | refused | 2532 | 166 | 557 | MATCH 0.065s | MATCH 0.065s |
| mutation-064 | refused | 1332 | 89 | 323 | MATCH 0.065s | MATCH 0.033s |
| mutation-065 | refused | 173 | 12 | 55 | MATCH 0.017s | MATCH 0.017s |
| mutation-066 | refused | 502 | 40 | 159 | MATCH 0.033s | MATCH 0.033s |
| mutation-067 | refused | 469 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-068 | refused | 469 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-069 | refused | 688 | 49 | 205 | MATCH 0.047s | MATCH 0.034s |
| mutation-070 | refused | 688 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-071 | refused | 713 | 48 | 209 | MATCH 0.034s | MATCH 0.034s |
| mutation-072 | refused | 1289 | 84 | 323 | MATCH 0.034s | MATCH 0.066s |
| mutation-073 | refused | 930 | 64 | 245 | MATCH 0.033s | MATCH 0.033s |
| mutation-074 | refused | 1279 | 90 | 334 | MATCH 0.034s | MATCH 0.033s |
| mutation-075 | refused | 1315 | 87 | 323 | MATCH 0.065s | MATCH 0.033s |
| mutation-076 | refused | 2537 | 166 | 557 | MATCH 0.066s | MATCH 0.066s |
| mutation-077 | refused | 1347 | 90 | 323 | MATCH 0.033s | MATCH 0.033s |
| mutation-078 | refused | 501 | 40 | 159 | MATCH 0.033s | MATCH 0.033s |
| mutation-079 | refused | 470 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-080 | refused | 470 | 37 | 151 | MATCH 0.033s | MATCH 0.034s |
| mutation-081 | refused | 689 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-082 | refused | 689 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-083 | refused | 715 | 48 | 209 | MATCH 0.034s | MATCH 0.034s |
| mutation-084 | refused | 1102 | 73 | 287 | MATCH 0.033s | MATCH 0.034s |
| mutation-085 | refused | 747 | 53 | 209 | MATCH 0.034s | MATCH 0.033s |
| mutation-086 | refused | 1187 | 84 | 313 | MATCH 0.033s | MATCH 0.033s |
| mutation-087 | refused | 1329 | 87 | 323 | MATCH 0.034s | MATCH 0.066s |
| mutation-088 | refused | 2537 | 167 | 557 | MATCH 0.065s | MATCH 0.066s |
| mutation-089 | refused | 1349 | 90 | 323 | MATCH 0.033s | MATCH 0.084s |
| mutation-090 | refused | 501 | 40 | 159 | MATCH 0.034s | MATCH 0.034s |
| mutation-091 | refused | 470 | 37 | 151 | MATCH 0.034s | MATCH 0.033s |
| mutation-092 | refused | 470 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-093 | refused | 689 | 49 | 205 | MATCH 0.034s | MATCH 0.033s |
| mutation-094 | refused | 689 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-095 | refused | 715 | 48 | 209 | MATCH 0.033s | MATCH 0.034s |
| mutation-096 | refused | 1102 | 73 | 287 | MATCH 0.033s | MATCH 0.065s |
| mutation-097 | refused | 747 | 53 | 209 | MATCH 0.033s | MATCH 0.033s |
| mutation-098 | refused | 1187 | 84 | 313 | MATCH 0.033s | MATCH 0.033s |
| mutation-099 | refused | 1143 | 76 | 287 | MATCH 0.034s | MATCH 0.033s |
| mutation-100 | refused | 2564 | 167 | 557 | MATCH 0.066s | MATCH 0.065s |
| mutation-101 | refused | 1351 | 91 | 323 | MATCH 0.065s | MATCH 0.033s |
| mutation-102 | refused | 502 | 40 | 159 | MATCH 0.033s | MATCH 0.033s |
| mutation-103 | refused | 470 | 37 | 151 | MATCH 0.017s | MATCH 0.033s |
| mutation-104 | refused | 470 | 37 | 151 | MATCH 0.034s | MATCH 0.034s |
| mutation-105 | refused | 689 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-106 | refused | 689 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-107 | refused | 715 | 48 | 209 | MATCH 0.034s | MATCH 0.034s |
| mutation-108 | refused | 1102 | 73 | 287 | MATCH 0.033s | MATCH 0.033s |
| mutation-109 | refused | 747 | 53 | 209 | MATCH 0.033s | MATCH 0.035s |
| mutation-110 | refused | 1187 | 84 | 313 | MATCH 0.034s | MATCH 0.066s |
| mutation-111 | refused | 1143 | 76 | 287 | MATCH 0.066s | MATCH 0.066s |
| mutation-112 | refused | 2379 | 156 | 521 | MATCH 0.065s | MATCH 0.066s |
| mutation-113 | refused | 1351 | 91 | 323 | MATCH 0.033s | MATCH 0.065s |
| mutation-114 | refused | 502 | 40 | 159 | MATCH 0.034s | MATCH 0.034s |
| mutation-115 | refused | 470 | 37 | 151 | MATCH 0.035s | MATCH 0.034s |
| mutation-116 | refused | 470 | 37 | 151 | MATCH 0.033s | MATCH 0.035s |
| mutation-117 | refused | 689 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-118 | refused | 689 | 49 | 205 | MATCH 0.033s | MATCH 0.034s |
| mutation-119 | refused | 715 | 48 | 209 | MATCH 0.034s | MATCH 0.033s |
| mutation-120 | refused | 1102 | 73 | 287 | MATCH 0.033s | MATCH 0.033s |
| mutation-121 | refused | 747 | 53 | 209 | MATCH 0.034s | MATCH 0.033s |
| mutation-122 | refused | 1187 | 84 | 313 | MATCH 0.033s | MATCH 0.033s |
| mutation-123 | refused | 1143 | 76 | 287 | MATCH 0.034s | MATCH 0.034s |
| mutation-124 | refused | 2379 | 156 | 521 | MATCH 0.066s | MATCH 0.066s |
| mutation-125 | refused | 1352 | 91 | 323 | MATCH 0.033s | MATCH 0.033s |
| mutation-126 | refused | 502 | 40 | 159 | MATCH 0.034s | MATCH 0.033s |
| mutation-127 | refused | 471 | 37 | 151 | MATCH 0.034s | MATCH 0.034s |
| mutation-128 | refused | 471 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-129 | refused | 690 | 49 | 205 | MATCH 0.034s | MATCH 0.033s |
| mutation-130 | refused | 690 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-131 | refused | 717 | 48 | 209 | MATCH 0.034s | MATCH 0.034s |
| mutation-132 | refused | 1112 | 73 | 287 | MATCH 0.066s | MATCH 0.034s |
| mutation-133 | refused | 753 | 53 | 209 | MATCH 0.033s | MATCH 0.033s |
| mutation-134 | refused | 1192 | 84 | 313 | MATCH 0.033s | MATCH 0.033s |
| mutation-135 | refused | 1143 | 76 | 287 | MATCH 0.033s | MATCH 0.033s |
| mutation-136 | refused | 2369 | 156 | 521 | MATCH 0.065s | MATCH 0.066s |
| mutation-137 | refused | 1370 | 91 | 323 | MATCH 0.033s | MATCH 0.033s |
| mutation-138 | refused | 502 | 40 | 159 | MATCH 0.033s | MATCH 0.033s |
| mutation-139 | refused | 471 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-140 | refused | 471 | 37 | 151 | MATCH 0.033s | MATCH 0.033s |
| mutation-141 | refused | 690 | 49 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-142 | refused | 690 | 49 | 205 | MATCH 0.033s | MATCH 0.034s |
| mutation-143 | refused | 717 | 48 | 209 | MATCH 0.033s | MATCH 0.034s |
| mutation-144 | refused | 1112 | 73 | 287 | MATCH 0.066s | MATCH 0.034s |
| mutation-145 | refused | 753 | 53 | 209 | MATCH 0.033s | MATCH 0.034s |
| mutation-146 | refused | 1192 | 84 | 313 | MATCH 0.065s | MATCH 0.033s |
| mutation-147 | refused | 1143 | 76 | 287 | MATCH 0.033s | MATCH 0.033s |
| mutation-148 | refused | 2369 | 156 | 521 | MATCH 0.066s | MATCH 0.065s |
| mutation-149 | refused | 1178 | 79 | 287 | MATCH 0.033s | MATCH 0.033s |
| mutation-150 | refused | 503 | 40 | 159 | MATCH 0.034s | MATCH 0.034s |
| mutation-151 | refused | 471 | 37 | 151 | MATCH 0.034s | MATCH 0.033s |
| mutation-152 | refused | 471 | 37 | 151 | MATCH 0.017s | MATCH 0.017s |
| mutation-153 | refused | 690 | 49 | 205 | MATCH 0.033s | MATCH 0.034s |
| mutation-154 | refused | 690 | 49 | 205 | MATCH 0.034s | MATCH 0.034s |
| mutation-155 | refused | 717 | 48 | 209 | MATCH 0.033s | MATCH 0.033s |
| mutation-156 | refused | 1112 | 73 | 287 | MATCH 0.033s | MATCH 0.033s |
| mutation-157 | refused | 753 | 53 | 209 | MATCH 0.034s | MATCH 0.034s |
| mutation-158 | refused | 1192 | 84 | 313 | MATCH 0.034s | MATCH 0.033s |
| mutation-159 | refused | 1143 | 76 | 287 | MATCH 0.033s | MATCH 0.034s |
| mutation-160 | refused | 2369 | 156 | 521 | MATCH 0.066s | MATCH 0.066s |
| mutation-161 | refused | 1178 | 79 | 287 | MATCH 0.033s | MATCH 0.066s |
| mutation-162 | refused | 503 | 40 | 159 | MATCH 0.017s | MATCH 0.034s |
| mutation-163 | refused | 447 | 35 | 149 | MATCH 0.033s | MATCH 0.033s |
| mutation-164 | refused | 447 | 35 | 149 | MATCH 0.017s | MATCH 0.033s |
| mutation-165 | refused | 666 | 47 | 203 | MATCH 0.034s | MATCH 0.033s |
| mutation-166 | refused | 666 | 47 | 203 | MATCH 0.034s | MATCH 0.033s |
| mutation-167 | refused | 669 | 44 | 205 | MATCH 0.033s | MATCH 0.033s |
| mutation-168 | refused | 1056 | 69 | 283 | MATCH 0.033s | MATCH 0.033s |
| mutation-169 | refused | 701 | 49 | 205 | MATCH 0.034s | MATCH 0.033s |
| mutation-170 | refused | 1164 | 82 | 311 | MATCH 0.033s | MATCH 0.034s |
| mutation-171 | refused | 1087 | 72 | 283 | MATCH 0.034s | MATCH 0.033s |
| mutation-172 | refused | 2313 | 152 | 517 | MATCH 0.067s | MATCH 0.066s |
| mutation-173 | refused | 1114 | 75 | 283 | MATCH 0.070s | MATCH 0.035s |
| mutation-174 | refused | 503 | 40 | 159 | MATCH 0.035s | MATCH 0.033s |
| mutation-175 | refused | 447 | 35 | 149 | MATCH 0.033s | MATCH 0.034s |
| mutation-176 | refused | 447 | 35 | 149 | MATCH 0.033s | MATCH 0.033s |
| mutation-177 | refused | 666 | 47 | 203 | MATCH 0.033s | MATCH 0.033s |
| mutation-178 | refused | 666 | 47 | 203 | MATCH 0.033s | MATCH 0.034s |
| mutation-179 | refused | 669 | 44 | 205 | MATCH 0.033s | MATCH 0.034s |
| mutation-180 | refused | 1056 | 69 | 283 | MATCH 0.033s | MATCH 0.034s |
| mutation-181 | refused | 701 | 49 | 205 | MATCH 0.033s | MATCH 0.034s |
| mutation-182 | refused | 1164 | 82 | 311 | MATCH 0.066s | MATCH 0.033s |
| mutation-183 | refused | 1087 | 72 | 283 | MATCH 0.034s | MATCH 0.034s |
| mutation-184 | refused | 2313 | 152 | 517 | MATCH 0.067s | MATCH 0.066s |
| mutation-185 | refused | 1114 | 75 | 283 | MATCH 0.033s | MATCH 0.034s |
| mutation-186 | refused | 479 | 38 | 157 | MATCH 0.034s | MATCH 0.033s |
| mutation-187 | refused | 2003 | 133 | 575 | MATCH 0.066s | MATCH 0.116s |
| mutation-188 | no complete matching | 1936 | 131 | 560 | MATCH 0.066s | MATCH 0.065s |
| mutation-189 | refused | 1298 | 89 | 369 | MATCH 0.065s | MATCH 0.065s |
| mutation-190 | refused | 1231 | 86 | 354 | MATCH 0.065s | MATCH 0.066s |
| mutation-191 | refused | 1547 | 102 | 410 | MATCH 0.118s | MATCH 0.065s |
| mutation-192 | refused | 2556 | 169 | 620 | MATCH 0.066s | MATCH 0.115s |
| mutation-193 | refused | 5580 | 350 | 1370 | MATCH 0.166s | MATCH 0.166s |
| mutation-194 | refused | 4424 | 281 | 1182 | MATCH 0.116s | MATCH 0.115s |
| mutation-195 | refused | 3991 | 265 | 878 | MATCH 0.115s | MATCH 0.116s |
| mutation-196 | refused | 4881 | 326 | 1034 | MATCH 0.116s | MATCH 0.116s |
| mutation-197 | refused | 7569 | 514 | 1502 | MATCH 0.166s | MATCH 0.217s |
| mutation-198 | refused | 479 | 38 | 157 | MATCH 0.034s | MATCH 0.033s |
| mutation-199 | refused | 499 | 39 | 158 | MATCH 0.034s | MATCH 0.033s |
| mutation-200 | refused | 499 | 39 | 158 | MATCH 0.033s | MATCH 0.033s |
| mutation-201 | refused | 718 | 51 | 212 | MATCH 0.033s | MATCH 0.033s |
| mutation-202 | refused | 718 | 51 | 212 | MATCH 0.033s | MATCH 0.033s |
| mutation-203 | refused | 860 | 58 | 236 | MATCH 0.033s | MATCH 0.033s |
| mutation-204 | refused | 1493 | 100 | 368 | MATCH 0.066s | MATCH 0.065s |
| mutation-205 | refused | 1683 | 113 | 392 | MATCH 0.065s | MATCH 0.065s |
| mutation-206 | refused | 1214 | 86 | 320 | MATCH 0.033s | MATCH 0.033s |
| mutation-207 | refused | 2102 | 141 | 470 | MATCH 0.065s | MATCH 0.065s |
| mutation-208 | refused | 2554 | 170 | 548 | MATCH 0.065s | MATCH 0.065s |
| mutation-209 | refused | 3890 | 263 | 782 | MATCH 0.115s | MATCH 0.115s |
| mutation-210 | refused | 1317 | 94 | 347 | MATCH 0.065s | MATCH 0.065s |
| mutation-211 | refused | 477 | 37 | 156 | MATCH 0.017s | MATCH 0.033s |
| mutation-212 | refused | 477 | 37 | 156 | MATCH 0.034s | MATCH 0.033s |
| mutation-213 | refused | 696 | 49 | 210 | MATCH 0.033s | MATCH 0.033s |
| mutation-214 | refused | 696 | 49 | 210 | MATCH 0.033s | MATCH 0.035s |
| mutation-215 | refused | 838 | 56 | 234 | MATCH 0.036s | MATCH 0.033s |
| mutation-216 | refused | 1471 | 98 | 366 | MATCH 0.066s | MATCH 0.065s |
| mutation-217 | refused | 1661 | 111 | 390 | MATCH 0.066s | MATCH 0.066s |
| mutation-218 | refused | 1192 | 84 | 318 | MATCH 0.034s | MATCH 0.065s |
| mutation-219 | refused | 2080 | 139 | 468 | MATCH 0.066s | MATCH 0.066s |
| mutation-220 | refused | 2532 | 168 | 546 | MATCH 0.066s | MATCH 0.066s |
| mutation-221 | refused | 3868 | 261 | 780 | MATCH 0.116s | MATCH 0.117s |
| mutation-222 | refused | 531 | 42 | 166 | MATCH 0.033s | MATCH 0.033s |
| mutation-223 | refused | 477 | 37 | 156 | MATCH 0.033s | MATCH 0.033s |
| mutation-224 | refused | 477 | 37 | 156 | MATCH 0.017s | MATCH 0.033s |
| mutation-225 | refused | 696 | 49 | 210 | MATCH 0.033s | MATCH 0.034s |
| mutation-226 | refused | 696 | 49 | 210 | MATCH 0.034s | MATCH 0.034s |
| mutation-227 | refused | 838 | 56 | 234 | MATCH 0.034s | MATCH 0.033s |
| mutation-228 | refused | 1471 | 98 | 366 | MATCH 0.066s | MATCH 0.066s |
| mutation-229 | refused | 1661 | 111 | 390 | MATCH 0.066s | MATCH 0.066s |
| mutation-230 | refused | 1192 | 84 | 318 | MATCH 0.033s | MATCH 0.065s |
| mutation-231 | refused | 2080 | 139 | 468 | MATCH 0.074s | MATCH 0.065s |
| mutation-232 | refused | 2532 | 168 | 546 | MATCH 0.065s | MATCH 0.065s |
| mutation-233 | refused | 3868 | 261 | 780 | MATCH 0.116s | MATCH 0.115s |
| mutation-234 | refused | 509 | 40 | 164 | MATCH 0.036s | MATCH 0.034s |
| mutation-235 | refused | 430 | 35 | 138 | MATCH 0.033s | MATCH 0.034s |
| mutation-236 | refused | 430 | 35 | 138 | MATCH 0.033s | MATCH 0.017s |
| mutation-237 | refused | 649 | 47 | 192 | MATCH 0.035s | MATCH 0.033s |
| mutation-238 | refused | 649 | 47 | 192 | MATCH 0.033s | MATCH 0.033s |
| mutation-239 | refused | 791 | 54 | 216 | MATCH 0.033s | MATCH 0.033s |
| mutation-240 | refused | 1420 | 96 | 348 | MATCH 0.065s | MATCH 0.068s |
| mutation-241 | refused | 1615 | 109 | 372 | MATCH 0.066s | MATCH 0.065s |
| mutation-242 | refused | 1146 | 82 | 300 | MATCH 0.065s | MATCH 0.033s |
| mutation-243 | refused | 2032 | 137 | 450 | MATCH 0.065s | MATCH 0.120s |
| mutation-244 | refused | 2473 | 166 | 528 | MATCH 0.067s | MATCH 0.067s |
| mutation-245 | refused | 3815 | 259 | 762 | MATCH 0.116s | MATCH 0.116s |
| mutation-246 | refused | 509 | 40 | 164 | MATCH 0.033s | MATCH 0.034s |
| mutation-247 | refused | 403 | 31 | 136 | MATCH 0.034s | MATCH 0.033s |
| mutation-248 | refused | 403 | 31 | 136 | MATCH 0.017s | MATCH 0.017s |
| mutation-249 | refused | 622 | 43 | 190 | MATCH 0.034s | MATCH 0.033s |
| mutation-250 | refused | 622 | 43 | 190 | MATCH 0.033s | MATCH 0.033s |
| mutation-251 | refused | 625 | 40 | 192 | MATCH 0.034s | MATCH 0.034s |
| mutation-252 | refused | 1013 | 65 | 270 | MATCH 0.033s | MATCH 0.033s |
| mutation-253 | refused | 656 | 45 | 192 | MATCH 0.033s | MATCH 0.033s |
| mutation-254 | refused | 1119 | 78 | 298 | MATCH 0.066s | MATCH 0.065s |
| mutation-255 | refused | 1043 | 68 | 270 | MATCH 0.033s | MATCH 0.033s |
| mutation-256 | refused | 2271 | 148 | 504 | MATCH 0.066s | MATCH 0.066s |
| mutation-257 | refused | 1069 | 71 | 270 | MATCH 0.033s | MATCH 0.034s |
| mutation-258 | refused | 462 | 38 | 146 | MATCH 0.033s | MATCH 0.034s |
| mutation-259 | refused | 696 | 51 | 205 | MATCH 0.066s | MATCH 0.034s |
| left-only-hall-sparse-graph-edit0 | refused | 1710 | 117 | 500 | MATCH 0.066s | MATCH 0.066s |
| left-only-hall-sparse-graph-edit2 | refused | 1807 | 124 | 528 | MATCH 0.117s | MATCH 0.066s |
| left-only-hall-sparse-graph-edit3 | refused | 1836 | 127 | 535 | MATCH 0.066s | MATCH 0.065s |
| left-only-hall-sparse-graph-edit4 | refused | 1859 | 126 | 535 | MATCH 0.065s | MATCH 0.066s |
| left-only-hall-sparse-graph-edit5 | refused | 1834 | 127 | 535 | MATCH 0.066s | MATCH 0.066s |
| left-only-hall-sparse-outer-extra | refused | 48 | 5 | 10 | MATCH 0.010s | MATCH 0.009s |
| left-only-hall-sparse-negative-size | refused | 79 | 5 | 29 | MATCH 0.009s | MATCH 0.009s |
| left-only-hall-sparse-wrong-rep | refused | 133 | 9 | 40 | MATCH 0.018s | MATCH 0.009s |
| bottleneck-max-sparse-graph-edit0 | refused | 4994 | 313 | 1228 | MATCH 0.166s | MATCH 0.116s |
| bottleneck-max-sparse-graph-edit1 | refused | 5117 | 322 | 1262 | MATCH 0.167s | MATCH 0.167s |
| bottleneck-max-sparse-graph-edit2 | refused | 5091 | 320 | 1256 | MATCH 0.166s | MATCH 0.116s |
| bottleneck-max-sparse-graph-edit3 | refused | 5343 | 335 | 1323 | MATCH 0.169s | MATCH 0.117s |
| bottleneck-max-sparse-graph-edit4 | refused | 5144 | 322 | 1263 | MATCH 0.166s | MATCH 0.166s |
| bottleneck-max-sparse-graph-edit5 | refused | 5355 | 335 | 1323 | MATCH 0.166s | MATCH 0.166s |
| bottleneck-max-sparse-outer-extra | refused | 48 | 5 | 10 | MATCH 0.010s | MATCH 0.009s |
| bottleneck-max-sparse-negative-size | refused | 79 | 5 | 29 | MATCH 0.009s | MATCH 0.010s |
| bottleneck-max-sparse-wrong-rep | refused | 133 | 9 | 40 | MATCH 0.010s | MATCH 0.010s |
| ladder8-max-sparse-graph-edit0 | refused | 14854 | 932 | 3348 | MATCH 0.316s | MATCH 0.367s |
| ladder8-max-sparse-graph-edit1 | refused | 14978 | 941 | 3382 | MATCH 0.368s | MATCH 0.367s |
| ladder8-max-sparse-graph-edit2 | refused | 14951 | 939 | 3376 | MATCH 0.367s | MATCH 0.367s |
| ladder8-max-sparse-graph-edit3 | refused | 15206 | 954 | 3443 | MATCH 0.367s | MATCH 0.368s |
| ladder8-max-sparse-graph-edit4 | refused | 15010 | 941 | 3383 | MATCH 0.317s | MATCH 0.367s |
| ladder8-max-sparse-graph-edit5 | refused | 15214 | 954 | 3443 | MATCH 0.317s | MATCH 0.317s |
| ladder8-max-sparse-outer-extra | refused | 48 | 5 | 10 | MATCH 0.009s | MATCH 0.009s |
| ladder8-max-sparse-negative-size | refused | 79 | 5 | 29 | MATCH 0.009s | MATCH 0.009s |
| ladder8-max-sparse-wrong-rep | refused | 136 | 9 | 40 | MATCH 0.009s | MATCH 0.009s |
| missing-matching-edge | refused | 1416 | 95 | 376 | MATCH 0.065s | MATCH 0.083s |
| submaximum | refused | 1263 | 88 | 362 | MATCH 0.066s | MATCH 0.066s |
| duplicate-left-vertex | refused | 1612 | 106 | 397 | MATCH 0.066s | MATCH 0.066s |
| uncovered-late-edge | refused | 2526 | 163 | 667 | MATCH 0.065s | MATCH 0.065s |
| scale-sparse-16 | largest matching | 24049 | 1591 | 5065 | MATCH 0.517s | NOT RUN |
| scale-sparse-32 | largest matching | 50530 | 3427 | 9945 | MATCH 1.120s | NOT RUN |
| scale-sparse-64 | largest matching | 105995 | 7439 | 19705 | MATCH 2.071s | NOT RUN |
| scale-sparse-128 | largest matching | 224860 | 16155 | 39225 | MATCH 4.131s | NOT RUN |
| scale-sparse-256 | largest matching | 471469 | 34983 | 78265 | CAP | NOT RUN |
| scale-sparse-512 | largest matching | 984254 | 75443 | 156345 | CAP | NOT RUN |
| scale-sparse-1024 | largest matching | 2049903 | 161983 | 312505 | CAP | NOT RUN |
| scale-sparse-2048 | largest matching | 4261872 | 346315 | 624825 | CAP | NOT RUN |
| scale-sparse-4096 | largest matching | 8847501 | 737495 | 1249465 | CAP | NOT RUN |
| scale-sparse-8192 | largest matching | >10000001 | — | 1052955 | NOT RUN | NOT RUN |
| scale-sparse-16384 | largest matching | >10000000 | — | 981920 | NOT RUN | NOT RUN |
| scale-dense-16 | largest matching | 51653 | 3539 | 9641 | MATCH 0.919s | NOT RUN |
| scale-dense-32 | largest matching | 171282 | 12049 | 29337 | MATCH 2.723s | NOT RUN |
| scale-dense-64 | largest matching | 623411 | 45407 | 99449 | CAP | NOT RUN |
| scale-dense-128 | largest matching | 2465408 | 182701 | 362553 | CAP | NOT RUN |
| scale-dense-256 | largest matching | 9953165 | 762299 | 1380281 | CAP | NOT RUN |
| scale-dense-512 | largest matching | >10000047 | — | 1317382 | NOT RUN | NOT RUN |
