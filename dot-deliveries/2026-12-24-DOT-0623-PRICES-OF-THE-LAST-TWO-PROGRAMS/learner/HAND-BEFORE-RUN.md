# Page-only reader: frozen before any evaluator run

I read PAGE.md only before computing the following grants, using its own direct-round subtotals; I have not read the author's outcome or price implementation.

Program18, input [2,[]]:
- Work: 1+134+(382+14)+29+134+217+234+189+(163+5)+29+203+35+419 = 2188. Running totals 135,531,560,694,911,1145,1334,1502,1531,1734,1769,2188.
- Construction: 0+11+28+2+12+17+19+17+10+2+11+4+26 = 159. Running totals 11,39,41,53,70,89,106,116,118,129,133,159.
- Forecast exact grant (2188,159), expected sorting.1(1) per page, that is a completed negative result. Expected paid (2188,159).
 
Program19, input 5:
- Top compare(5,2): a=3,b=2,p=B(14)=4; W=3+2+4+16=25,C=2.
- Top left shift (1,5): a=1,b=3,R=8; W=1+6+16+4*B(20)=43,C=1+5=6.
- Top truncated sub(32,4): a=6,b=3,m=6,p=B(22)=5; W=12+3+14+20=49,C=B(28)=5.
- Mask 28 represents 2,3,4; strike 4 leaves 12, so the two prime bits are 2,3.
- Work: sieve513+fold1498+top25+43+49+12 = 2140.
- Construction: sieve38+fold124+top2+6+5+0 = 175.
- Forecast exact grant (2140,175), count2, paid (2140,175).

Page gaps: direct subtotals for sorting and sieve/fold are reported from source, not derived from a fully specified sequence of expressions/branch rounds on the page. Thus this exercise independently adds published paired subtotals, validates three top arithmetic charges and verifies endpoints by hand, but cannot independently derive the supplied subtotals from a page-only algorithm description. Packed assignment bit index convention is not specified beyond the quoted example. Right-shift far formula is terse: the reader must infer which term is replaced by 1; the phrase 'far R=1 and last term1 instead' needs an explicit equation. The page warns of physical caps; no runtime guarantee follows from logical allowance.
