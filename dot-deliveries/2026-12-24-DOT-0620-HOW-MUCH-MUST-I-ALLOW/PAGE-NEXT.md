# Two further inexpensive grants

For the exact E4 sum program 03 use D = bits(n(n+1)+2), p = bits(4D+4). Sufficient W = 3+(n+1)(14D+15+12p), C = (n+1)(2D+2). This is constant many arithmetic operations, unlike the exact recurrence in PAGE.md. Example n=256 grants (86612,9252) and actually spends (44263,5549). The theorem covers every natural n; the runner can still refuse large grants or reach physical limits.

For the exact joined E3 table program 14, n >= 1, count d as the least integer with 4^d >= n, u writes, r reads, b the maximum binary width of a written value (at least one). Let L=bits(d), A=b+bits(r), p(z)=bits(4z+4). Grant W=51+d(9L+24+8p(L))+u(34d+22+b)+r(19+8d+5A+4p(A)), C=2+d(7+L)+u(5d+2)+rA. Each position must be in [0,n), each write has exactly two fields and a natural value, reads are naturals. The adapter turns positions into lists of exactly d base-4 digits. Example first shelf costs (478,43); grant (527,49). Wrong position shape is outside the formula's proof domain.

Use python3 sizes.py 03 input.json > funded.json, or python3 sizes.py 14 input.json > funded.json. The formula applies to the stated program and edition, never to edited graph bytes. Neither formula promises wall-clock duration or certifies a result from an unfinished run. A failed certificate can still have a completed run.
