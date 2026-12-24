import Shelf.Poly.IntListDischarge
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

def factorList (fs : List (List Nat)) : Value := vl (fs.map nl)
def liftN (f : List Nat) : List Int := f.map Int.ofNat
def factorProd : List (List Nat) → List Int
  | [] => [1]
  | f::fs => mulP (liftN f) (factorProd fs)

theorem liftValue (f : List Nat) :
    program.value 29 [nl f] = some (pl (liftN f)) := by
  rw [natpoly]
  congr 1
  simp [pl,liftN,List.map_map]
  rfl

theorem actualFactorProd (fs : List (List Nat)) :
    program.value 42 [factorList fs] = some (pl (factorProd fs)) := by
  induction fs with
  | nil =>
    rw [f_factorprod_value,body_f_factorprod]
    simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get,
      ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ]
    simp [factorList,vl,Value.empty,lengthEvent,qNE00,cmp_nat,factorProd,pl,z]
  | cons f fs ih =>
    rw [f_factorprod_value,body_f_factorprod]
    simp only [ev_loc, ev_lit, ev_let, ev_call, ev_tup, ev_cas, ev_prim, ev_len, ev_get,
      ev_onLoc, ev_onCall, ev_cmp, evs, evArms, Option.bind_some, List.getElem?_cons_zero, List.getElem?_cons_succ]
    have hi : program.value 42 [vl (fs.map nl)] = some (pl (factorProd fs)) := ih
    simp only [factorList,List.map_cons,vl,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,liftValue,hi,actualMul,factorProd]
    rfl
#print axioms actualFactorProd
end LoomE3.Poly12.IntList
