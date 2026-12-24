# The numbers

SOURCE, run here, on an evaluator built from the base with the eight patches (OCaml 4.14.1). Raw rows: `results/`. Seconds were taken with up to four other runs or a Lean build beside them: rough. Each cell: work / construction; record lines, MB (a million bytes); seconds.

## A: how many primes below N

| N | A's trial division, edition 4 | A, edition 4 | shorter, edition 4 (`school`) | the same, odd numbers only | **rival, edition 3** (`cells3`) |
|---|---|---|---|---|---|
| 30 | 18,805/1,316; 2,393, 7.3 MB; 0.2 | 15,312/2,267; 1,100, 3.5 MB; 0.3 | 10,984/1,571; 631, 1.8 MB; 0.1 | not kept | **2,150/300**; 761, 2.2 MB; 0.2 |
| 100 | 96,748/7,042; 11,090, 34.6 MB; 2.1 | 66,412/13,657; 2,244, 7.6 MB; 0.5 | 41,211/7,916; 1,151, 3.4 MB; 0.2 | 18,882/3,195; 795, 2.3 MB; 0.1 | **5,819/1,076**; 2,844, 8.5 MB; 0.7 |
| 1,000 | 2,334,541/176,755; 217,974, 706 MB; 37 | 1,386,477/373,798; 7,867, 30 MB; 1.4 | 602,486/147,657; 3,051, 9.9 MB; 0.7 | 272,094/66,385; 2,283, 7.5 MB; 0.5 | **90,843/23,376**; 67,174, 205 MB; 7.3 |
| 4,000 | NOT RUN | 10,225,010/2,884,011; 16,659, 71 MB; 7.6 | 3,403,024/859,893; 5,365, 19 MB; 1.7 | 1,535,960/399,046; 4,110, 15 MB; 1.1 | **545,471/148,741**; 435,556, 1,341 MB; 56 |
| 10,000 | NOT RUN | 39,581,150/11,120,029; 27,204, 134 MB; 42 | 12,368,844/3,102,229; 7,910, 33 MB; 10 | 5,560,214/1,445,561; 6,126, 24 MB; 2.8 | **1,859,946/517,585**; 1,523,764, 4,726 MB; 212 |
| Definitions, sites | 7, 65 | 10, 126 | **5, 101** | 5, 113 | 8, 157 |

- **The rival pays 15 times less work than A at 1,000, 21 times less at 10,000.** It keeps the odd numbers as a chain of cases and strikes with a second chain that comes round every p steps; rules take a case off for nothing. A's own rival, trial division through helper calls, pays 1.7 times *more* than A at 1,000.
- **The record is what edition 4 gains:** at 10,000, 27,204 lines against 1.5 million, and with the shorter program 7,910.
- **A can be shorter and cheaper, and easier to follow.** `school` lets only a p strike that still stands, begins at p·p, and asks `compare` directly in place of four helper definitions. That is the sieve as taught. Work: 2.3 times less at 1,000, 3.2 times at 10,000.
- **To begin at the square alone gains nothing:** with every p striking and the marks built from p·p upwards, the work at 4,000 was 12.5 million, more than A's. It pays only if the marks are built at the low end and moved up once.
- **Odd numbers only** halve the work once more. I left that out: place k then stands for 2k + 1, and 2 must be counted apart. A reader can still follow it, but not at a glance.
- INFERENCE: the best program for edition 3 may be cheaper still (the numbers below p·p needn't be walked through again).

## B: the largest flow

`flow3.py` asks the same for edition 3: choices in place of 0 and 1, no helper calls, the cut a list of sides.

| Question | B, edition 4 | rival, edition 3 |
|---|---|---|
| the page's network | 13,279/845; 3,303 lines | 6,844/451; 1,716 |
| flow in a circle and a loop | 15,823/1,028; 3,861 | 8,092/542; 2,006 |
| a line of 16 points | 114,362/7,676; 26,295 | 63,248/4,189; 14,471 |
| 4 by 4, all pairs, as a flow | 117,906/7,728; 27,051 | 66,061/4,518; 14,798 |

Both gave the right answer to 120 random questions, 53 of them with a yes. So here edition 4 gains neither work nor lines.

## C: old programs on edition 3, new ones on edition 4

| Program, question | Old | New | Work |
|---|---|---|---|
| 03, n = 0 | 30/2 | 91/3 | +203 % |
| 03, n = 3 | 276/18 | 128/10 | −54 % |
| 03, n = 200 | 33,673/4,148 | 329/39 | −99 % |
| 08, n = 7 | 8,626/630 | 5,734/383 | −34 % |
| 08, n = 251 | 64,963/4,985 | 17,370/1,259 | −73 % |
| 08, n = 251, wrong certificate | 23,512/1,815 | 5,678/417 | −76 % |
| 08, n = 10007 | 440,442/36,727 | 90,943/6,480 | −79 % |
| 10, d = 7 | 14,389/1,170 | 5,829/366 | −59 % |
| 10, d = 109 | 145,305/15,316 | 31,877/2,520 | −78 % |
| 10, d = 109, not the least | 145,125/15,312 | 31,697/2,516 | −78 % |
| 12, the shelf's second input | 54,074/4,657 | 50,030/4,321 | −7 % |
| 12, the same with coefficients 40 binary digits longer | 175,833/15,676 | 53,440/4,634 | −70 % |
| 12, x⁵ + 3x² + 3 | 4,690/380 | 4,193/343 | −11 % |
| 12, x⁵ + 3·2⁴⁰x² + 3 | 17,538/1,480 | 4,713/383 | −73 % |
| 12, x⁵ + 3x² + 9, wrong | 5,046/398 | 4,254/341 | −16 % |

Every pair gave the same answer. Where C's table has the same question, its prices are mine. NOT RUN: C's 4,000 drawn pairs, and the ten programs that C leaves alone.
