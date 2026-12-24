# Width extremizers (bounded predecessor E10)

SOURCE 0539 reader-full-E10.jsonl, exact global classification of defect up to 10 through width24; 0539 checked paper theorem implies every odd target of defect≤E has width≤2E+4. E10 proof and data already bound; no new independent verification claimed here.

The unrestricted maximum width at any realized exact excess e is **unbounded**, since doubling never changes excess within this verified class. The interesting finite extremizers are odd targets (odd parts of all others): each odd target has a finite maximum width, no omissions beyond width24 by proof. At fixed exact e:

| e | count odd | greatest odd width | all odd extremizers |
|---:|---:|---:|---|
|0|1|1|1|
|1|0|—|—|
|2|3|4|9|
|3|0|—|—|
|4|1|5|17|
|5|9|7|65|
|6|11|8|129,135|
|7|11|8|141,147,153|
|8|15|9|257,279,285,291,297|
|9|26|10|513,527,567,573,579,585|
|10|32|11|1025,1143,1149,1155,1161|

For excess **at most** e, maximum odd widths e=0..10: 1,1,4,4,5,7,8,8,9,10,11. Exact 6 also attains e+2 (8), as does 5 and 2; for e≥7 through10 the bound e+1 is attained. A previous short summary "6..10 = e+1" would be wrong at e=6. Notice both 2^k+1 family and close companions from factor/detour chains (e.g. 9,65,129,135), not just Mersennes. For e=7 extrema odd141,147,153—all multiples of 3—whereas 129 belongs to exact6. A naive claim odd max always power+1 is false by these ties. PROPOSED conjecture width W≤E+2 for all odd targets of exact or bounded E≥2. No general proof; E11/12 if completed serve as finite new tests.

## Additional paper refinement using actual prefix deficiency

INFERENCE: let q be largest width of an extra formation on a nonredundant optimum to odd t, assume no overshoot, h=q+1. As in 0539, all low extras can be performed before width h+1, unique high maxima M_j, at most two high nondoubles. Let g=2^h−M_h>0. For an odd final t, no terminal double. If a single high nondouble occurs after R≥1 doubles, preceding max even and smaller operand must be odd from prefix (all intermediate doubles are even). To cross threshold, its size ≤M_h and ≥2^R g; hence R≤floor(log2(M_h/g)). For two nondoubles, the second uses preceding max (0539 proof). If ≥2 doubles intervene, both these terms are even, so t even, contradiction. Thus at most one intervening double. If R≥1 before first nondouble, first must itself be odd for final to be odd: preceding max even; if first even all subsequent high values through second even. It requires a prefix odd operand and same R bound. If R=0, no such bound needed. Therefore **odd W ≤ h+3+max(0,floor(log2(M_h/g)))**, including cases zero/high-low nondouble. This refines cutoff based on actual prefix ratio, not merely total excess. It is still too weak to prove conjecture E+2 purely from E, because a prefix can be close to its upper threshold; proving that doing so consumes enough extra cost is the missing argument. No extrapolation from observed table.

To obtain the related maximum of a potential failure width, restrict to even target t with strict e(t)<e(t/2). In E≤10 there are no such values globally (0539). Thus the odd-extremizer table itself is not a table of counterexample widths.

Post-primary extension from independent **completed E11** width26: exact e11 has 75 odd targets, max width12, extrema 2049,2051,2079,2295,2301,2307,2313. Continues observed e+1 pattern at e=11. This is additional computation, not used to select conjecture for e≤10.

Post-primary extension using lead **complete E12** width28: exact e12 has 100 odd targets, max width13, extrema 4097,4599,4605,4611,4617. Reader W24 map independently matches all lead targets restricted there, but its first full W28 attempt had 600k cap. Thus this finite computed odd-max pattern extends through E12 on lead complete run, and independent R2 full width28 now agrees on all 5,716 target excesses, including these extremizers. No extrapolation.
