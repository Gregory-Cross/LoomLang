# Prices and constructions by hand, from the page c12

Table E4-b. Division, y > 0, a ≥ b: B = b+1, K = a−b+1, p = bits(2(a+b+2)), R = a+4, T = B+K+8p, γ = B + K(B+1) + b + R, w = a+b+R+T+γ, c = 3+bits(q)+bits(r).
Product: R = a+b, p = bits(2(a+b+2)), T = R+8p, γ = ab+2R, c = bits(xy).

| | a, b | B, K | p | R | T | γ | w | result | c |
|---|---|---|---|---|---|---|---|---|---|
| 13 divmod 3 | 4, 2 | 3, 3 | bits(16) = 5 | 8 | 3+3+40 = 46 | 3 + 3·4 + 2 + 8 = 25 | 4+2+8+46+25 = **85** | 4, 1 | 3+3+1 = **7** |
| 17 divmod 5 | 5, 3 | 4, 3 | bits(20) = 5 | 9 | 4+3+40 = 47 | 4 + 3·5 + 3 + 9 = 31 | 5+3+9+47+31 = **95** | 3, 2 | 3+2+2 = **7** |
| 1 divmod 1 | 1, 1 | 2, 1 | bits(8) = 4 | 5 | 2+1+32 = 35 | 2 + 1·3 + 1 + 5 = 11 | 1+1+5+35+11 = **53** | 1, 0 | 3+1+1 = **5** |
| 0 divmod 1 | 1, 1 | 2, 1 | bits(8) = 4 | 5 | 35 | 11 | **53** | 0, 0 | 3+1+1 = **5** |
| 12 mul 5 | 4, 3 | | bits(18) = 5 | 7 | 7+40 = 47 | 12+14 = 26 | 4+3+7+47+26 = **87** | 60 | bits(60) = **6** |
| 0 mul 9 | 1, 4 | | bits(14) = 4 | 5 | 5+32 = 37 | 4+10 = 14 | 1+4+5+37+14 = **61** | 0 | bits(0) = **1** |

Second way, DIVISION section 1: w = 3a+b+6+8p+N with N = KB+2K+3B+1. 13 ÷ 3: N = 9+6+9+1 = 25, w = 12+2+6+40+25 = 85. 17 ÷ 5: N = 12+6+12+1 = 31, w = 15+3+6+40+31 = 95. 1 ÷ 1: N = 2+2+6+1 = 11, w = 3+1+6+32+11 = 53. The same.

**The schedule of 13 ÷ 3.** n = 1101, d = 11, buffer of 3 places, −d = 101 in it.
Load: 0, 0, n[3] = 1, so 001, value 1 (3 steps). k = 2: 2·1+1−3 = 0, buffer 000, sign 0, digit 1, width 3 noted (4 steps). k = 1: 0+0−3 = −3, buffer 101, sign 1, digit 0 (4 steps). k = 0: 2·(−3)+1+3 = −2, buffer 110, sign 1, digit 0 (4 steps). Remainder: sign 1, places 0 and 1: 10 + 11 = 01 modulo 4, r = 1, width 1 (2 steps). Emission: 3+2+3 = 8 steps. In all 3+12+2+8 = 25 = γ. q = 100 = 4.

**The Quote fragment of 13 divmod 3,** the start of E4-i with its names x and y, members in the order of their bytes:

~~~json
{"e4_price":{"K":3,"L":2,"R":8,"T":46,"a":4,"alpha":6,"b":2,"divisor_classification":{"classification":"positive","method":"validated-width","reference":"y"},"gamma":25,"p":5,"route":"divmod.funded"},"operand_headers":[{"access":"operand-header","contribution":4,"kind":"natural","phase":"Quote","position":1,"reference":"x","width":4},{"access":"operand-header","contribution":2,"kind":"natural","phase":"Quote","position":2,"reference":"y","width":2}],"phase":"Quote","requested":[85,null]}
~~~

`byhand_check.py` compares this file with both programs and with the page's example.
