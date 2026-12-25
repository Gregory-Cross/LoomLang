import Shelf4.Pell.Input
/-
The entry of program 10.
-/
namespace LoomE4.ShelfPell
open Classical
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 100000
set_option maxHeartbeats 3000000
set_option linter.unusedSimpArgs false
def inputV (d a0 x y:Nat) (rs:List LoomE3.Pell501.Row) : Value :=
 .tuple [.nat d,.nat x,.nat y,.nat 0,.nat a0,.tuple (rs.map pv)]
noncomputable def mainModel : Value→Option Value
  | .tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per] =>
    if mode≤2 ∧ 0<a0 ∧ floorBound d a0 ∧ 0<per.length then
      program.value 4 (loopArgs d a0 per 0 0 1 a0 0 1 1 0 0 mode x y)
    else some no
  | _ => some no
theorem main_typed (d x y mode a0:Nat) (per:List Value) :
    program.value 5 [.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per]] =
    mainModel (.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per]) := by
  rw [PellGenerated.main_value,PellGenerated.body_main]
  read
  simp only [len_tuple,List.length_cons,List.length_nil,eqtag_nat,ite_true,cmp_nat,ev_cas,ev_lit,Option.bind_some,
    get_nat,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,isnat_value,natFlag,mul_value,add_nat]
  simp only [Nat.reduceAdd,Nat.reduceLT,Nat.reduceEqDiff,ite_true,ite_false,cmp_nat,natFlag,Option.bind_some,isnat_value,ev_cas,ev_lit]
  unfold mainModel floorBound loopArgs
  by_cases hm:mode=0 <;> by_cases hm1:mode=1 <;> by_cases hm2:mode=2
  all_goals try omega
  all_goals have hmode:mode≤2 ↔ mode=0 ∨ mode=1 ∨ mode=2 := by omega
  all_goals by_cases ha:a0=0 <;> by_cases h1:a0*a0<d <;> by_cases h2:d<(a0+1)*(a0+1) <;> by_cases hp:per=[]
  all_goals have ha':0<a0 ↔ a0≠0:=by omega
  all_goals have hp':0<per.length ↔ per≠[]:=by cases per <;> simp
  all_goals simp [hm,hm1,hm2,hmode,ha,ha',h1,h2,hp,hp',no,truth,Value.empty,cmp_nat]
  all_goals try (split <;> (first | omega | rfl))
  all_goals omega
end LoomE4.ShelfPell
