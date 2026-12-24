# Exact prices of 06 and 07 — old operation formulas in both E3/E4

SOURCE: E3-b tariff table, E4-b states all 25 old rows keep their price. Program06 exact bound source examples/06-check-a-double/program.json. Program07 exact source equations and all-run proof in earlier bound 0570 seven/FINAL-STATEMENT.md and seven/Shelf/Seven.lean, SevenBinding.lean. E4 measurement uses reconstructed constructor-identical graphs (see measurement provenance), not an assertion of historical bytes for an unbound program. The E4 source operation prices are unchanged.

Notation: all pairs W/C; all additions coordinatewise. h(x)=bit width on naturals, 1 on every tuple/case. bits(0)=1. Write A(x,y), S(x,y), Cmp(x,y) for the precise table quote: if both natural, a=bits(x), b=bits(y), m=max(a,b), p=bits(2(a+b+2)):
- A=(a+b+3(m+1)+4p,bits(x+y)).
- S=(a+b+a+2(m+1)+4p,bits(max(x−y,0))).
- Cmp=(a+b+4+4p+(2m if a=b else 0),2).
- otherwise any of them is (h(x)+h(y)+1,0), returns admitted none. Natural compare yields order 0/1/2 and empty payload.
G_i(x) is get quote for index i, i=0 or 1: if tuple and index in range, (2+bits(i),0)=(3,0); otherwise (h(x)+bits(i)+1,0)=(h(x)+2,0). a(x),b(x) are the field or admitted none when missing/wrong-kind.

### 06
Set q=b(x), n=a(x), y= q+q if q is natural, otherwise none. Intrinsic exact price:
(8,0) + G_0(x) + G_1(x) + A(q,q) + Cmp(y,n) + (1,0) if y,n natural; omit that final (1,0) otherwise. The suffix literal is reached exactly if order choice matched; E3-c says outside-choice subjects yield structural none and skip else. E4 preserves this. Result truth.1 iff y=n natural, truth.0 if compare natural different, otherwise semantic none (not a claim that raw input admits). 
Hand count: entry 1; two gets have 4 local/literal reads; add two q reads; compare one n read; case selection/let binding structural; last literal one only on matching order. Thus fixed overhead 8 before chosen literal. For natural pair overhead 15 including both gets. Shelf [6,3] gives 3+3, A(3,3)=29/3, Cmp(6,6)=36/2, overhead9, total 80/5. [6,2] same widths and total 80/5. No numeric work on unvisited else.

### 07
Let m=a(x), n=b(x), z=Cmp's returned value. Exact price from bound 0570 theorem:
(10,0)+G_0(x)+G_1(x)+Cmp(m,n)+Tail(m,n).
Tail=(1,0) if both natural and equal; Tail=(2,0)+S(m,n) if both natural and m>n; otherwise (0,0). 
The base includes entry and the written minus call fee, so unsuccessful ordered-head matching does not erase that fee. In the natural-pair case base with gets is 16 before comparison and tail. Returned difference when m≥n; otherwise ruled-call failure with ordered [z,m,n] (even malformed), not a fabricated 0.
The bound 0570 theorem gives this price for arbitrary finite Value and no-interruption adequate grant. With a smaller grant, the trace is a prefix, and refusal is price/result distinction. E4 preservation is by identical old operation/form/call tariffs and source-control syntax, confirmed by actual measured starts. Full E4 kernel migration of 0570 whole-run theorem is NOT RUN in this card.
