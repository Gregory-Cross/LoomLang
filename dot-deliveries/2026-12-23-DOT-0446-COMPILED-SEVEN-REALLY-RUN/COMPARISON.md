# Exact named cases — not a compiled benchmark

SOURCE: model expectations from sealed 0435 and 0444; earlier actual evaluator measurements from sealed 0436 and 0444, respectively. INFERENCE: times here are observations, not maximum allowed sizes. New six-control repeats in next table. All compiled rows NOT RUN.

| 0435 certificate | model W / C / E | prior evaluator result | seconds | peak RSS KiB | compiled |
|---|---:|---|---:|---:|---|
| factor150-wrong | 114,381 / 502 / 17 | COMPLETE model match | 0.022896 | 15488 | NOT RUN |
| color12-wrong | 953 / 62 / 81 | COMPLETE model match | 0.015 | 15488 | NOT RUN |
| color60-wrong | 2,475 / 160 / 81 | COMPLETE model match | 0.011397 | 15488 | NOT RUN |
| color12 | 7,023 / 437 / 649 | COMPLETE model match | 0.086017 | 15488 | NOT RUN |
| matrix2-wrong | 8,103 / 728 / 771 | COMPLETE model match | 0.199709 | 15488 | NOT RUN |
| matrix2 | 8,163 / 732 / 781 | COMPLETE model match | 0.181397 | 15488 | NOT RUN |
| color60 | 70,773 / 4,537 / 2,873 | COMPLETE model match | 0.434555 | 15488 | NOT RUN |
| poly31 | 1,470,688 / 135,985 / 4,195 | COMPLETE model match | 0.572461 | 15488 | NOT RUN |
| poly31-wrong | 1,470,688 / 135,985 / 4,195 | COMPLETE model match | 0.536739 | 15488 | NOT RUN |
| matrix8-wrong | 396,472 / 47,174 / 7,551 | COMPLETE model match | 0.887367 | 15488 | NOT RUN |
| matrix8 | 396,552 / 47,180 / 7,561 | COMPLETE model match | 0.878812 | 15488 | NOT RUN |
| poly63 | 5,880,148 / 543,158 / 8,291 | COMPLETE model match | 1.410329 | 15488 | NOT RUN |
| poly63-wrong | 5,880,148 / 543,158 / 8,291 | COMPLETE model match | 1.326283 | 15488 | NOT RUN |
| prime50 | 63,894,845 / 333,112 / 17,814 | COMPLETE model match | 7.400456 | 15488 | NOT RUN |
| prime50-wrong | 63,894,845 / 333,112 / 17,814 | COMPLETE model match | 7.860919 | 15488 | NOT RUN |
| prime100 | 491,345,943 / 1,246,936 / 32,442 | COMPLETE model match | 48.129578 | 15612 | NOT RUN |
| prime100-wrong | 491,345,943 / 1,246,936 / 32,442 | COMPLETE model match | 48.307688 | 15488 | NOT RUN |
| factor150 | 555,355,221 / 1,580,554 / 50,275 | COMPLETE model match | 56.215771 | 21048 | NOT RUN |
| prime200 | 3,905,689,455 / 4,856,318 / 61,152 | TIMEOUT, no terminal | 250.002901 | 22504 | NOT RUN |
| prime200-wrong | 3,905,689,455 / 4,856,318 / 61,152 | TIMEOUT, no terminal | 5.647119 | 15488 | NOT RUN |
| matrix32-wrong | 22,763,816 / 2,933,568 / 104,511 | NOT RUN | — | — | NOT RUN |
| matrix32 | 22,763,916 / 2,933,576 / 104,521 | NOT RUN | — | — | NOT RUN |
| matrix64-wrong | 177,762,953 / 23,302,514 / 407,615 | NOT RUN | — | — | NOT RUN |
| matrix64 | 177,763,065 / 23,302,523 / 407,625 | NOT RUN | — | — | NOT RUN |

| 0444 model case | model W / C / E | prior evaluator result | seconds | compiled |
|---|---:|---|---:|---|
| sqrt225 | 7,569,284 / 103,076 / 2,912 | COMPLETE model match | 0.752713 | NOT RUN |
| pi25 | 1,384,511 / 30,671 / 1,532 | COMPLETE model match | 0.277717 | NOT RUN |
| log225 | 1,449,984 / 22,603 / 1,148 | COMPLETE model match | 0.256891 | NOT RUN |
| e25 | 1,122,911 / 15,868 / 974 | COMPLETE model match | 0.203908 | NOT RUN |
| phi25 | 7,720,374 / 104,522 / 2,938 | COMPLETE model match | 0.781475 | NOT RUN |
| check_sqrt225 | 349,853 / 2,145 / 88 | COMPLETE model match | 0.040569 | NOT RUN |
| check_phi25 | 358,713 / 2,907 / 114 | COMPLETE model match | 0.043993 | NOT RUN |
| sqrt250 | 33,464,071 / 283,419 / 4,793 | NOT RUN | — | NOT RUN |
| pi50 | 5,654,568 / 81,542 / 2,477 | NOT RUN | — | NOT RUN |
| log250 | 6,101,864 / 61,109 / 1,892 | NOT RUN | — | NOT RUN |
| e50 | 4,219,795 / 37,485 / 1,406 | NOT RUN | — | NOT RUN |
| phi50 | 34,119,790 / 287,810 / 4,857 | NOT RUN | — | NOT RUN |
| check_sqrt250 | 1,064,983 / 3,681 / 88 | NOT RUN | — | NOT RUN |
| check_phi50 | 1,079,543 / 4,939 / 114 | NOT RUN | — | NOT RUN |
| sqrt2100 | 189,568,873 / 915,287 / 8,593 | COMPLETE model match | 12.553046 | NOT RUN |
| pi100 | 29,842,023 / 260,494 / 4,437 | COMPLETE model match | 3.406247 | NOT RUN |
| log2100 | 32,806,694 / 195,502 / 3,404 | COMPLETE model match | 3.499053 | NOT RUN |
| e100 | 19,956,968 / 104,019 / 2,198 | COMPLETE model match | 2.038669 | NOT RUN |
| phi100 | 191,219,426 / 921,370 / 8,638 | COMPLETE model match | 13.662226 | NOT RUN |
| check_sqrt2100 | 3,652,051 / 6,743 / 88 | COMPLETE model match | 0.280748 | NOT RUN |
| check_phi100 | 3,678,035 / 9,005 / 114 | NOT RUN | — | NOT RUN |
| sqrt2200 | 1,256,100,591 / 3,262,417 / 16,212 | NOT RUN | — | NOT RUN |
| pi200 | 187,495,053 / 916,783 / 8,322 | NOT RUN | — | NOT RUN |
| log2200 | 208,851,367 / 691,283 / 6,428 | NOT RUN | — | NOT RUN |
| e200 | 111,273,406 / 317,208 / 3,590 | NOT RUN | — | NOT RUN |
| phi200 | 1,260,450,876 / 3,270,496 / 16,238 | NOT RUN | — | NOT RUN |
| check_sqrt2200 | 13,453,307 / 12,861 / 88 | COMPLETE model match | 0.964581 | NOT RUN |
| check_phi200 | 13,512,329 / 17,131 / 114 | NOT RUN | — | NOT RUN |
| check_sqrt23 | 5,443 / 221 / 88 | COMPLETE model match | 0.013785 | NOT RUN |
| check_sqrt23003 | 5,443 / 218 / 88 | COMPLETE model match | 0.013294 | NOT RUN |
| check_sqrt23004 | 1,583 / 93 / 46 | COMPLETE model match | 0.009289 | NOT RUN |
| library0 | 2,864 / 192 / 251 | COMPLETE model match | 0.036526 | NOT RUN |

## New evaluator repeats, same patched image (run on Linux by Dot)

| case | matches / attempts | median s | max RSS KiB | bytes per complete record | compiled |
|---|---:|---:|---:|---:|---|
| factor150-wrong | 3/3 | 0.019276 | 15488 | 53,711 | NOT RUN |
| color12-wrong | 3/3 | 0.013613 | 15488 | 264,905 | NOT RUN |
| color60-wrong | 3/3 | 0.013345 | 15488 | 266,207 | NOT RUN |
| check_sqrt23 | 3/3 | 0.020342 | 15488 | 280,068 | NOT RUN |
| check_sqrt23003 | 3/3 | 0.015484 | 15488 | 280,575 | NOT RUN |
| check_sqrt23004 | 3/3 | 0.009743 | 15488 | 146,143 | NOT RUN |
