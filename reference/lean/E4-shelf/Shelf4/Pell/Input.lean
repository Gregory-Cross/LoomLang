import Shelf4.Pell.Helpers
import Shelf.Pell.Period
/-
Names for the arguments of program 10 and for one turn of its loop.
-/
namespace LoomE4.ShelfPell
open Classical
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 100000
set_option maxHeartbeats 3000000
set_option linter.unusedSimpArgs false
theorem len_tuple (xs:List Value) : (lengthEvent (.tuple xs)).2=.nat xs.length := rfl
def pv (r:LoomE3.Pell501.Row) : Value := .tuple [.nat r.1,.nat r.2.1,.nat r.2.2]
def rowCheck (d a0 mp dp ap m z a:Nat) : Prop :=
  m≤a0 ∧ 0<z ∧ 0<a ∧ m+mp=ap*dp ∧ d=m*m+dp*z ∧ a*z≤a0+m ∧ a0+m<(a+1)*z
def loopArgs (d a0:Nat) (per:List Value) (i mp dp ap p2 p1 q2 q1 odd mode x y:Nat) : List Value :=
 [.nat d,.nat a0,.tuple per,.nat per.length,.nat i,.nat mp,.nat dp,.nat ap,.nat p2,.nat p1,.nat q2,.nat q1,.nat odd,.nat mode,.nat x,.nat y]
noncomputable def loopStepValue (d a0:Nat) (per:List Value) (i mp dp ap p2 p1 q2 q1 odd mode x y m z a:Nat) : Option Value :=
  if rowCheck d a0 mp dp ap m z a then
    if i+1=per.length then
      if m=a0 ∧ z=1 ∧ a=2*a0 then program.value 3 [.nat x,.nat y,.nat (ap*p1+p2),.nat (ap*q1+q2),.nat (1-odd),.nat mode] else some no
    else if 1<z then program.value 4 (loopArgs d a0 per (i+1) m z a p1 (ap*p1+p2) q1 (ap*q1+q2) (1-odd) mode x y) else some no
  else some no
end LoomE4.ShelfPell
