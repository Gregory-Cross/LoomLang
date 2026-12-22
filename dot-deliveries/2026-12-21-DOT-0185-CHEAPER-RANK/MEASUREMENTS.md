# Measured rows

**INFERENCE · Desk model only.** W and C are logical allowance units. Records are modeled paid, structural and refusal rows. A capped row gives only its prefix.

## Exact returned documents

| Subject | Verified H entries | Rank | Paid | (W, C) | Frames | Records | Readable B | Minified B | Margin to 16,300 B |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | 9 | 2 | 2,365 | (6,430, 743) | 5 | 3,128 | 60,094 | 20,505 | -4,205 |
| 6 | 225 | 4 | 36,192 | (74,186, 8,688) | 5 | 47,417 | 60,096 | 20,507 | -4,207 |
| 8 (tight C) | 11,025 | 8 | 1,492,393 | (2,546,984, 327,574) | 55 | 2,078,764 | 58,903 | 15,999 | 301 |
| 8 (recommended) | 11,025 | 8 | 1,384,669 | (2,522,590, 370,420) | 55 | 1,858,633 | 57,022 | 15,498 | 802 |

## Grouping calibration at the 64-frame cap

| t | Group | Rank/status | Paid | (W, C) | Frames | Records |
|---|---|---|---:|---:|---:|---:|
| 4 | fold | 2 | 2,365 | (6,430, 743) | 5 | 3,128 |
| 4 | 1 | 2 | 2,321 | (6,356, 728) | 5 | 3,071 |
| 4 | 2 | 2 | 2,309 | (6,342, 728) | 5 | 3,061 |
| 4 | 4 | 2 | 2,302 | (6,333, 728) | 5 | 3,055 |
| 4 | 8 | 2 | 2,302 | (6,333, 728) | 5 | 3,055 |
| 4 | 16 | 2 | 2,302 | (6,333, 728) | 5 | 3,055 |
| 4 | 32 | 2 | 2,302 | (6,333, 728) | 5 | 3,055 |
| 6 | fold | 4 | 36,192 | (74,186, 8,688) | 5 | 47,417 |
| 6 | 1 | 4 | 32,048 | (66,682, 7,008) | 17 | 42,209 |
| 6 | 2 | 4 | 31,145 | (65,751, 7,008) | 10 | 41,481 |
| 6 | 4 | 4 | 30,662 | (65,240, 7,008) | 6 | 41,089 |
| 6 | 8 | 4 | 30,452 | (65,030, 7,008) | 5 | 40,921 |
| 6 | 16 | 4 | 30,312 | (64,890, 7,008) | 5 | 40,809 |
| 6 | 32 | 4 | 30,312 | (64,890, 7,008) | 5 | 40,809 |
| 8 | fold | 8 | 2,161,985 | (3,697,635, 500,145) | 5 | 2,817,351 |
| 8 | 1 | CAPPED | 740,371 | (1,244,700, 76,682) | 64 | 961,319 |
| 8 | 2 | 8 | 1,624,101 | (2,790,103, 315,525) | 55 | 2,186,475 |
| 8 | 4 | 8 | 1,577,872 | (2,743,780, 315,525) | 29 | 2,149,473 |
| 8 | 8 | 8 | 1,554,338 | (2,720,152, 315,525) | 16 | 2,130,627 |
| 8 | 16 | 8 | 1,542,665 | (2,708,291, 315,525) | 9 | 2,121,251 |
| 8 | 32 | 8 | 1,536,785 | (2,702,411, 315,525) | 6 | 2,116,547 |

## Alternative calibration, excluding the rejected trim draft

Rank W and matrix W count work inside that outer callee, not unrelated setup.

| t | Arm | k | Paid | Total W | Total C | Rank W | Matrix W | Frames | Records |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 4 | skinny | 8 | 2,298 | 6,325 | 722 | 405 | 718 | 5 | 3,051 |
| 4 | trim | 8 | 2,284 | 6,289 | 700 | 369 | 718 | 5 | 3,044 |
| 4 | sym | 8 | 2,210 | 6,338 | 799 | 405 | 620 | 5 | 2,913 |
| 4 | trim-sym | 8 | 2,196 | 6,302 | 777 | 369 | 620 | 5 | 2,906 |
| 6 | skinny | 8 | 30,368 | 64,890 | 6,924 | 16,763 | 18,272 | 5 | 40,837 |
| 6 | trim | 8 | 30,055 | 63,539 | 6,300 | 15,412 | 18,272 | 5 | 41,376 |
| 6 | sym | 8 | 26,881 | 61,632 | 8,189 | 16,763 | 14,663 | 5 | 35,824 |
| 6 | trim-sym | 8 | 26,568 | 60,281 | 7,565 | 15,412 | 14,663 | 5 | 36,363 |
| 8 | skinny | 8 | 1,549,109 | 2,714,139 | 314,349 | 1,471,821 | 1,020,812 | 16 | 2,125,398 |
| 8 | trim | 8 | 1,535,019 | 2,617,347 | 271,723 | 1,375,029 | 1,020,812 | 16 | 2,209,403 |
| 8 | sym | 8 | 1,328,827 | 2,466,629 | 370,424 | 1,471,821 | 771,152 | 16 | 1,816,710 |
| 8 | trim-sym | 8 | 1,314,737 | 2,369,837 | 327,798 | 1,375,029 | 771,152 | 16 | 1,900,715 |
| 8 | sym-special | 2 | 1,384,669 | 2,522,590 | 370,420 | 1,527,857 | 771,152 | 55 | 1,858,633 |
| 8 | compact-trim | 2 | 1,492,393 | 2,546,984 | 327,574 | 1,552,937 | 770,942 | 55 | 2,078,764 |

## First unpaid event on each exact one-short grant

| t | Reduced grant | Operation / site / visit | Paid prefix | Request (W,C) | Deficit (W,C) |
|---|---|---|---:|---|---|
| 4 | W−1 | `local` / `eliminate.s0018` / 1 | 2,364 | (1, 0) | (1, 0) |
| 4 | C−1 | `case` / `eliminate.s0009` / 3 | 2,355 | (3, 2) | (0, 1) |
| 6 | W−1 | `local` / `eliminate.s0018` / 1 | 36,191 | (1, 0) | (1, 0) |
| 6 | C−1 | `case` / `eliminate.s0009` / 15 | 36,182 | (3, 2) | (0, 1) |
| 8 (tight C) | W−1 | `local` / `eliminate.4` / 1 | 1,492,392 | (1, 0) | (1, 0) |
| 8 (tight C) | C−1 | `case` / `eliminate.9` / 105 | 1,491,696 | (3, 2) | (0, 1) |
| 8 (recommended) | W−1 | `local` / `eliminate.I` / 1 | 1,384,668 | (1, 0) | (1, 0) |
| 8 (recommended) | C−1 | `case` / `eliminate.9` / 105 | 1,384,659 | (3, 2) | (0, 1) |

## Local checks

| Exact k=2 local probe | Returned encoded row |
|---|---:|
| correct | 11 |
| drop-final-group | 5 |
| repeat-final-group | 23 |
| wrong-truth | 15 |

The prefixed-one binary encoding keeps true leading zero positions.
The missing/repeated final group and wrong truth-table entry all
differ from the checked positive; these are not claims about detecting
them from a final matrix rank.

| Residual suffix shape | Model result |
|---|---|
| left-longer | 9 |
| right-longer | 9 |
| left-empty | 13 |
| right-empty | 13 |
| bad-left-tail-shape | this packet promises a natural result |
