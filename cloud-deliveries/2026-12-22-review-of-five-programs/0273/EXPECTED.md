# 0273 · expected, written before REPORT.md was opened
Read before this: the brief, card 0264's report, spec pages BITWISE and SHIFT, E3-b. The scripts and report of 0273 were not open.

**Claim in my words.** A set of vertices is a natural whose digit j says "j is in the set". AND of two such naturals is intersection. The
traversal of 0264 (each clique once, spelled in increasing order) keeps its visits when the list of candidates becomes one natural.
A, B, C differ only in how the smallest member is found, so visits Q, answers and the number of filter ANDs agree; only prices differ.

**What proves it.** (1) digit j of AND, XOR, SHL, SHR from the page's equations; (2) the scan returns the least j with digit 1; (3) clearing it
leaves exactly the later candidates, so the 0264 induction carries over; (4) termination: the set loses a member at each sibling step.
**What a program must show.** Answer and Q against a separate clique counter; every price from the spec row; counts per row summed exactly.

**Values I expect (derived by hand).** β = binary width, β(0)=1.
- AND on widths 13,13: p=β(56)=6, W=13+13+13+24+28=91. XOR the same at 13,13. Sub 13,1: p=β(32)=6, W=13+1+13+24+28=79.
- SHR 13 by a 4-digit amount: R=13−8+1−1=5, T=4·β(30)=20, γ=4+5, W=13+4+5+20+9=51. SHL 1 by a 4-digit amount: R=16, T=4·β(36)=24, γ=5+16, W=1+4+16+24+21=66.
- AND on 134,134: p=β(540)=10, W=402+40+270=712.
- Paley cliques with the empty one: 11, 79, 154 for 5, 13, 17; largest 2, 3, 3. ANDs with a row: one per nonempty clique: 10, 78, 153.
- Raw baseline W: 2,002, 17,101, 34,331. That is about 215 W per clique at 13. A number program must do one AND (91) and one lowest-digit
  search per clique. A search that tests digits one by one with SHR and AND costs 100 W or more per position: it must lose.
- A page without `and` in E3-b means the evaluator refuses a start that uses it, at the document or descriptor check.

**Special question, a prediction.** In 0264, S = Q−1−n looks succeed, one per clique of size two or more. So looks per clique are about 1/density:
2 at density 1/2, near 1 for dense graphs, at every n. The list has almost nothing to save there, while AND grows as 5n. So numbers should win
for sparse graphs (many failed looks per clique) and lose for dense ones and for large n at density 1/2. A middle band is possible if the
lowest digit is found cheaply. In E3 today, small table look-ups (Get costs 2+β(i)) on 4-digit pieces may beat the list; to be tested.
**134.** E[Q]=870,111 from the binomial sum; an interval for W needs an assumption on operand widths; expect only ends, no estimate.
