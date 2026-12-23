# The measurements

SOURCE: run here on Linux, 4 processors, OCaml 4.14.1 and gcc 13.3, not the pinned Windows builds. Raw rows: `results/patched.jsonl`, `results/unpatched.jsonl`. This page's tables: `tools/tables.py`.

## The four programs

Written by hand in `tools/long_programs.py`. No rules, no shared operand, each answers yes or no. Tried with a right and with a spoilt claim.

1. **sum**: walk a list, add it, compare with the claimed sum.
2. **pairs**: are all n entries different? Two loops; each calls itself in last place, and the outer one asks the inner one. A variant in which they call each other is in WALLS.md.
3. **lookup**: n indices looked up in a table of 100 numbers, each compared with a claimed value.
4. **edges**: points with colours; an edge counts plus between two colours and minus within one. Distances as rows, the sum as flag and size.

## Time, memory, record

Seconds are processor time, memory is the highest amount held (KB). *Lines* are events plus the lines of choices, two for each choice; 30,115 lines of program 1 are 26,571 events. Two or three runs went at once, so times scatter: the same run alone took a quarter to a third less. Compare within a row.

| Program | size | lines | record, MB | evaluator now: s / KB | with the patches: s / KB | compiled: s / KB |
|---|---:|---:|---:|---:|---:|---:|
| 1 sum of a list | 5 | 110 | 0.3 | 0.01 / 7,516 | 0.01 / 7,524 | 0.00 / 1,868 |
| 1 sum of a list | 60 | 1,045 | 3.0 | 0.07 / 8,360 | 0.04 / 8,668 | 0.01 / 1,868 |
| 1 sum of a list | 200 | 3,425 | 9.8 | 0.23 / 8,996 | 0.13 / 8,768 | 0.03 / 1,860 |
| 1 sum of a list | 600 | 10,225 | 29.5 | 0.72 / 10,468 | 0.38 / 9,780 | 0.12 / 1,996 |
| 1 sum of a list | 1,770 | 30,115 | 88.2 | 2.14 / 15,556 | 1.24 / 9,472 | 0.32 / 2,116 |
| 1 sum of a list | 6,000 | 102,025 | 301.8 | 9.64 / 33,824 | 5.28 / 10,240 | 1.18 / 2,252 |
| 1 sum of a list | 17,500 | 297,525 | 883.7 | 35.45 / 80,752 | 16.98 / 13,584 | 3.37 / 2,672 |
| 2 every pair | 3 | 153 | 0.4 | 0.01 / 7,508 | 0.01 / 7,652 | 0.00 / 1,868 |
| 2 every pair | 13 | 1,858 | 4.5 | 0.10 / 8,080 | 0.05 / 8,316 | 0.01 / 1,868 |
| 2 every pair | 25 | 6,412 | 15.4 | 0.36 / 8,820 | 0.20 / 8,692 | 0.06 / 1,868 |
| 2 every pair | 45 | 20,082 | 48.7 | 1.11 / 11,856 | 0.56 / 8,660 | 0.15 / 1,868 |
| 2 every pair | 55 | 29,767 | 72.5 | 1.70 / 13,792 | 0.91 / 8,748 | 0.21 / 1,864 |
| 2 every pair | 100 | 96,862 | 236.1 | 7.08 / 28,236 | 3.65 / 8,792 | 0.87 / 1,872 |
| 2 every pair | 178 | 304,303 | 748.2 | 29.96 / 72,212 | 13.93 / 8,964 | 2.90 / 1,868 |
| 3 lookups | 4 | 118 | 0.3 | 0.01 / 7,584 | 0.01 / 7,708 | 0.00 / 1,860 |
| 3 lookups | 45 | 1,102 | 2.9 | 0.07 / 8,540 | 0.05 / 8,720 | 0.01 / 1,864 |
| 3 lookups | 150 | 3,622 | 9.6 | 0.23 / 9,048 | 0.11 / 8,736 | 0.04 / 1,856 |
| 3 lookups | 450 | 10,822 | 28.8 | 0.65 / 10,296 | 0.33 / 9,036 | 0.07 / 1,864 |
| 3 lookups | 1,250 | 30,022 | 80.3 | 1.86 / 14,644 | 1.02 / 9,460 | 0.21 / 1,988 |
| 3 lookups | 4,200 | 100,822 | 269.9 | 8.32 / 30,272 | 3.63 / 9,880 | 0.93 / 2,128 |
| 3 lookups | 12,400 | 297,622 | 804.3 | 30.35 / 75,584 | 13.08 / 13,160 | 3.49 / 2,536 |
| 4 edges with signs | 3 | 256 | 0.8 | 0.02 / 8,484 | 0.01 / 9,060 | 0.00 / 1,880 |
| 4 edges with signs | 9 | 1,777 | 6.3 | 0.14 / 8,876 | 0.08 / 9,848 | 0.02 / 1,880 |
| 4 edges with signs | 17 | 6,131 | 22.1 | 0.47 / 9,632 | 0.24 / 9,912 | 0.07 / 1,880 |
| 4 edges with signs | 31 | 19,923 | 73.1 | 1.57 / 12,616 | 0.84 / 10,436 | 0.21 / 2,008 |
| 4 edges with signs | 38 | 29,751 | 109.5 | 2.49 / 15,516 | 1.48 / 10,756 | 0.46 / 2,136 |
| 4 edges with signs | 70 | 100,069 | 371.3 | 10.44 / 31,952 | 5.44 / 11,028 | 1.60 / 2,404 |
| 4 edges with signs | 123 | 307,979 | 1157.0 | 42.55 / 78,556 | 18.55 / 12,572 | 5.84 / 2,680 |

- **Memory with the patches** follows the input, not the run: program 2 has 178 entries and stays at 9 MB, program 1 has 17,500 entries and takes 13.6 MB.
- **The compiled side** has no part that grows with the run.
- Both sides gave the same record in all 56 pairs of runs (28 sizes, each with the evaluator as it is and with the patches).

## Bytes for each kind of line

Number of lines × mean length:

| Program | local | literal | get | length | tuple | call | compare | add | sub | choice lines | entry | projection |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| sum 1,770 | 15,937 × 2,521 | 1,776 × 2,819 | 1,773 × 4,297 | 1 × 2,677 | - | 1,771 × 3,469 | 1,772 × 3,671 | 3,540 × 5,296 | - | 3,544 × 1,121 | 1 × 1,997 | 1 × 529 |
| sum 17,500 | 157,507 × 2,549 | 17,506 × 2,851 | 17,503 × 4,354 | 1 × 2,685 | - | 17,501 × 3,522 | 17,502 × 3,416 | 35,000 × 5,575 | - | 35,004 × 1,129 | 1 × 2,002 | 1 × 530 |
| pairs 55 | 14,029 × 2,262 | 1,652 × 2,794 | 1,540 × 3,492 | 1 × 2,647 | - | 1,596 × 3,151 | 3,081 × 3,756 | 1,595 × 4,403 | - | 6,272 × 1,133 | 1 × 1,993 | 1 × 529 |
| pairs 178 | 143,917 × 2,285 | 16,289 × 2,853 | 15,931 × 3,537 | 1 × 2,655 | - | 16,110 × 3,203 | 31,863 × 3,720 | 16,109 × 4,570 | - | 64,082 × 1,136 | 1 × 1,998 | 1 × 530 |
| lookup 1,250 | 15,006 × 2,353 | 1,256 × 2,973 | 3,754 × 3,451 | 1 × 2,993 | - | 1,251 × 3,440 | 2,501 × 4,699 | 1,250 × 4,808 | - | 5,002 × 1,248 | 1 × 2,000 | 1 × 532 |
| lookup 12,400 | 148,806 × 2,373 | 12,406 × 3,005 | 37,204 × 3,478 | 1 × 2,996 | - | 12,401 × 3,479 | 24,801 × 4,674 | 12,400 × 5,083 | - | 49,602 × 1,257 | 1 × 2,001 | 1 × 533 |
| edges 38 | 13,357 × 3,651 | 2,899 × 3,953 | 2,896 × 5,198 | 1 × 2,804 | 704 × 4,439 | 1,483 × 4,562 | 1,840 × 4,931 | 1,126 × 5,787 | 356 × 6,980 | 5,088 × 1,228 | 1 × 1,997 | 1 × 529 |
| edges 123 | 137,329 × 3,734 | 30,270 × 4,024 | 30,266 × 5,293 | 1 × 2,813 | 7,504 × 4,506 | 15,253 × 4,651 | 19,031 × 5,111 | 11,475 × 6,022 | 3,777 × 7,148 | 53,072 × 1,208 | 1 × 2,002 | 1 × 530 |

## A formula for the size

`tools/formula.py` walks the program with its input, without running either side, and adds for each line

    context + kind + 108·A + 196·O + 142·Q + 163·P + digits read + counters

- *context*: the length of the part `start_context`, the same in every line (about 500 here, more with long names and large grants)
- *kind*: 1,650 for `local`, 1,710 `literal`, 1,850 `call`, 2,160 `tuple`, 2,960 `get`, 3,090 `compare`, 3,190 `add`, 3,420 `sub`, 1,030 for the two lines of a choice
- *A*: arguments already paid that wait in open calls, on every level; *O*: such open argument lists
- *Q*, *P*: the same for operands
- *digits read*: 64 bytes for each binary digit in `add` and `sub`, 140 in `compare`
- *counters*: small terms for the growing length of the numbers themselves

The coefficients were fitted on nine small runs (at most 20,000 lines) and are in `tools/formula.json`. How far it is off, for runs up to ten times and more as long:

~~~
edges       38  events and structures   29751  predicted     109558804  measured     109491297  off by +0.06%
edges       70  events and structures  100069  predicted     371487811  measured     371319695  off by +0.05%
edges      123  events and structures  307979  predicted    1156353661  measured    1156996633  off by -0.06%
lookup    1250  events and structures   30022  predicted      80663166  measured      80314709  off by +0.43%
lookup    4200  events and structures  100822  predicted     271085022  measured     269944928  off by +0.42%
lookup   12400  events and structures  297622  predicted     809029374  measured     804305698  off by +0.59%
pairs       55  events and structures   29767  predicted      72373349  measured      72465973  off by -0.13%
pairs      100  events and structures   96862  predicted     235647351  measured     236123904  off by -0.20%
pairs      178  events and structures  304303  predicted     747742188  measured     748247593  off by -0.07%
sum       1770  events and structures   30115  predicted      88333966  measured      88175061  off by +0.18%
sum       6000  events and structures  102025  predicted     301582718  measured     301821294  off by -0.08%
sum      17500  events and structures  297525  predicted     884206610  measured     883707431  off by +0.06%
~~~

Largest error of all 28: 1.25%, for a run of 153 lines. Limits: fitted for names of 1 to 6 letters, no `let` and no rules; the program must be one that the tool can walk.

## Where the time goes

`results/profiles.txt`, program 1 at 30,115 and 297,525 lines, each program measured by samples:

| | 30,115 lines | 297,525 lines | per line |
|---|---:|---:|---|
| Evaluator now | 2.09 s | 23.57 s | 69 → 79 µs: worse than in proportion |
| With the patches | 0.99 s | 10.26 s | 33 → 34 µs |
| Image | 0.21 s | 2.00 s | 6.8 → 6.7 µs |

- **Evaluator:** about 80% of the time is writing text (SOURCE, a profile with callers at 10,000 lines). Half of that writes a line for a stop that doesn't happen: before each hold the line of a possible stop is made ready.
- **What grew out of proportion:** the collector going over the ledger that nobody reads (4.5% → 12% of the time), and `List.nth`.
- **Image:** nearly all of it copies short pieces of text into the line (`append`, `strlen`, `memmove`, `string`). Nothing grows. Patches for that exist on other branches and were not touched here.
