import Init
namespace WeightedDoubling
-- A high crossing has previous threshold p, current maximum x < p,
-- next maximum x+y, y≤x. Gap cannot shrink under doubling in scale.
theorem gapMonotone (p x y : Nat) (hx : x ≤ p) (hy : y ≤ x) :
    2 * (p-x) ≤ 2*p-(x+y) := by omega

-- For width j current max x<2p, and any non-double smaller operand y<p.
-- The next deficit (4p - (x+y)) exceeds p.
theorem firstNonDouble (p x y : Nat) (hx : x < 2*p) (hy : y < p) :
    p < 4*p-(x+y) ∧ x+y < 3*p := by omega

-- A second non-double uses immediately previous max y< p;
-- current x is strictly below 3p/2.
theorem secondNonDouble (p x y : Nat) (hx : 2*x < 3*p) (hy : y < p) :
    2*(x+y) < 5*p ∧ (x+y)+x < 4*p := by omega

-- If after second non-double we double again, that new maximum plus
-- its previous maximum still cannot cross the next threshold.
theorem afterSecondDouble (p z : Nat) (hz : 2*z < 5*p) :
    2*z+z < 8*p := by omega

theorem halvesAddition (x y : Nat) :
    (2*x+2*y)/2 = x+y := by omega
theorem halvesDifference (x y : Nat) (h : y ≤ x) :
    (2*x-2*y)/2 = x-y := by omega

-- Width-price sum. One dropped double and shifting all the later
-- width crossings saves the price of the final crossing.
def widthCost (f : Nat → Nat) : Nat → Nat → Nat
  | 0, _ => 0
  | k+1, r => f r + widthCost f k (r+1)

theorem dropFirstDouble (f : Nat → Nat) (r k : Nat) :
    widthCost f (k+1) r = widthCost f k r + f (r+k) := by
  induction k generalizing r with
  | zero => simp [widthCost]
  | succ k ih =>
      change f r + widthCost f (k+1) (r+1) = f r + widthCost f k (r+1) + f (r+(k+1))
      rw [ih (r+1)]
      have h : r+1+k = r+(k+1) := by omega
      rw [h]
      omega

-- Bound calculation after ≤2 nondoubles: if no removable double,
-- first run R1≤E, middle R2≤1, terminal run zero.
theorem widthBound (E R1 R2 W : Nat)
    (h1 : R1 ≤ E) (h2 : R2 ≤ 1) (hw : W = E+1+R1+1+R2+1) :
    W ≤ 2*E+4 := by omega

#print axioms gapMonotone
#print axioms firstNonDouble
#print axioms secondNonDouble
#print axioms afterSecondDouble
#print axioms halvesAddition
#print axioms halvesDifference
#print axioms dropFirstDouble
#print axioms widthBound
end WeightedDoubling
