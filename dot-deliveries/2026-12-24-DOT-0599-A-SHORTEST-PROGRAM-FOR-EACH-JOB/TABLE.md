# Measured paired costs

A3 = old source on E3; A4 same source on E4; B4 rewritten source on E4.
W/C = exact logical work/construction, bytes = ordinary whole-record UTF-8 bytes.
RSS is measured host peak KiB, not logical live storage. Full rows in PRIMARY-TABLE.tsv.

| Job | n | A3 W/C | A4 W/C | B4 W/C | A4 → B4 record bytes | A4 → B4 RSS KiB |
|---|---:|---:|---:|---:|---:|---:|
| gcd | 4 | 686/45 | 686/45 | 268/19 | 266520 → 108811 | 10176 → 10176 |
| gcd | 8 | 1067/75 | 1067/75 | 285/20 | 397219 → 108813 | 10176 → 10176 |
| gcd | 16 | 1864/141 | 1864/141 | 314/21 | 659467 → 108880 | 10176 → 10176 |
| gcd | 32 | 3577/287 | 3577/287 | 331/22 | 1183718 → 108894 | 10176 → 10176 |
| powmod | 4 | 1861/126 | 1861/126 | 1096/82 | 918680 → 335152 | 10176 → 10176 |
| powmod | 8 | 4056/290 | 4056/290 | 1527/109 | 1872347 → 418415 | 10176 → 10176 |
| powmod | 16 | 8347/604 | 8347/604 | 1699/116 | 3761394 → 501370 | 10176 → 10172 |
| powmod | 32 | 16898/1236 | 16898/1236 | 1949/132 | 7501519 → 584312 | 10264 → 10176 |
| sqrt | 4 | 599/47 | 599/47 | 1632/121 | 172442 → 345579 | 10176 → 10176 |
| sqrt | 8 | 1300/115 | 1300/115 | 2683/209 | 322820 → 469982 | 10180 → 10176 |
| sqrt | 16 | 2865/283 | 2865/283 | 3927/321 | 625799 → 594949 | 10176 → 10176 |
| sqrt | 32 | 6584/677 | 6584/677 | 5396/457 | 1232745 → 720346 | 10176 → 10176 |
| digits10 | 4 | 8953/909 | 8953/909 | 481/44 | 2256895 → 191556 | 10176 → 10176 |
| digits10 | 8 | 19379/2037 | 19379/2037 | 619/52 | 4463331 → 273862 | 10176 → 10180 |
| digits10 | 16 | 40953/4507 | 40953/4507 | 665/55 | 8581258 → 273615 | 10176 → 10176 |
| digits10 | 32 | 86081/9913 | 86081/9913 | 706/63 | 16752653 → 273658 | 10176 → 10176 |
| ones | 4 | 405/27 | 405/27 | 447/27 | 192831 → 161567 | 10176 → 10176 |
| ones | 8 | 850/59 | 850/59 | 1005/71 | 356962 → 302571 | 10176 → 10176 |
| ones | 16 | 1811/135 | 1811/135 | 2441/213 | 687622 → 587056 | 10264 → 10176 |
| ones | 32 | 3952/315 | 3952/315 | 6485/703 | 1349030 → 1156973 | 10264 → 10176 |
| parity | 4 | 481/32 | 481/32 | 328/25 | 233684 → 118865 | 10176 → 10176 |
| parity | 8 | 962/64 | 962/64 | 587/59 | 432448 → 156194 | 10176 → 10264 |
| parity | 16 | 1967/134 | 1967/134 | 1032/138 | 832103 → 193936 | 10176 → 10176 |
| parity | 32 | 4132/288 | 4132/288 | 1875/322 | 1632076 → 231942 | 10176 → 10176 |
| testset | 4 | 665/50 | 665/50 | 140/13 | 340347 → 51830 | 10176 → 10172 |
| testset | 8 | 1517/131 | 1517/131 | 188/21 | 628514 → 51867 | 10176 → 10176 |
| testset | 16 | 3779/396 | 3779/396 | 280/37 | 1207618 → 51962 | 10176 → 10176 |
| testset | 32 | 10381/1325 | 10381/1325 | 444/69 | 2369166 → 52127 | 10176 → 10176 |
| membership | 4 | 258/17 | 258/17 | 63/2 | 148439 → 31557 | 10176 → 10176 |
| membership | 8 | 484/31 | 484/31 | 77/2 | 235373 → 31558 | 10176 → 10176 |
| membership | 16 | 978/61 | 978/61 | 99/2 | 410290 → 31581 | 10176 → 10176 |
| membership | 32 | 2024/127 | 2024/127 | 137/2 | 761550 → 31597 | 10176 → 10164 |
| reverse | 4 | 329/34 | 329/34 | 329/34 | 190761 → 190761 | 10176 → 10176 |
| reverse | 8 | 684/68 | 684/68 | 684/68 | 352618 → 352618 | 10176 → 10176 |
| reverse | 16 | 1436/142 | 1436/142 | 1436/142 | 678665 → 678665 | 10176 → 10176 |
| reverse | 32 | 3096/304 | 3096/304 | 3096/304 | 1330824 → 1330824 | 10176 → 10176 |
| max | 4 | 329/24 | 329/24 | 329/24 | 172212 → 172212 | 10176 → 10176 |
| max | 8 | 796/54 | 796/54 | 796/54 | 355283 → 355283 | 10176 → 10176 |
| max | 16 | 1820/120 | 1820/120 | 1820/120 | 725645 → 725645 | 10176 → 10176 |
| max | 32 | 4068/266 | 4068/266 | 4068/266 | 1465937 → 1465937 | 10176 → 10176 |
| dot | 4 | 1513/106 | 1513/106 | 733/47 | 831327 → 324074 | 10176 → 10176 |
| dot | 8 | 3218/236 | 3218/236 | 1554/109 | 1659878 → 601180 | 10176 → 10176 |
| dot | 16 | 6984/531 | 6984/531 | 3291/249 | 3451091 → 1156981 | 10176 → 10176 |
| dot | 32 | 14523/1133 | 14523/1133 | 7025/559 | 6925467 → 2269126 | 10176 → 10176 |
| lex | 4 | 361/24 | 361/24 | 54/2 | 214908 → 30494 | 10176 → 10176 |
| lex | 8 | 806/53 | 806/53 | 74/2 | 412832 → 30496 | 10176 → 10176 |
| lex | 16 | 1755/118 | 1755/118 | 110/2 | 811167 → 30525 | 10176 → 10176 |
| lex | 32 | 3828/263 | 3828/263 | 178/2 | 1608108 → 30534 | 10176 → 10176 |

## Measured W crossover (tested sizes only)

| Job | First tested suffix of all W wins | Notes |
|---|---|---|
| gcd | 4 | C wins 4, 8, 16, 32 |
| powmod | 4 | C wins 4, 8, 16, 32 |
| sqrt | 32 | C wins 32 |
| digits10 | 4 | C wins 4, 8, 16, 32 |
| ones | none | C wins none |
| parity | 4 | C wins 4, 8 |
| testset | 4 | C wins 4, 8, 16, 32 |
| membership | 4 | C wins 4, 8, 16, 32 |
| reverse | none | C wins none |
| max | none | C wins none |
| dot | 4 | C wins 4, 8, 16, 32 |
| lex | 4 | C wins 4, 8, 16, 32 |

## Extra controls (same original programs)

| Job | Control | A4 W/C | B4 W/C |
|---|---|---:|---:|
| membership | early | 85/9 | 204/33 |
| membership | miss | 2120/134 | 139/4 |
| lex | early | 188/15 | 178/2 |
| lex | equal | 3928/271 | 178/2 |

## Independent reader supplement, W/C

| Job | n or query | Arm | W/C |
|---|---:|---|---:|
| gcdguard | 2 | div4 | 296/22 |
| gcdguard | 2 | double4 | 589/41 |
| gcdguard | 2 | sub3 | 584/42 |
| gcdguard | 2 | sub4 | 584/42 |
| gcdguard | 4 | div4 | 319/22 |
| gcdguard | 4 | double4 | 659/45 |
| gcdguard | 4 | sub3 | 644/44 |
| gcdguard | 4 | sub4 | 644/44 |
| gcdguard | 8 | div4 | 342/22 |
| gcdguard | 8 | double4 | 713/49 |
| gcdguard | 8 | sub3 | 696/46 |
| gcdguard | 8 | sub4 | 696/46 |
| gcdguard | 16 | div4 | 373/22 |
| gcdguard | 16 | double4 | 779/53 |
| gcdguard | 16 | sub3 | 768/48 |
| gcdguard | 16 | sub4 | 768/48 |
| gcdguard | 32 | div4 | 388/22 |
| gcdguard | 32 | double4 | 841/57 |
| gcdguard | 32 | sub3 | 804/50 |
| gcdguard | 32 | sub4 | 804/50 |
| gcdlarge | 16 | div4 | 420/25 |
| gcdlarge | 16 | double4 | 1004/71 |
| gcdlarge | 16 | sub3 | 3823/276 |
| gcdlarge | 16 | sub4 | 3823/276 |
| readermember | 0 | dense4 | 46/5 |
| readermember | 0 | literal4 | 28/2 |
| readermember | 0 | packed4 | 84/7 |
| readermember | 0 | scan4 | 75/6 |
| readermember | 1 | dense4 | 46/5 |
| readermember | 1 | literal4 | 79/6 |
| readermember | 1 | packed4 | 83/6 |
| readermember | 1 | scan4 | 314/21 |
| readermember | 2 | dense4 | 48/5 |
| readermember | 2 | literal4 | 57/4 |
| readermember | 2 | packed4 | 76/5 |
| readermember | 2 | scan4 | 163/11 |
| readermember | 5 | dense4 | 60/5 |
| readermember | 5 | literal4 | 93/6 |
| readermember | 5 | packed4 | 71/2 |
| readermember | 5 | scan4 | 264/17 |
| readermember | 6 | dense4 | 54/5 |
| readermember | 6 | literal4 | 93/6 |
| readermember | 6 | packed4 | 71/2 |
| readermember | 6 | scan4 | 328/21 |
| readermember | 16 | dense4 | 50/5 |
| readermember | 16 | literal4 | 101/6 |
| readermember | 16 | packed4 | 68/2 |
| readermember | 16 | scan4 | 336/21 |
| readerones | 4 | groups4 | 462/31 |
| readerones | 4 | shift4 | 443/26 |
| readerones | 4 | tuple3 | 401/26 |
| readerones | 4 | tuple4 | 401/26 |
| readerones | 8 | groups4 | 867/76 |
| readerones | 8 | shift4 | 997/69 |
| readerones | 8 | tuple3 | 842/57 |
| readerones | 8 | tuple4 | 842/57 |
| readerones | 16 | groups4 | 1600/188 |
| readerones | 16 | shift4 | 2429/210 |
| readerones | 16 | tuple3 | 1799/132 |
| readerones | 16 | tuple4 | 1799/132 |
| testclear | 32 | A3 | 10381/1325 |
| testclear | 32 | A4 | 10381/1325 |
| testclear | 32 | B4 | 444/69 |
