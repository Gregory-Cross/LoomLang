# 3. The ninth patch

SOURCE unless marked. **GO.**

- **By hand.** Eight of the 52 records, each for both observers, worked out from E3-b, E4-b and E4-e before I opened the stored ones ([checks/hand.py](checks/hand.py)): 16 of 16 agree in the number of events, phase, request, deficits, sum paid, holds, order of phases and the projection. No price had to be worked out twice.

| Record | Worked out |
|---|---|
| `meets-sub-commit-construction` | 5 − 1: p = 4, w = 3+1+3+16+8 = 31, c = 3; one construction short |
| `meets-far-hold-construction` | 5 shifted right by 1000: far, w = 3+10+1+16+1 = 31, c = 1; short, no SizePass |
| `meets-funded-hold-construction` | 13 ÷ 3: p = 5, R = 8, T = 46, γ = 25, w = 85, c = 7; one short |
| `meets-certified-commit-work` | 1 shifted left by 1000 at W = 3: certified, request and deficits all `null` |
| `meets-case-commit-construction` | w = 5, c = 2; refused at the pair check |
| `meets-wrong-sub-hold-work` | w = 3+1+1 = 5 against 4 |
| `meets-compare-same-before-both` | stopped before the quote, although both would be short |
| `meets-ruled-call-commit-no-rule` | paid, then stopped: the cause, and no `failure` |

- **The older lines.** None of the lines of KEYS, SET, `expected.tsv`, `starts.jsonl` has changed or gone; all 1,686 older records are there byte for byte, 104 are new.
- **A planted change of my own**, in the compiled program: a stop at `commit` comes before the refusal for *construction*. Seven new documents notice it, and one older one (`refused-before-its-commit`).
- **Programs.** Evaluator 1,790 of 1,790, plain and renamed. Compiled: 2,688 match, 12 incomplete, 24 without an image, none different.
- Three of the 52 have no compiled image, since the compiler doesn't yet take rules that may not match. The report of the patch says so.
