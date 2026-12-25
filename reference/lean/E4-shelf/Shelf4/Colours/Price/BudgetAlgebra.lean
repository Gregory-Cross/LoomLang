import Shelf4.Colours.Price.Budget
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631

theorem twice_tri_succ (m:Nat) : 2*tri (m+1) = m*(m+1) := by
  induction m with
  | zero => decide
  | succ i ih =>
    change 2*tri (i+1+1) = (i+1)*(i+1+1)
    rw [tri, Nat.mul_add, ih]
    simp only [Nat.add_mul,Nat.mul_add,Nat.mul_one,Nat.one_mul]
    omega

theorem tri_eq (m:Nat) : tri m = m*(m-1)/2 := by
  cases m with
  | zero => decide
  | succ i =>
    have h:=twice_tri_succ i
    change tri (i+1) = (i+1)*(i+1-1)/2
    rw [Nat.add_sub_cancel, Nat.mul_comm (i+1) i]
    omega

def wholeBill (n k:Nat):Pair :=
  sc 97 U + sc 5 (G n) + sc 4 (L n) + sc 25 (X n) +
  rowsBill n n + graphBill n n + coloursBill n n + colourGraphBill n n +
  coloursBill n k + cliqueGraphBill n k

theorem wholeBill_eq (n k:Nat) : wholeBill n k = nKGrant n k := by
  have hU : nKTariffs n .unit=U := rfl
  have hG : nKTariffs n .get=G n := rfl
  have hL : nKTariffs n .len=L n := rfl
  have hX : nKTariffs n .cmp=X n := rfl
  have hY : nKTariffs n .rowCmp=Y n := rfl
  have hS : nKTariffs n .sub=S n := rfl
  have hH : nKTariffs n .shr=H n := rfl
  have hD : nKTariffs n .band=D n := rfl
  unfold nKGrant allowanceSum nKCounts
  simp only [hU,hG,hL,hX,hY,hS,hH,hD]
  apply Pair.ext'
  all_goals
    simp only [wholeBill,rowsBill,graphBill,coloursBill,colourGraphBill,cliqueGraphBill,
      rowSeg,graphSeg,symSeg,colourSeg,outerSeg,edgeSeg,pairSeg,base,←tri_eq,
      sc_W,sc_C,scaleBill,Pair.add_W,Pair.add_C,Nat.mul_add,Nat.add_mul]
    simp only [Nat.mul_comm,Nat.mul_left_comm,Nat.mul_assoc]
    grind

end LoomE4.ColourBound639
