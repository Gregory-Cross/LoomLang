import Shelf.Reading
import Shelf.Walk.Join
namespace LoomE3.ShortestShelf
open Edges CertifiedWalk
set_option maxRecDepth 20000
set_option linter.unusedSimpArgs false
theorem backward_def (vs) : program.value 0 vs = ev program.value vs backwardBody := value_plain rfl rfl
theorem boundedWalk_def (vs) : program.value 1 vs = ev program.value vs boundedWalkBody := value_plain rfl rfl
theorem check_def (vs) : program.value 2 vs = ev program.value vs checkBody := value_plain rfl rfl
theorem dispatch_def (vs) : program.value 3 vs = ev program.value vs dispatchBody := value_plain rfl rfl
theorem edgeValid_def (vs) : program.value 4 vs = ev program.value vs edgeValidBody := value_plain rfl rfl
theorem edgesFinite_def (vs) : program.value 5 vs = ev program.value vs edgesFiniteBody := value_plain rfl rfl
theorem edgesForward_def (vs) : program.value 6 vs = ev program.value vs edgesForwardBody := value_plain rfl rfl
theorem edgesValid_def (vs) : program.value 7 vs = ev program.value vs edgesValidBody := value_plain rfl rfl
theorem eq_def (vs) : program.value 8 vs = ev program.value vs eqBody := value_plain rfl rfl
theorem finite_def (vs) : program.value 9 vs = ev program.value vs finiteBody := value_plain rfl rfl
theorem finiteEdge_def (vs) : program.value 10 vs = ev program.value vs finiteEdgeBody := value_plain rfl rfl
theorem forward_def (vs) : program.value 11 vs = ev program.value vs forwardBody := value_plain rfl rfl
theorem ineq_def (vs) : program.value 12 vs = ev program.value vs ineqBody := value_plain rfl rfl
theorem le_def (vs) : program.value 13 vs = ev program.value vs leBody := value_plain rfl rfl
theorem lt_def (vs) : program.value 14 vs = ev program.value vs ltBody := value_plain rfl rfl
theorem mask_def (vs) : program.value 15 vs = ev program.value vs maskBody := value_plain rfl rfl
theorem maskLoop_def (vs) : program.value 16 vs = ev program.value vs maskLoopBody := value_plain rfl rfl
theorem natok_def (vs) : program.value 17 vs = ev program.value vs natokBody := value_plain rfl rfl
theorem negative_def (vs) : program.value 18 vs = ev program.value vs negativeBody := value_plain rfl rfl
theorem noPath_def (vs) : program.value 19 vs = ev program.value vs noPathBody := value_plain rfl rfl
theorem pot_def (vs) : program.value 20 vs = ev program.value vs potBody := value_plain rfl rfl
theorem potLoop_def (vs) : program.value 21 vs = ev program.value vs potLoopBody := value_plain rfl rfl
theorem signed_def (vs) : program.value 22 vs = ev program.value vs signedBody := value_plain rfl rfl
theorem vertex_def (vs) : program.value 23 vs = ev program.value vs vertexBody := value_plain rfl rfl
theorem walk_def (vs) : program.value 24 vs = ev program.value vs walkBody := value_plain rfl rfl
def noV : Option Value := some Edges.no
def yesV : Option Value := some Edges.yes
theorem truthOn (b : Bool) (f : Value → Nat → Option Value) :
    onCase truth (Edges.bool b) f = f .empty b.toNat := by cases b <;> rfl

theorem len_tuple (xs : List Value) : (lengthEvent (.tuple xs)).2 = .nat xs.length := rfl
theorem get_nat_map {xs : List Nat} {i : Nat} (h:i<xs.length) :
    (getEvent (maskVal xs) (.nat i)).2 = .nat xs[i] := by
  simp [maskVal,get_nat,List.getElem?_map,List.getElem?_eq_getElem h]
theorem get_pot_map {xs : List (Nat×Nat)} {i : Nat} (h:i<xs.length) :
    (getEvent (potsVal xs) (.nat i)).2 = .tuple [.nat xs[i].1,.nat xs[i].2] := by
  simp [potsVal,get_nat,List.getElem?_map,List.getElem?_eq_getElem h]

theorem eq_value (a b : Nat) : program.value 8 [.nat a,.nat b] = some (Edges.bool (a==b)) := by
  rw [eq_def,eqBody]
  by_cases h:a<b
  · have hn:a≠b := by omega
    have hb:(a==b)=false := by simp [hn]
    simp [ev,evArms,evElse,primEvent,orderOf,order,truth,Edges.bool,Value.empty,h,hb]
  · by_cases he:a=b
    · subst b; simp [ev,evArms,evElse,primEvent,orderOf,order,truth,Edges.bool,Value.empty]
    · have hb:(a==b)=false := by simp [he]
      simp [ev,evArms,evElse,primEvent,orderOf,order,truth,Edges.bool,Value.empty,h,he,hb]

theorem le_value (a b : Nat) : program.value 13 [.nat a,.nat b] = some (Edges.bool (decide (a≤b))) := by
  rw [le_def,leBody]
  by_cases h:a<b
  · have hl:a≤b := by omega
    simp [ev,evArms,evElse,primEvent,orderOf,order,truth,Edges.bool,Value.empty,h,hl]
  · by_cases he:a=b
    · subst b; simp [ev,evArms,evElse,primEvent,orderOf,order,truth,Edges.bool,Value.empty]
    · have hl:¬a≤b := by omega
      simp [ev,evArms,evElse,primEvent,orderOf,order,truth,Edges.bool,Value.empty,h,he,hl]

theorem lt_value (a b : Nat) : program.value 14 [.nat a,.nat b] = some (Edges.bool (decide (a<b))) := by
  rw [lt_def,ltBody]
  by_cases h:a<b <;> by_cases he:a=b <;> simp [ev,evArms,evElse,primEvent,orderOf,order,truth,Edges.bool,Value.empty,h,he] at *

theorem natok_value (a : Nat) : program.value 17 [.nat a] = yesV := by
  rw [natok_def,natokBody]; read
  simp [le_value,yesV,Edges.bool,Edges.yes]

theorem vertex_value (n a : Nat) : program.value 23 [.nat a,.nat n] = some (Edges.bool (isVertex n a)) := by
  rw [vertex_def,vertexBody]; read
  simp only [le_value,Option.bind_some,truthOn]
  by_cases h:1≤a <;> by_cases h2:a≤n <;> simp [h,h2,isVertex,Edges.bool,Value.empty]

theorem signed_value (a b : Nat) : program.value 22 [.tuple [.nat a,.nat b]] = some (Edges.bool (a==0 || b==0)) := by
  rw [signed_def,signedBody]; simp (config := {maxSteps:=1000000}) only [ev_loc,ev_lit,ev_let,ev_call,ev_onCall,ev_len,ev_get,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
  simp only [len_tuple,eq_value,Option.bind_some,truthOn,evArms,get_first,get_second,natok_value,yesV,Edges.yes,Edges.bool]
  cases ha:(a==0) <;> cases hb:(b==0) <;> simp [ha,hb,onCase,truth,Value.empty]

theorem edge_value (n : Nat) (e : Edges.Edge) : program.value 4 [e.value,.nat n] = some (Edges.bool (e.good n)) := by
  rcases e with ⟨u,v,a,b⟩
  rw [edgeValid_def,edgeValidBody]; simp (config := {maxSteps:=1000000}) only [ev_loc,ev_lit,ev_let,ev_call,ev_onCall,ev_len,ev_get,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
  simp only [Edges.Edge.value,len_tuple,eq_value,Option.bind_some,truthOn,evArms,get_first,get_second,vertex_value,signed_value,Edges.Edge.good]
  cases hu:isVertex n u <;> cases hv:isVertex n v <;> cases ha:(a==0) <;> cases hb:(b==0) <;> simp [hu,hv,ha,hb,onCase,truth,Edges.bool,Value.empty,get_nat,signed_value]

#print axioms vertex_value
#print axioms signed_value
#print axioms edge_value
end LoomE3.ShortestShelf
