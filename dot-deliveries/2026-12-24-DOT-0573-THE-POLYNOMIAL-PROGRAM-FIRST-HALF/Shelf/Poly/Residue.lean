import Shelf.Poly.IntList
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option linter.unusedSimpArgs false

def intRes (a : Int) (p : Nat) : Nat := (a % Int.ofNat p).toNat
variable (hRem : ∀ a : Int, ∀ p : Nat, 0<p →
  program.value 23 [z a,.nat p] = some (.nat (intRes a p)))

include hRem in
theorem resVal (as : List Int) (p : Nat) (hp : 0<p) :
    program.value 26 [pl as,.nat p] = some (nl (as.map fun a=>intRes a p)) := by
  induction as with
  | nil =>
    rw [f_res_value,body_f_res];read
    simp [pl,vl,nl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons a as ih =>
    rw [f_res_value,body_f_res];read
    simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,hRem a p hp,ih,List.map_cons,nl]
    rfl

end LoomE3.Poly12.IntList
