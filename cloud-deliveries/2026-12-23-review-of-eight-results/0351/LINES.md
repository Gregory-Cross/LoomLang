# SHEET.md line by line, against compiler/m2/editions/E3/EDITION.md at 3240bc18
Verdicts: true · imprecise (true but misleading or too short to use) · departs (from the owner's decision). "ev" = also seen on the evaluator (prices.py, lines.py, the frozen programs); without it, by reading only. No line is false; none is unsupported.

| Sheet | Verdict | EDITION | Remark |
|---|---|---|---|
| 1 | true | 1, 3 | |
| 2 | true | 11 | 22 and 25 counted in descriptor.json |
| 3 | imprecise | 11 | a duty of whoever replays, not of whoever writes a program; nothing in the start carries the digest |
| 4 | true | 17, 19 | ev |
| 5 | imprecise | 17 | speaks of `["natural",w,s]`, which the sheet never shows; the plain JSON number in line 59 is the usual form. ev, both |
| 6 | true | 17 | omits: a built-in may not be redeclared, `declarations` may be empty. ev |
| 7 | imprecise | 17, 63 | unreadable without 63; omits that two labels with equal content are refused. ev |
| 8 | true | 63 | about names of pool values only; omits the two `["builtin",…]` names. ev |
| 9 | **departs** | 63 | see REVIEW finding 1. ev |
| 10 | true | 63 | |
| 11 | imprecise | 15, 108 | does not say what the selection is or what its three parts are; K0 and H0 not explained anywhere (finding 2). Missing W, or both: one ground, ev |
| 12 | true | 19 | "occurrence" never explained |
| 13 | true | 19 | ev |
| 14 | true | 19 | ev |
| 15 | true | 19 | ev |
| 16 | imprecise | 19, 112 | with `null` for else every ordinal needs a branch, else `incomplete-case-coverage`. ev |
| 17 | imprecise | 19 | d, l, s, p, f, x not explained: definition, let's site, case_of's site, names. ev |
| 18 | true | 19 | get and tuple refuse the shared child, ev |
| 20, 21 | true | 23 | ev |
| 22 | true | 50 | ev |
| 23 | true | 43, 44 | ev |
| 24 | true | 30 | ev |
| 25 | true | 51 | 156 runs |
| 26 | true | 31 | 21 runs |
| 27 | true | 27 | 256 runs |
| 28 | true | 48 | 256 runs |
| 29 | true | 34, 35, 53 | 256 runs |
| 30 | true | 28, 36, 49 | 555 runs |
| 31 | true | 40 | 3 runs, j=0, 2, 5 |
| 32 | true | 41 | 18 runs |
| 33 | true | 37 | 7 runs |
| 34 | true | 38, 39 | 41 and 393 runs; "no position test" by reading |
| 36 | true | 29, 53 | |
| 37 | true | 42 | ev |
| 38 | true | 53, 67 | |
| 39 | true | 53 | |
| 40 | true | 30, 69 | |
| 41 | true | 73 | ev |
| 42 | true | 69, 73 | ev |
| 43 | imprecise | 19, 75 | does not say that the variable is the bare name while its read is `f.r0.x`. ev |
| 44 | true | 75 | ev |
| 45 | true | 46, 75 | ev |
| 46 | true | 9, 75 | |
| 47 | true | 77 | 136: a jump leaves no mark in the record, so not observable |
| 48 | true | 3, 132 | |
| 49 | true | 55 | ev |
| 50 | true | 57 | sets S not on the sheet; five spot runs agree |
| 51 | true | 55 | |
| 52 | imprecise | 126 | the object's member names `selection`, `after`, `cause` are not given. ev |
| 53 | true | 128, 130 | ev for the sample |
| 54 | true | 9, 73, 83, 122 | |
| 55 | imprecise | 81, 83, 114 | "none" reads as "no start goes on"; meant: only zero grounds go on. ev for exits 0 and 2 |
| 56 | true | 118 | ev: direct, behind a let, behind a call |
| 57 | true | 108, 122 | ev |
| 59 | true | 15 | runs as printed; `[["a",2]]` is not needed. ev |
| 60 | true | 43, 44, 50 | ev; at W 1 it stops for work |

Lines 19, 35 and 58 are headings; 58 is right ("one-site").
