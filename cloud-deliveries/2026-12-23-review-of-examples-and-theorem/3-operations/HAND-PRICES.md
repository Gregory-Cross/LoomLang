# Prices by hand

Clock of this first part: 2026-12-23T07:05:02Z. Written before any run and before the author's price of a case below was seen. (The five primitive starts of 0316 carry their price as grant. I had seen those, so I use other operands.)

Rules used (SOURCE). E3-b: entry, local, literal, call 1/0 each; get inside 2+bits(i) / 0; case.form h+2 / 2; tuple.form s+j+1 / j+1; add a+b+(m+1)+4p+2(m+1) / bits(x+y); sub a+b+a+4p+2(m+1) / bits(x−y); compare a+b+4+4p, and +2m if a = b, / 2; p = bits(2(a+b+2)). case_of and let are structural: no event. E4-b: w = a+b+R+T+γ with the table. An event is one paid line: entry, read, call, get, formation, operation.

compare(1-digit, 1-digit): p = bits(8) = 4, w = 2+4+16+2 = 24, c = 2. Below "cmp11". compare(2,1 digits): p = bits(10) = 4, w = 3+4+16 = 23, c = 2. Below "cmp21".

## A. Eight single operations. Program: main(arg) = op(literal x, literal y). Total = operation + 3 (entry, two reads), 4 events

| Start | a, b | Row | R | p | T | γ | w | c | Total W/C/E | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| mul(6,13) | 3, 4 | mul.natural | 7 | bits 18 = 5 | 40 | 2(12+7) = 38 | 7+7+40+38 = 92 | bits 78 = 7 | 95/7/4 | 78 |
| mul(0,9) | 1, 4 | mul.natural | 5 | bits 14 = 4 | 32 | 2(4+5) = 18 | 5+5+32+18 = 60 | 1 | 63/1/4 | 0 |
| divmod(9,0) | 4, 1 | divmod.zero | 3 | not used | 0 | 1 | 5+3+0+1 = 9 | 3 | 12/3/4 | ⟨0,9⟩ |
| divmod(5,20) | 3, 5 | divmod.short | 7 | bits 20 = 5 | 40 | 14 | 8+7+40+14 = 69 | 7 | 72/7/4 | ⟨0,5⟩ |
| divmod(100,7) | 7, 3 | divmod.funded, B=4, K=5 | 11 | bits 24 = 5 | 4+40 = 44 | 8+2·5·13+6+3 = 147 | 10+11+44+147 = 212 | 3+4+2 = 9 | 215/9/4 | ⟨14,2⟩ |
| and(12,5) | 4, 3 | and.natural | 3 | bits 18 = 5 | 20 | 2·5 = 10 | 7+3+20+10 = 40 | bits 4 = 3 | 43/3/4 | 4 |
| shl(5,3) | 3, 2 | shl.natural, U=3 | 6 | bits 16 = 5 | 20 | 2+1+6 = 9 | 5+6+20+9 = 40 | 3+3 = 6 | 43/6/4 | 40 |
| shr(40,9) | 6, 4 | far, 4 > bits 6 = 3 | 1 | bits 16 = 5 | 20 | 1 | 10+1+20+1 = 32 | 1 | 35/1/4 | 0 |

## B. Whole call: gcd-2-near-1, main(⟨1,3,1⟩), the shifting gcd of 3 and 1

| Step | W | C | E |
|---|---:|---:|---:|
| entry | 1 | 0 | 1 |
| t[0]: 1+1+3; literal 0: 1; cmp11 24 | 30 | 2 | 5 |
| t[1]: 1+1+3; t[2]: 1+1+4; call 1 | 12 | 0 | 7 |
| stein(3,1): compare(a,0): 1+1+cmp21 23 | 25 | 2 | 3 |
| compare(b,0): 1+1+24 | 26 | 2 | 3 |
| and(3,1): 1+1+(3+1+16+6 = 26); literal 0: 1; cmp11 24 | 53 | 1+2 | 5 |
| and(1,1): 1+1+(2+1+16+4 = 23); 1; 24 | 50 | 1+2 | 5 |
| compare(3,1): 1+1+23 | 25 | 2 | 3 |
| sub(3,1): 1+1+(3+2+16+6 = 27, c 2); literal 1: 1; shr(2,1): L=0, R=2, 3+2+16+3 = 24, c 1; read b 1; call 1 | 56 | 3 | 7 |
| stein(1,1): 26+26 | 52 | 4 | 6 |
| and(1,1) twice: 50+50 | 100 | 6 | 10 |
| compare(1,1): 26; read a: 1 | 27 | 2 | 4 |
| **Total** | **457** | **29** | **59** |

Result 1.

## C. Whole call: gcd-2-powtwo-0, main(⟨0,2,1⟩), the dividing gcd of 2 and 1

| Step | W | C | E |
|---|---:|---:|---:|
| entry, choice of the method, arguments, call (as in B) | 43 | 2 | 13 |
| division(2,1): compare(b,0) 1+1+24 | 26 | 2 | 3 |
| read b 1; divmod(2,1): 1+1+w, R=6, T=2+32=34, B=2, K=2, γ=4+4·7+2+3=37, w=3+6+34+37=80, c=3+2+1; literal 1; get 3; call 1 | 88 | 6 | 7 |
| division(1,0): 26; read a 1 | 27 | 2 | 4 |
| **Total** | **184** | **12** | **27** |

Result 1.

## D. Whole call: integer 0590-div, 1 divided by −5 (stored as zrow.1(4)), short dividend

| Step | W | C | E |
|---|---:|---:|---:|
| entry 1; read cmd 1; two fields 1+1+3 and 1+1+3; call 1 | 13 | 0 | 9 |
| div: read a, read b | 2 | 0 | 2 |
| add(4,1): 1+1+(4+4+16+8 = 32), c = 3 | 34 | 3 | 3 |
| divmod(1,5): 1+1+(a=1, b=3, R=5, p=4, 4+5+32+10 = 51), c = 5 | 53 | 5 | 3 |
| two fields 5+5; call divpn 1 | 11 | 0 | 7 |
| divpn: read q, call packneg | 2 | 0 | 2 |
| packneg(0): compare 1+1+24; literal 1; case.form 3 | 30 | 4 | 5 |
| read r 1; case.form 3 | 4 | 2 | 2 |
| tuple.form 1+1+2+1 | 5 | 3 | 1 |
| **Total** | **154** | **17** | **34** |

Result ⟨zrow.0(0), zrow.0(1)⟩.

## Comparison, made after the part above was finished (2026-12-23T07:28:25Z)

A: `small.py` runs the eight starts on my build of the patched evaluator. All eight results, W, C and events equal my numbers. With the exact grant each start returns. With one unit less of work or of construction each one stops (24 runs).
B, C, D: the ledger of 0316 has 457/29/59, 184/12/27 and 154/17/34. All equal. The patched evaluator gives the same (rows of PATCHED-RUNS-*.jsonl).
Eleven of eleven prices agree. No calculation above was changed after the comparison.
