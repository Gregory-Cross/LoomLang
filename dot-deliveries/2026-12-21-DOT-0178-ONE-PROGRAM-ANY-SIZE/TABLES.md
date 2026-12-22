# Measured tables

**INFERENCE.** Paid steps are committed charged events, not units of work. A pair shown as W / C is exact logical debit. Formed misses are distinct content-intern misses, not logical construction cells. CAPPED rows are incomplete prefixes, never full-program cost claims.

## Whole programs by matrix representation

| t | Matrix design | Outcome | Rank | Paid steps | W / C | Frames | Formed misses | Reaches |
|---|---|---|---|---|---|---|---|---|
| 4 | clock | returned | 2 | 2,365 | 6,430 / 743 | 5 | 119 | 2,819 |
| 4 | index | returned | 2 | 2,263 | 6,587 / 668 | 5 | 107 | 2,712 |
| 4 | scan | returned | 2 | 2,085 | 6,142 / 629 | 5 | 104 | 2,484 |
| 6 | clock | returned | 4 | 36,192 | 74,186 / 8,688 | 5 | 1,310 | 42,548 |
| 6 | index | returned | 4 | 38,624 | 106,908 / 10,814 | 5 | 1,271 | 45,592 |
| 6 | scan | returned | 4 | 67,341 | 222,635 / 16,837 | 5 | 1,256 | 80,558 |
| 8 | clock | returned | 8 | 2,161,985 | 3,697,635 / 500,145 | 5 | 71,997 | 2,521,812 |
| 8 | index | returned | 8 | 2,365,017 | 5,948,674 / 676,833 | 5 | 71,775 | 2,767,995 |
| 8 | scan | returned | 8 | 5,089,029 | 17,307,532 / 1,248,976 | 5 | 71,670 | 6,085,781 |

## Phase breakdown for all whole programs

Each cell is paid events : W / C, excluding the caller's boundary event. Outer contains entry, argument setup and caller-site debits.

| t | Arm | Pairings | Clock setup | Matrix/walks | Rank | Outer |
|---|---|---|---|---|---|---|
| 4 | clock | 1,521 : 4,989 / 553 | 14 : 103 / 9 | 494 : 718 / 69 | 294 : 510 / 87 | 42 : 110 / 25 |
| 4 | index | 1,347 : 4,155 / 406 | — | 584 : 1,818 / 153 | 294 : 510 / 87 | 38 : 104 / 22 |
| 4 | scan | 480 : 1,068 / 223 | — | 1,276 : 4,493 / 299 | 294 : 510 / 87 | 35 : 71 / 20 |
| 6 | clock | 8,595 : 29,563 / 2,903 | 24 : 182 / 16 | 12,272 : 18,272 / 1,245 | 15,259 : 26,059 / 4,499 | 42 : 110 / 25 |
| 6 | index | 7,725 : 25,333 / 2,198 | — | 15,602 : 55,412 / 4,095 | 15,259 : 26,059 / 4,499 | 38 : 104 / 22 |
| 6 | scan | 2,445 : 4,768 / 1,073 | — | 49,602 : 191,737 / 11,245 | 15,259 : 26,059 / 4,499 | 35 : 71 / 20 |
| 8 | clock | 62,724 : 221,122 / 20,567 | 34 : 260 / 24 | 675,992 : 1,020,812 / 55,965 | 1,423,193 : 2,455,317 / 423,564 | 42 : 124 / 25 |
| 8 | index | 56,634 : 191,092 / 15,842 | — | 885,152 : 3,302,147 / 237,405 | 1,423,193 : 2,455,317 / 423,564 | 38 : 118 / 22 |
| 8 | scan | 17,049 : 31,597 / 7,337 | — | 3,648,752 : 14,820,542 / 818,055 | 1,423,193 : 2,455,317 / 423,564 | 35 : 76 / 20 |

## Record volume

**INFERENCE.** Exact compact bytes stream the packet's own ASCII JSON plus LF using the exact grant; no whole trace is stored. Expanded sizes are hypotheses shown below, not captures, claimed bounds, compression ratios or estimates of future Loom serializers. One paid event can leave many private fragments; these scenarios fold their combined assumed size into its record class. Decimal 1 MB = 1,000,000 bytes.

| Modeled record kind | t=6 count | t=8 count | Expanded bytes each: low | high |
|---|---|---|---|---|
| add | 12 | 19 | 3,600 | 8,500 |
| analysis-enter | 4,868 | 295,538 | 350 | 1,000 |
| analysis-select | 4,868 | 295,538 | 350 | 1,000 |
| call | 2,300 | 133,478 | 2,600 | 6,600 |
| case | 1,495 | 98,413 | 2,800 | 6,500 |
| compare | 627 | 4,635 | 3,600 | 8,500 |
| entry | 1 | 1 | 1,700 | 4,200 |
| get | 5,836 | 372,345 | 2,500 | 6,000 |
| let-extension | 1,489 | 64,290 | 350 | 1,000 |
| literal | 5,298 | 318,924 | 1,700 | 4,200 |
| local | 19,093 | 1,135,683 | 1,700 | 4,200 |
| tuple | 1,530 | 98,487 | 2,800 | 6,500 |

| t | Records | Exact compact bytes | Expanded low bytes | Expanded high bytes |
|---|---|---|---|---|
| 6 | 47,417 | 10,041,600 | 76,735,550 | 188,961,400 |
| 8 | 2,817,351 | 635,131,652 | 4,548,191,400 | 11,199,153,400 |

