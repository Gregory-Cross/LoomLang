import Shelf.Walk.ValueHelpers
namespace LoomE3.ShortestShelf
open Edges
set_option maxRecDepth 30000
set_option linter.unusedSimpArgs false
def maskGood (x : Nat) : Bool := decide (x≤1)
def potGood (x : Nat×Nat) : Bool := x.1==0 || x.2==0

theorem graph_get {G:List Edges.Edge} {i:Nat} (h:i<G.length) :
    (getEvent (.tuple (G.map Edges.Edge.value)) (.nat i)).2=G[i].value := by
  simp [get_nat,List.getElem?_map,List.getElem?_eq_getElem h]

theorem maskLoop_value (A : List Nat) (i : Nat) (hi:i≤A.length) :
    program.value 16 [maskVal A,.nat A.length,.nat i] = some (Edges.bool ((A.drop i).all maskGood)) := by
  rw [maskLoop_def,maskLoopBody]
  by_cases h:i<A.length
  · have hget := get_nat_map h
    have hrec := maskLoop_value A (i+1) (by omega)
    simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,primEvent,orderOf,order,h,ite_true,truth,Choice.mk.injEq]
    -- simplify evaluated operand, comparison and recursive result
    simp only [hget,le_value,hrec,Edges.bool,Value.empty,add_nat]
    rw [List.drop_eq_getElem_cons h,List.all_cons]
    by_cases hv:A[i]≤1 <;> simp [hv,maskGood,Edges.bool,Value.empty,truth]
  · have he:i=A.length := by omega
    subst i
    simp [ev,evs,evArms,evElse,primEvent,orderOf,order,Edges.bool,Value.empty]
termination_by A.length-i

theorem potLoop_value (A : List (Nat×Nat)) (i : Nat) (hi:i≤A.length) :
    program.value 21 [potsVal A,.nat A.length,.nat i] = some (Edges.bool ((A.drop i).all potGood)) := by
  rw [potLoop_def,potLoopBody]
  by_cases h:i<A.length
  · have hget := get_pot_map h
    have hrec := potLoop_value A (i+1) (by omega)
    simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,primEvent,orderOf,order,h,ite_true,truth,Choice.mk.injEq]
    simp only [hget,signed_value,hrec,Edges.bool,Value.empty,add_nat]
    rw [List.drop_eq_getElem_cons h,List.all_cons]
    cases hv:potGood A[i] <;> unfold potGood at hv <;> simp [hv,potGood,Edges.bool,Value.empty,truth]
  · have he:i=A.length := by omega
    subst i
    simp [ev,evs,evArms,evElse,primEvent,orderOf,order,Edges.bool,Value.empty]
termination_by A.length-i

theorem mask_value (A:List Nat) (n:Nat) :
    program.value 15 [maskVal A,.nat n] = some (Edges.bool ((A.length==n) && A.all maskGood)) := by
  rw [mask_def,maskBody]
  by_cases h:A.length=n
  · subst n
    have hr:=maskLoop_value A 0 (by omega)
    simp [ev,evs,evArms,evElse,maskVal,len_tuple,eq_value,Edges.bool,Value.empty,truth]
    simpa [maskVal,Edges.bool,Value.empty,truth] using hr
  · have hb:(A.length==n)=false := by simp [h]
    simp [ev,evs,evArms,evElse,maskVal,len_tuple,eq_value,Edges.bool,Value.empty,hb,truth]

theorem pot_value (A:List (Nat×Nat)) (n:Nat) :
    program.value 20 [potsVal A,.nat n] = some (Edges.bool ((A.length==n) && A.all potGood)) := by
  rw [pot_def,potBody]
  by_cases h:A.length=n
  · subst n
    have hr:=potLoop_value A 0 (by omega)
    simp [ev,evs,evArms,evElse,potsVal,len_tuple,eq_value,Edges.bool,Value.empty,truth]
    simpa [potsVal,Edges.bool,Value.empty,truth] using hr
  · have hb:(A.length==n)=false := by simp [h]
    simp [ev,evs,evArms,evElse,potsVal,len_tuple,eq_value,Edges.bool,Value.empty,hb,truth]

theorem edgesValid_value (G:List Edges.Edge) (n i:Nat) (hi:i≤G.length) :
    program.value 7 [.tuple (G.map Edges.Edge.value),.nat n,.nat G.length,.nat i] =
      some (Edges.bool ((G.drop i).all (Edges.Edge.good n))) := by
  rw [edgesValid_def,edgesValidBody]
  by_cases h:i<G.length
  · have hget := graph_get h
    have hrec := edgesValid_value G n (i+1) (by omega)
    simp only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,primEvent,orderOf,order,h,ite_true,truth,Choice.mk.injEq]
    simp only [hget,edge_value,hrec,Edges.bool,Value.empty,add_nat]
    rw [List.drop_eq_getElem_cons h,List.all_cons]
    cases hv:G[i].good n <;> simp [hv,Edges.bool,Value.empty,truth]
  · have he:i=G.length := by omega
    subst i
    simp [ev,evs,evArms,evElse,primEvent,orderOf,order,Edges.bool,Value.empty]
termination_by G.length-i

#print axioms mask_value
#print axioms pot_value
#print axioms edgesValid_value
end LoomE3.ShortestShelf
