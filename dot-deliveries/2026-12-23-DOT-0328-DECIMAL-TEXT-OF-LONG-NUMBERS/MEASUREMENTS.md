# Measurements (actual Linux author runs)

INFERENCE: time per operation median [minimum, maximum], complete/attempted counts; microseconds (µs). Microbench times inside process, Core separate; exact raw rows under logs/ archives.
| bits | original | inplace | horner | read | price | compare |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.209 [0.118, 0.221]; 7/7 | 0.209 [0.118, 1.466]; 7/7 | 0.157 [0.117, 0.216]; 7/7 | 0.043 [0.039, 0.086]; 7/7 | 0.506 [0.406, 0.701]; 7/7 | 0.004 [0.003, 0.007]; 7/7 |
| 30 | 0.285 [0.246, 0.409]; 7/7 | 0.273 [0.25, 0.402]; 7/7 | 0.331 [0.252, 1.596]; 7/7 | 0.103 [0.094, 0.157]; 7/7 | 0.434 [0.385, 0.477]; 7/7 | 0.003 [0.003, 0.006]; 7/7 |
| 60 | 0.383 [0.356, 0.438]; 7/7 | 0.399 [0.362, 0.426]; 7/7 | 0.372 [0.36, 0.411]; 7/7 | 0.141 [0.131, 0.177]; 7/7 | 0.414 [0.394, 0.442]; 7/7 | 0.004 [0.004, 0.004]; 7/7 |
| 120 | 0.672 [0.643, 1.236]; 7/7 | 0.698 [0.652, 0.741]; 7/7 | 0.686 [0.637, 0.785]; 7/7 | 0.227 [0.217, 0.251]; 7/7 | 0.393 [0.387, 0.423]; 7/7 | 0.006 [0.006, 0.007]; 7/7 |
| 121 | 0.737 [0.704, 1.02]; 7/7 | 0.654 [0.551, 0.904]; 7/7 | 0.587 [0.543, 0.753]; 7/7 | 0.223 [0.196, 0.398]; 7/7 | 0.567 [0.397, 0.704]; 7/7 | 0.007 [0.006, 0.01]; 7/7 |
| 240 | 1.787 [1.565, 2.337]; 7/7 | 1.495 [1.119, 2.095]; 7/7 | 1.149 [1.042, 1.505]; 7/7 | 0.47 [0.39, 0.654]; 7/7 | 0.5 [0.422, 0.585]; 7/7 | 0.011 [0.01, 0.014]; 7/7 |
| 480 | 3.982 [3.546, 4.389]; 7/7 | 2.451 [2.249, 3.806]; 7/7 | 2.254 [2.185, 2.866]; 7/7 | 1.321 [0.87, 1.876]; 7/7 | 0.479 [0.392, 0.805]; 7/7 | 0.022 [0.019, 0.097]; 7/7 |
| 960 | 10.73 [10.34, 12.39]; 7/7 | 6.329 [5.522, 6.778]; 7/7 | 4.84 [4.657, 5.265]; 7/7 | 2.213 [2.117, 2.697]; 7/7 | 0.496 [0.43, 1.62]; 7/7 | 0.041 [0.035, 0.144]; 7/7 |
| 4096 | 133.3 [131, 143.5]; 7/7 | 63.21 [59.23, 68.33]; 7/7 | 43.92 [40.94, 48.31]; 7/7 | 24.63 [22.63, 27.25]; 7/7 | 0.457 [0.41, 0.491]; 7/7 | 0.154 [0.142, 0.164]; 7/7 |
| 16384 | 2361 [2286, 2458]; 7/7 | 845.7 [783.2, 945.3]; 7/7 | 528.7 [486.6, 699.5]; 7/7 | 472.4 [447.8, 498.5]; 7/7 | 0.454 [0.434, 0.486]; 7/7 | 0.673 [0.576, 0.723]; 7/7 |
| 65536 | 3.768e+04 [3.61e+04, 4.534e+04]; 7/7 | 1.282e+04 [1.176e+04, 1.33e+04]; 7/7 | 7373 [6661, 8512]; 7/7 | 7416 [6817, 8448]; 7/7 | 0.453 [0.421, 1.09]; 7/7 | 2.427 [2.271, 3.713]; 7/7 |
| 131072 | 1.631e+05 [1.574e+05, 1.725e+05]; 7/7 | 4.88e+04 [4.763e+04, 5.277e+04]; 7/7 | 2.894e+04 [2.762e+04, 3.182e+04]; 7/7 | 3.287e+04 [3.044e+04, 3.332e+04]; 7/7 | 0.431 [0.397, 0.519]; 7/7 | 5.039 [4.343, 7.092]; 7/7 |
| 262144 | 6.609e+05 [6.108e+05, 6.832e+05]; 7/7 | 1.949e+05 [1.863e+05, 2.188e+05]; 7/7 | 1.104e+05 [1.032e+05, 1.194e+05]; 7/7 | 1.256e+05 [1.143e+05, 1.434e+05]; 7/7 | 0.436 [0.42, 0.494]; 7/7 | 9.21 [8.949, 10.02]; 7/7 |
| 1000000 | capped 7 | 2.867e+06 [2.659e+06, 2.955e+06]; 7/7 | 1.582e+06 [1.543e+06, 1.719e+06]; 7/7 | 1.727e+06 [1.649e+06, 1.739e+06]; 6/7 | 0.439 [0.403, 0.471]; 7/7 | 38.28 [33.94, 47.21]; 7/7 |

Core actual component times, seconds (input preparation excluded):
| bits | read | pack |
|---:|---:|---:|
| 512 | 0.00016 [0.00016, 0.0001619]; 3/3 | 0.00016 [0.0001321, 0.000283]; 3/3 |
| 4096 | 0.01051 [0.01016, 0.01104]; 3/3 | 0.003597 [0.003078, 0.003648]; 3/3 |
| 16384 | 0.1673 [0.1657, 0.179]; 3/3 | 0.07185 [0.06442, 0.08647]; 3/3 |
| 65536 | 2.659 [2.614, 2.834]; 3/3 | 1.348 [1.328, 1.368]; 3/3 |
| 131072 | capped 3 | 4.502 [4.466, 4.746]; 3/3 |

Population A: 10000 rows
| Arm | Complete | Equal to oracle | No oracle | Incomplete | Different |
|---|---:|---:|---:|---:|---:|
| original | 10000 | 10000 | 0 | 0 | 0 |
| inplace | 10000 | 10000 | 0 | 0 | 0 |
| horner | 10000 | 10000 | 0 | 0 | 0 |
| oracle | 10000 | 10000 | 0 | 0 | 0 |

Population B: 200 rows
| Arm | Complete | Equal to oracle | No oracle | Incomplete | Different |
|---|---:|---:|---:|---:|---:|
| original | 198 | 198 | 0 | 2 | 0 |
| inplace | 200 | 200 | 0 | 0 | 0 |
| horner | 200 | 200 | 0 | 0 | 0 |
| oracle | 200 | 200 | 0 | 0 | 0 |
- B-198, 999999 bits: original not a complete oracle agreement.
- B-199, 1000000 bits: original not a complete oracle agreement.

## Suite comparisons (904/904 rows)
| Suite | Rows | Base regular | Base probe | Patch1 regular | Patch1 probe |
|---|---:|---:|---:|---:|---:|
| b8 | 102 | 102 | 102 | 102 | 102 |
| b16 | 132 | 132 | 132 | 132 | 132 |
| baseline | 94 | 94 | 94 | 94 | 94 |
| add-grid | 36 | 36 | 36 | 36 | 36 |
| b2 | 36 | 36 | 36 | 36 | 36 |
| b3 | 56 | 56 | 56 | 56 | 56 |
| b4 | 82 | 82 | 82 | 82 | 82 |
| b6 | 76 | 76 | 76 | 76 | 76 |
| b15 | 84 | 84 | 84 | 84 | 84 |
| b13 | 72 | 72 | 72 | 72 | 72 |
| b13-author | 32 | 32 | 32 | 32 | 32 |
| b14 | 86 | 86 | 86 | 86 | 86 |
| a3b | 16 | 16 | 16 | 16 | 16 |

Bound suite identity (each completed suite, across all 8 images):
- b8: record digests 8/8; diagnostic digests 8/8.
- b16: record digests 8/8; diagnostic digests 8/8.
- baseline: record digests 8/8; diagnostic digests 8/8.
- add-grid: record digests 8/8; diagnostic digests 8/8.
- b2: record digests 8/8; diagnostic digests 8/8.
- b3: record digests 8/8; diagnostic digests 8/8.
- b4: record digests 8/8; diagnostic digests 8/8.
- b6: record digests 8/8; diagnostic digests 8/8.
- b15: record digests 8/8; diagnostic digests 8/8.
- b13: record digests 8/8; diagnostic digests 8/8.
- b13-author: record digests 8/8; diagnostic digests 8/8.
- b14: record digests 8/8; diagnostic digests 8/8.
- a3b: record digests 8/8; diagnostic digests 8/8.

## End-to-end 60/60 pairs
| Mode | Op | Bits | Observer | Complete original/new | Exact pairs | Correct returned old/new | Median wall s old/new (complete only) |
|---|---|---:|---|---:|---:|---:|---:|
| base | add | 512 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.009335/0.009931 |
| base | add | 512 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.009685/0.005426 |
| patch1 | add | 512 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.005243/0.009307 |
| patch1 | add | 512 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.009381/0.005038 |
| patch1 | shl | 512 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.005044/0.005346 |
| patch1 | shl | 512 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.004982/0.004726 |
| base | add | 4096 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.03367/0.03333 |
| base | add | 4096 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.03367/0.03334 |
| patch1 | add | 4096 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.03385/0.03334 |
| patch1 | add | 4096 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.03417/0.03343 |
| patch1 | shl | 4096 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.009293/0.009252 |
| patch1 | shl | 4096 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.009577/0.009092 |
| base | add | 32768 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.7688/0.6694 |
| base | add | 32768 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.7686/0.7181 |
| patch1 | add | 32768 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.7195/0.6189 |
| patch1 | add | 32768 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.6694/0.6191 |
| patch1 | shl | 32768 | ordinary | 3/3 of 3 each | 3 | 3/3 | 0.217/0.2176 |
| patch1 | shl | 32768 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 0.2173/0.2171 |
| base | add | 131072 | ordinary | 0/0 of 3 each | 0 | 0/0 | —/— |
| base | add | 131072 | linked-exact | 0/0 of 1 each | 0 | 0/0 | —/— |
| patch1 | add | 131072 | ordinary | 0/0 of 3 each | 0 | 0/0 | —/— |
| patch1 | add | 131072 | linked-exact | 0/0 of 1 each | 0 | 0/0 | —/— |
| patch1 | shl | 131072 | ordinary | 3/3 of 3 each | 3 | 3/3 | 2.272/1.722 |
| patch1 | shl | 131072 | linked-exact | 1/1 of 1 each | 1 | 1/1 | 2.223/1.826 |
| base | add | 1000000 | ordinary | 0/0 of 3 each | 0 | 0/0 | —/— |
| base | add | 1000000 | linked-exact | 0/0 of 1 each | 0 | 0/0 | —/— |
| patch1 | add | 1000000 | ordinary | 0/0 of 3 each | 0 | 0/0 | —/— |
| patch1 | add | 1000000 | linked-exact | 0/0 of 1 each | 0 | 0/0 | —/— |
| patch1 | shl | 1000000 | ordinary | 0/0 of 3 each | 0 | 0/0 | —/— |
| patch1 | shl | 1000000 | linked-exact | 0/0 of 1 each | 0 | 0/0 | —/— |
