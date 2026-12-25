import PolyCenter682
import PolyArithmetic682
namespace LoomE4.Poly682.Subsets
open LoomE4.Poly682 LoomE4.Poly682.Arithmetic
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

def fval (g : Nat×Nat) : Value := .tuple [.nat g.1,.nat g.2]
def fsval (fs : List (Nat×Nat)) : Value := .tuple (fs.map fval)
def subsetCode (n T M H B N : Nat) : List (Nat×Nat) → Nat → Nat → Nat
 | [], d, P => if n<2*d then 1 else groupCode P d T M H B N
 | g::gs,d,P => if n<2*d then 1 else
   if subsetCode n T M H B N gs d P=1 then
     subsetCode n T M H B N gs (d+g.1) (subCode (P*g.2) 0 T M (d+g.1+1))
   else 0

theorem subsetValue (pre rest : List (Nat×Nat)) (d P n T M H B N : Nat) :
  program.value 16 [fsval (pre++rest),.nat pre.length,.nat (pre.length+rest.length),
    .nat d,.nat P,.nat n,.nat T,.nat M,.nat H,.nat B,.nat N] =
  some (.nat (subsetCode n T M H B N rest d P)) := by
  induction rest generalizing pre d P with
  | nil =>
    rw [value_plain (d:=def_subsets) rfl rfl]
    by_cases h:n<2*d <;>
      simp [body_subsets,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,subsetCode,groupValue,h]
  | cons g gs ih =>
    have hs := ih (pre++[g]) d P
    have ht := ih (pre++[g]) (d+g.1) (subCode (P*g.2) 0 T M (d+g.1+1))
    have hlen : pre.length+1+gs.length=pre.length+(gs.length+1):=by omega
    simp [fsval,fval,List.append_assoc,List.length_append,hlen] at hs ht
    rw [value_plain (d:=def_subsets) rfl rfl]
    by_cases hw:n<2*d <;> by_cases hok:subsetCode n T M H B N gs d P=1 <;>
      simp [body_subsets,ev,evs,evArms,evElse,primEvent,orderOf,order,Value.empty,
       subsetCode,groupValue,fsval,fval,getEvent,List.getElem?_append_right,hs,ht,hw,hok,normValue,hlen,
       List.append_assoc] 

/-- Conditional source grouping guarantee: if every selected factor degree is nonnegative,
the checked source recursion cannot bypass any selected subsequence whose final degree fits. -/
inductive Choice : List (Nat×Nat) → List (Nat×Nat) → Prop
 | nil : Choice [] []
 | skipC : Choice xs ys → Choice (g::xs) ys
 | takeC : Choice xs ys → Choice (g::xs) (g::ys)

def selected (T M : Nat) (d P : Nat) : List (Nat×Nat) → Nat×Nat
 | [] => (d,P)
 | g::gs => selected T M (d+g.1) (subCode (P*g.2) 0 T M (d+g.1+1)) gs

theorem selectedDegree (T M d P : Nat) (xs : List (Nat×Nat)) :
   d≤(selected T M d P xs).1 := by
 induction xs generalizing d P with
 | nil => exact Nat.le_refl _
 | cons g gs ih =>
   exact Nat.le_trans (Nat.le_add_right _ _) (ih _ _)
theorem subsetAll {xs ys : List (Nat×Nat)} (hc:Choice xs ys)
   (n T M H B N d P : Nat)
   (hw:2*(selected T M d P ys).1≤n)
   (h:subsetCode n T M H B N xs d P=1) :
   groupCode (selected T M d P ys).2 (selected T M d P ys).1 T M H B N=1 := by
 induction hc generalizing d P with
 | nil =>
   simpa [subsetCode,selected,show ¬n<2*d by simpa [selected] using Nat.not_lt.mpr hw] using h
 | @skipC xs ys g hc ih =>
   have hel := selectedDegree T M d P ys
   have hnot:¬n<2*d := by omega
   simp only [subsetCode,hnot,if_false] at h
   split at h
   · exact ih _ _ hw (by assumption)
   · contradiction
 | @takeC xs ys g hc ih =>
   have hel := selectedDegree T M (d+g.1) (subCode (P*g.2) 0 T M (d+g.1+1)) ys
   have hnot:¬n<2*d := by
     simp only [selected] at hw
     omega
   simp only [subsetCode,hnot,if_false] at h
   split at h
   · exact ih _ _ hw h
   · contradiction

#print axioms subsetValue
#print axioms subsetAll
end LoomE4.Poly682.Subsets
