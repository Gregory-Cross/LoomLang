import PellShape673
namespace PellGrant673
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
def vec (xs:List Nat):Counts:=fun i=>xs[i.val]?.getD 0
def mainCap : Counts:=vec [97,2,2,19,6,2,1,1]
def loopCap : Counts:=vec [110,7,10,19,4,1,1,1]
def finishCap : Counts:=vec [40,4,3,7,0,0,1,0]
theorem main_cap : cap mainShape = mainCap := by
  funext i
  rcases eight i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> rfl
theorem loop_cap : cap loopShape = loopCap := by
  funext i
  rcases eight i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> rfl
theorem finish_cap : cap finishShape = finishCap := by
  funext i
  rcases eight i with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;> rfl
def workBudget (H L:Nat):Nat:=1+bill mainCap (W H)+L*bill loopCap (W H)+bill finishCap (W H)
def consBudget (H L:Nat):Nat:=bill mainCap (C H)+L*bill loopCap (C H)+bill finishCap (C H)
theorem conditional_whole {H L a b wm cm wl cl wf cf}
    (hm:Route H mainShape a wm cm)
    (hl:Rows H loopShape L wl cl)
    (hf:Route H finishShape b wf cf) :
    1+wm+wl+wf≤workBudget H L ∧ cm+cl+cf≤consBudget H L:=by
  have hm' := route_bill hm
  have hl' := rows_bill hl
  have hf' := route_bill hf
  rw [main_cap] at hm'
  rw [loop_cap] at hl'
  rw [finish_cap] at hf'
  unfold workBudget consBudget
  omega
#print axioms main_cap
#print axioms loop_cap
#print axioms finish_cap
#print axioms conditional_whole
end PellGrant673
