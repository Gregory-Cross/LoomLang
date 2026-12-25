# Formula growth, no runs

**INFERENCE.** Take k copies of (x_n+1)², weight 1. P is
k x_n²+2k x_n+k. Write all exponent vectors with exactly n
positions including zeroes. Then m=2k+3, V=n*m,
A=4k, G=2 each, S=8k, K=8k, h=2, t=3,
I=3^n−1 and actual J=2*3^(n−1). Exponent indices increase
even if only the last of the n variables is actually used.
The table is a mathematical formula evaluation for these actual
finite polynomials; there is no native stress experiment or host
time prediction. All rows, including the short formula,
are in GROWTH.csv.

| n | k | Original W | Tighter W | Original C | Tighter C |
|--:|--:|--:|--:|--:|--:|
|1|2|71,882|44,758|5,033|3,093|
|2|2|533,923|160,141|18,762|7,146|
|3|2|4,735,892|977,086|63,730|19,513|
|4|2|44,820,611|7,514,075|208,964|55,484|
|5|2|436,770,920|63,650,708|678,519|161,820|
|6|2|4,271,281,171|561,457,923|2,187,898|480,178|
|7|2|41,683,855,002|5,015,219,360|7,021,880|1,433,339|
|8|2|404,897,482,797|45,023,683,111|22,441,026|4,292,004|

| n | k | Original W | Tighter W | Original C | Tighter C |
|--:|--:|--:|--:|--:|--:|
|3|1|2,176,107|448,935|36,057|10,969|
|3|2|4,735,892|977,086|63,730|19,513|
|3|4|10,665,882|2,232,468|120,978|37,537|
|3|8|24,997,682|5,288,380|244,990|76,753|
|3|16|59,875,438|12,855,598|517,090|164,034|
|3|32|144,821,654|31,180,470|1,116,823|356,179|
|3|64|348,792,668|75,083,468|2,429,868|777,028|

**INFERENCE (asymptotic, this family only).** For fixed k and
growing n, sigma is constant, original B and refined M,X
are Θ(3^n); L=Θ(n) because it counts the logarithmic width
of the exponent index. The old place visits V grow linearly,
each with quadratic B² work and linear B construction, giving
Θ(n·9^n) work and Θ(n·3^n) construction. In the tighter formula
place work is Θ(n³) and place construction Θ(n²); the fixed
number of poly/square bodies at widths Θ(3^n) dominates with
Θ(9^n) work and Θ(3^n) construction. The E4 shift reserve has
work O(E1+L+log(E1+L)) and does not dominate the quadratic
multiplication terms. For fixed n and increasing k, the family
has S=8k, sigma=Θ(log k), old and new widths Θ(log k),
m,V and square count Θ(k), hence both work formulae scale
Θ(k log² k), construction Θ(k log k). These are asymptotic
formula charges, not claims about exact actual spend or time.
Other sparse data sets or variable orders can have a different
actual maximum exponent J and therefore different growth.
