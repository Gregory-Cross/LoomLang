# Exact model comparisons, same source wrapper

Old is 0361 graph plus new gcd/power for hypothetical old implementation; these two were not historical public names. W totals by op and sign cost isolated across same magnitude. No native elapsed inference.

| op | cases | old W,C | draft W,C | draft W lower / same / more |
|---|---:|---|---|---|
| add | 868 | [192784, 15224] | [192784, 15224] | 0/868/0 |
| check | 578 | [295970, 20723] | [250166, 16533] | 124/454/0 |
| cmp | 868 | [131748, 8662] | [131748, 8662] | 0/868/0 |
| div | 868 | [437187, 37693] | [372453, 29941] | 444/32/392 |
| frac_add | 121 | [479293, 36544] | [268742, 18959] | 121/0/0 |
| frac_div | 121 | [413741, 30844] | [246644, 17195] | 120/0/1 |
| frac_mul | 121 | [407093, 30113] | [242288, 16519] | 121/0/0 |
| frac_read | 168 | [166445, 12123] | [117947, 8301] | 120/48/0 |
| frac_sub | 121 | [479526, 36555] | [268975, 18970] | 121/0/0 |
| fromnat | 101 | [7768, 606] | [7768, 606] | 0/101/0 |
| gcd | 868 | [1615316, 130922] | [666598, 43374] | 808/32/28 |
| mul | 868 | [2000158, 251190] | [444654, 22821] | 811/31/26 |
| neg | 104 | [13757, 1201] | [13757, 1201] | 0/104/0 |
| power | 159 | [563915, 50877] | [239735, 17907] | 129/23/7 |
| size | 104 | [9400, 659] | [9400, 659] | 0/104/0 |
| sub | 868 | [192982, 15249] | [192982, 15249] | 0/868/0 |

| magnitude width label | op | PP old→draft | PN old→draft | NP old→draft | NN old→draft |
|---:|---|---|---|---|---|
| 4 | add | 182→182 | 256→256 | 224→224 | 227→227 |
| 4 | sub | 224→224 | 227→227 | 182→182 | 256→256 |
| 4 | cmp | 172→172 | 134→134 | 134→134 | 172→172 |
| 4 | mul | 1142→249 | 1265→372 | 1265→372 | 1216→323 |
| 4 | div | 476→364 | 538→426 | 581→469 | 617→505 |
| 4 | gcd | 1115→793 | 1152→830 | 1152→830 | 1189→867 |
| 8 | add | 226→226 | 340→340 | 288→288 | 287→287 |
| 8 | sub | 288→288 | 287→287 | 226→226 | 340→340 |
| 8 | cmp | 208→208 | 150→150 | 150→150 | 208→208 |
| 8 | mul | 2434→409 | 2621→596 | 2621→596 | 2548→523 |
| 8 | div | 612→460 | 686→534 | 765→613 | 813→661 |
| 8 | gcd | 2055→1089 | 2112→1146 | 2112→1146 | 2169→1203 |
| 16 | add | 302→302 | 488→488 | 400→400 | 399→399 |
| 16 | sub | 400→400 | 399→399 | 302→302 | 488→488 |
| 16 | cmp | 268→268 | 174→174 | 174→174 | 268→268 |
| 16 | mul | 6238→905 | 6541→1208 | 6541→1208 | 6424→1091 |
| 16 | div | 852→632 | 950→730 | 1089→869 | 1161→941 |
| 16 | gcd | 4623→1633 | 4716→1726 | 4716→1726 | 4809→1819 |
| 32 | add | 442→442 | 764→764 | 608→608 | 607→607 |
| 32 | sub | 608→608 | 607→607 | 442→442 | 764→764 |
| 32 | cmp | 376→376 | 214→214 | 214→214 | 376→376 |
| 32 | mul | 18650→2649 | 19173→3172 | 19173→3172 | 18972→2971 |
| 32 | div | 1300→956 | 1446→1102 | 1693→1349 | 1813→1469 |
| 32 | gcd | 12503→2673 | 12664→2834 | 12664→2834 | 12825→2995 |
| 64 | add | 710→710 | 1296→1296 | 1008→1008 | 1007→1007 |
| 64 | sub | 1008→1008 | 1007→1007 | 710→710 | 1296→1296 |
| 64 | cmp | 580→580 | 286→286 | 286→286 | 580→580 |
| 64 | mul | 62358→9193 | 63309→10144 | 63309→10144 | 62944→9779 |
| 64 | div | 2164→1584 | 2406→1826 | 2857→2277 | 3073→2493 |
| 64 | gcd | 39007→4705 | 39300→4998 | 39300→4998 | 39593→5291 |
| 128 | add | 1234→1234 | 2340→2340 | 1792→1792 | 1791→1791 |
| 128 | sub | 1792→1792 | 1791→1791 | 1234→1234 | 2340→2340 |
| 128 | cmp | 976→976 | 422→422 | 422→422 | 976→976 |
| 128 | mul | 224466→34553 | 226261→36348 | 226261→36348 | 225572→35659 |
| 128 | div | 3860→2820 | 4294→3254 | 5141→4101 | 5549→4509 |
| 128 | gcd | 134311→8721 | 134864→9274 | 134864→9274 | 135417→9827 |

Small widths1,2 duplicate earlier grid rows and are not double counted; exact model archive identifies same inputs. Signs matched magnitudes but offset payload width may differ at powers of two; not an isolated physical sign-bit cost. At128 mul PP draft34553 vs mixed36348 (+1795), NN35659 (+1106); div PP2820 vs PN3254 (+434), NP4101 (+1281), NN4509 (+1689). Natural kernel shares width-dependent work, sign overhead includes extra guards and magnitude conversion/formation.

Independent-reader offset alternative model: 4225/4225 correct, all4225 lower W than existing draft div in frozen grid. Min/max saved=(1, 226). Four corresponding actual sign cases matched. Not universal: −1/2097153 costs 572 W with div and 576 with div_offset, −1/(2^128−1) 1480 and 1920, −b/b at b=2^128−1 3200 and 3743. Part of the gain is not the offset: div also pays a product by weight one. With a bare divmod in div, −7/3 costs 369 (438 before, 339 with the offset) and 7/3 costs 280 (349 before, 282 with the offset).
