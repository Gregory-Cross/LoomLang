# Frozen ahead of any run
 
PROPOSED · Choose moved side (one orientation s and two natural magnitudes). The ordinary two-coordinate encoding of the same two coefficients is (u,0),(0,v), with two extra (zero-factor) products. Compare both with ordinary Euclid recomputing, not consulting any witness.
 
**Fixed 64-bit panel:** a=2^63+2, b=2^63+1, g=1, s=0, u=b+1, v=a+1. Then a·u=b·v+1. Products are 127 bits. Neither 64-bit threshold nor supported larger modulus is a security claim; numbers are elementary arithmetic test fixtures. Work uses the final E4 table and the frozen E3 rows it inherits. This table counts primitive arithmetic only; control costs separately, from actual Commit debits or a named static allowance. Construction counts formed cells, not workspace.
 
| Primitive | Input widths | Work | Cells |
|---|---:|---:|---:|
| each product a·u or b·v | 64,64 | 4808 | 127 |
| each zero-factor product | 64,1 | 453 | 1 |
| addition 1 or 0 and a large number | 127,1 or 1,127 | 548 | 127 |
| equality comparison of 127-bit numbers | 127,127 | 552 | 2 |
| Euclid first division a by b | 64,64 | 597 | 5 |
| b by 1 (also each witness divisibility division) | 64,1 | 526 | 68 |
| signed surrogate magnitude subtraction | 127,127 | 677 | 1 |
| final equality on one-bit magnitudes | 1,1 | 24 | 2 |
 
- Moved equality including divisibility: W=2·526+2·4808+548+552=11,768; C=2·68+2·127+127+2=519.
- Coordinate pair equality including divisibility: W=2·526+2·4808+2·453+3·548+552=13,770; C=2·68+2·127+2+3·127+2=775. This is an unoptimized representation comparison, not an unavoidable surcharge for every implementation of pairs.
- Euclid executes the divisions 597+526=1123 work and 5+68=73 cells on this pair. With zero tests on b, 1, 0 and terminal comparison of actual and claimed g, add 101+24+24+24 work and 8 cells: 1296,81. Reads, gets, calls and entry still separate.
- Signed reference prices are **not decided**. The counterfactual on the same witness, excluding sign processing and using natural-width magnitude subtraction when order is available, would be W=2·526+2·4808+677+24=11,369; C=2·68+2·127+1+2=393. If a separate 127,127 compare discovers the order, add 552,2. Neither is an actual or promised integer quote.
