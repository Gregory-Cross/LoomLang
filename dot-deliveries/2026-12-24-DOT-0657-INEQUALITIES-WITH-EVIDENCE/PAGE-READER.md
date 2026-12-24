# 0657 independent mathematical page reader

**PASS for the page-only mathematical certificate recipe.** I read only PAGE.md and READER-INPUTS.md, chose the following new example, and did the arithmetic by hand. Predictions, not executed checker results.

Maximise `(3/2)x+y` subject to `x+y≤5/2`, `x≤3/2`, `x≥0`, `y≥0`. A feasible rational point is `(3/2,1)` with value `13/4`. Use common positive scaling D=4 so every row (including RHS) is integral. Put columns in order x,y,RHS. The base matrix is

```
B = [[ 4,  4, 10],
     [ 4,  0,  6],
     [-4,  0,  0],
     [ 0, -4,  0]]
relations = [0,0,0,0]
n = 2; D = 4; tag = 1; w = [3,2]; d = 2
```

Encode each displayed signed integer with its sign and magnitude as the page directs: for instance −4 is `(1,4)`, 4 is `(0,4)`, zero is `(0,0)` (never negative zero). This is mathematical input notation, not an inferred wire schema. Witness numerators `[3,2]` with common denominator 2 represent the desired point. Integer dot products on the four rows are 20,12,−12,−8; compare them with d times RHS, 20,12,0,0. All non-strict inequalities hold. **Prediction Code1.** The incorrect witness `[4,2]/2=(2,1)` instead has first dot product 24>20 and second 16>12: **Code0**.

To show there is no strictly larger feasible value, append the improvement inequality `−(3/2)x−y<−13/4`. In the same scaling its row is `[-6,-4,-13]`. Thus the augmented matrix `B' = B ++ [[-6,-4,-13]]`, relations `[0,0,0,0,1]`, n=2,D=4, tag=2, weight numerators w=`[2,1,0,0,2]`, d=1. All weights are nonnegative. Weighted columns:

- x: `2*4+1*4+2*(−6)=0`.
- y: `2*4+1*0+2*(−4)=0`.
- RHS: `2*10+1*6+2*(−13)=0`.

The positive weight 2 on the strict improvement row ensures a strict inequality in the sum, even though the sum of RHS is zero. The combination says 0<0. **Prediction Code2** for the augmented system. Incorrect weights `[2,1,0,0,1]` give columns 6,4 and RHS13, not cancellation: **Code0**. Zero weight on a strict row cannot establish strictness; it is not enough merely to include a strict row in the system.

The two legitimate checks together establish an attained maximum 13/4: the point exists and the augmented strictly-improving system has no solution. The latter alone establishes an upper bound, not attainment (especially with strict constraints). The positive scales preserve the directions and strictness of the inequalities. The infeasible certificate may use signed equality weights but must use nonnegative inequality weights. A rejected certificate is not the opposite mathematical verdict and a budget stop/cap is also no verdict. This example claims nothing about a solver finding certificates, exact price grants, machine resources or implementation soundness; actual encoding/run and full checker theorem remain the author's separate tasks.
