# Frozen before the author's PROGRAMS.py, model.py, TABLES.md, FREEZE.md and data were opened

SOURCE: read so far: the author's REPORT.md, with all numbers of three or more digits in its table rows hidden; the numbers in its prose were visible (minimum gains 906/79/116, popcount), and none is a price of a whole sieve or packing run. Prices: table E4-b of the draft and table E3-b.

**Choice.** Sieve at n = 22: the report's largest gain for `and`, `or`, `xor`. Packing at 16 digits: its largest for `shl`, `shr`. So the two carry all five verdicts.
**Allowed without the five:** the same edition, with `mul`, `divmod`, `add`, `sub`, `compare`, tuples, `get`, and written constants (the author's sieve masks are such constants).

**Programs** (exact text: `my_programs.py`)
- Sieve with: for j = 2, 3, 4 (up to √22, not to 22): if m and 2^j = 0 then m := m or marks(j). Then all xor m. The marks are a subset of all, so all − m is the same number.
- Sieve without: (a) `divmod` cuts m into four pieces of 6 digits; tables of 64 entries, held as literal tuples, do each step on each piece; three `add` join them. (b) The answer does not depend on m at all, by the report's own domain rule: a constant.
- Pack with: p = x or (y shl 16); ⟨p and 65535, p shr 16⟩. Without: p = x + y·65536; one `divmod(p, 65536)` gives both fields. At 4 digits also a table.

**By hand**, w = a + b + R + T + γ, input m = 2^4+2^9+2^15+2^22 (23 digits), x = 50000, y = 40000 (16 digits)
| Event | Arithmetic | w |
|---|---|---:|
| and(23,3) | 26 + 3 + 4·6 + 2·24 | 101 |
| or(23,23), xor(23,23), sub(23,23) | 46 + 23 + 4·7 + 48, for sub R = a = 23 | 145 each |
| shl(16,5) | 21 + R 47 + 4·7 + (5+1+47) | 149 |
| or(16,32) | 48 + 32 + 28 + 66 | 174 |
| and(32,16) | 48 + 16 + 28 + 66 | 158 |
| shr(32,5) | 37 + 16 + 28 + (5+16) | 102 |
| mul(16,17) | 33 + 33 + 56 + 2(272+33) | 732 |
| add(16,32) | 48 + 33 + 28 + 66 | 175 |
| divmod(32,17) | 49 + 36 + (18+56) + (36 + 2·16·55 + 34 + 3) | 1992 |
| pack16 with | 149+174+158+102 + entry 1 + 2 get·3 + tuple 35 + 9 reads | 634 |
| pack16 without | 732+175+1992 + 1 + 4·3 + 35 + 10 | 2957 |

**Predicted answer, W/C and events** (all events in `python3 my_programs.py -v`; prices from my own calculator, no evaluator run yet)
```
sieve22 with | answer 665772 | W/C 838 79 | events 26
sieve22 with, last step sub | answer 665772 | W/C 838 79 | events 26
sieve22 without, tables | answer 665772 | W/C 2411 98 | events 110
sieve22 without, constant | answer 665772 | W/C 2 0 | events 2
pack16 with | answer (50000, 40000) | W/C 634 99 | events 17
pack16 without | answer (50000, 40000) | W/C 2957 102 | events 19
pack4 with | answer (13, 9) | W/C 234 27 | events 17
pack4 without | answer (13, 9) | W/C 457 30 | events 19
pack4 table | answer (13, 9) | W/C 35 0 | events 12
```
**Expected finding if the author used one digit per step:** sieve without is about 3 times the way with, packing about 5 times, not hundreds; and `xor` has no gain in the sieve, since `sub` has the same price there.

Frozen 2026-12-23T12:48:05Z
d360660fb4260247b68ae264e7cd0e93fc4811800338897acca281231b658637  loomkit.py
5402b4a503821ed35e5da9879d56506f97f24aab8d87bf641704b225f2963843  my_programs.py
