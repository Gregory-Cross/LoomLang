import Shelf4.Pell.Cap.Shapes
namespace PellGrant
set_option linter.unusedVariables false
set_option linter.unusedSimpArgs false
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
end PellGrant
