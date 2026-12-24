import Shelf.Walk.ValueGuard
import Shelf.Walk.ValueWalk
namespace LoomE3.ShortestShelf
open CertifiedWalk
open Edges
set_option maxRecDepth 30000
set_option linter.unusedSimpArgs false
def boundedFollow (q:Input) (ids:List Nat) (lim s:Nat) : Option (Nat×Nat×Nat) :=
  if ids.length≤lim then followIds q.G ids s 0 0 else none
theorem boundedFollow_value (q:Input) (ids:List Nat) (lim s:Nat) :
    program.value 1 [q.graph,.nat q.G.length,maskVal ids,.nat lim,.nat s] =
      some (followValue (boundedFollow q ids lim s)) := by
  have h:=bounded_value q.G ids lim s
  change program.value 1 [q.graph,.nat q.G.length,maskVal ids,.nat lim,.nat s] = _ at h
  rw [h]; unfold boundedFollow; split <;> rfl
theorem eq_none (b:Nat) : program.value 8 [.none,.nat b] = some .none := by
  rw [eq_def,eqBody]; rfl
theorem eq_none_explicit (b:Nat) : program.value 8 [.case ⟨"option",2⟩ 0 (.tuple []),.nat b] = some (.case ⟨"option",2⟩ 0 (.tuple [])) := eq_none b
def negOK (q:Input) (v:Nat) (pre cyc post:List Nat) : Prop :=
  isVertex q.n v=true ∧ 0<cyc.length ∧
  ∃ a b c d x y,
  boundedFollow q pre (q.n-1) q.s=some (v,a,b) ∧
  boundedFollow q cyc q.n v=some (v,c,d) ∧
  boundedFollow q post (q.n-1) v=some (q.t,x,y) ∧ c<d
theorem negative_value (q:Input) (v:Nat) (pre cyc post:List Nat) :
    program.value 18 (argsCert q (negativeCert v pre cyc post)) = some unboundedResult ↔
    negOK q v pre cyc post := by
  rw [negative_def,negativeBody]
  have hpre:=boundedFollow_value q pre (q.n-1) q.s
  have hcyc:=boundedFollow_value q cyc q.n v
  have hpost:=boundedFollow_value q post (q.n-1) v
  -- rewrite actual guard syntax to semantic guards without expanding unused branches
  simp (config := {maxSteps:=1000000}) only [argsCert,negativeCert,guard_value,ev_call,ev_let,ev_loc,ev_lit,ev_len,ev_get,ev_prim,evs,
    List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,len_tuple,get_nat,Option.getD,List.length_cons,List.length_nil,
    eq_value,guard_bool,sub_nat,vertex_value,lt_value,hpre,hcyc,hpost]
  by_cases hv:isVertex q.n v=true <;> by_cases hn:0<cyc.length
  all_goals try simp only [Bool.not_eq_true] at hv
  all_goals simp [hv,hn,negOK,maskVal,len_tuple,Edges.no,Edges.bool,Value.empty,truth,onCase,Value.none,option,unboundedResult,lt_value]
  all_goals cases Hpre:boundedFollow q pre (q.n-1) q.s with
  | none => simp [Hpre,followValue,Edges.no,lengthEvent,eq_none,eq_none_explicit,guard_none,guard_bool,Value.empty,truth,onCase,Value.none,option]
  | some p =>
    rcases p with ⟨u,a,b⟩
    by_cases h:u=v
    · subst u
      simp [Hpre,followValue,eq_value,guard_bool,Edges.no,Edges.bool,Value.empty,truth,onCase,Value.none,option,get_nat,len_tuple]
      cases Hcyc:boundedFollow q cyc q.n v with
      | none => simp [Hcyc,followValue,Edges.no,lengthEvent,eq_none,eq_none_explicit,guard_none,guard_bool,Value.empty,truth,onCase,Value.none,option]
      | some p =>
        rcases p with ⟨u,c,d⟩
        by_cases hu:u=v <;> by_cases hneg:c<d
        all_goals simp [Hcyc,followValue,hu,hneg,eq_value,lt_value,guard_bool,Edges.no,Edges.bool,Value.empty,truth,onCase,Value.none,option,get_nat,len_tuple]
        all_goals cases Hpost:boundedFollow q post (q.n-1) v with
        | none => simp [Hpost,followValue,Edges.no,lengthEvent,eq_none,eq_none_explicit,guard_none,guard_bool,Value.empty,truth,onCase,Value.none,option]
        | some p =>
          rcases p with ⟨u,x,y⟩
          by_cases h:u=q.t <;> simp [Hpost,followValue,h,eq_value,guard_bool,Edges.no,Edges.bool,Value.empty,truth,onCase,Value.none,option,get_nat,len_tuple] <;> first | omega | exact ⟨c,d,⟨rfl,rfl⟩,hneg⟩
    · simp [Hpre,followValue,h,eq_value,guard_bool,Edges.no,Edges.bool,Value.empty,truth,onCase,Value.none,option,get_nat,len_tuple]

#print axioms negative_value
end LoomE3.ShortestShelf
