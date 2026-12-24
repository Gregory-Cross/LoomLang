import Shelf.Poly.ModList
namespace LoomE3.Poly12
open Generated
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false

theorem bridge (a : Value) : program.value 50 [a] = some a := by
  rw [f_bridge_value,body_f_bridge]; read

theorem qNatEq_all (a b : Value) :
    program.value 8 [a,b] = some (.nat (match a,b with | .nat m,.nat n => if m=n then 1 else 0 | _,_=>0)) := by
  cases a <;> cases b
  case nat.nat m n => exact qNatEq m n
  all_goals
    rw [q_nat_eq_value,body_q_nat_eq];read
    simp [primEvent,q_order_eq_value,body_q_order_eq,firstMatch,fitHead,Pattern.fit,Value.none,option,order,Value.empty,ev]

theorem isNatVal (a : Value) : program.value 9 [a] = some (.nat (match a with | .nat _ => 1 | _=>0)) := by
  rw [q_isnat_value,body_q_isnat];read
  rw [qNatEq_all]; cases a <;> simp

theorem primeVal (p : Nat) :
    program.value 22 [.nat p] = some (.nat (if p=2 ∨ p=3 ∨ p=5 ∨ p=7 then 1 else 0)) := by
  rw [f_prime_value,body_f_prime]
  read
  simp only [bridge,Option.bind_some,add_nat,cmp_nat]
  by_cases h₂ : p=2
  · simp [h₂,bridge,cmp_nat]
  by_cases h₃ : p=3
  · simp [h₃,bridge,cmp_nat]
  by_cases h₅ : p=5
  · simp [h₅,bridge,cmp_nat]
  by_cases h₇ : p=7
  · simp [h₇,bridge,cmp_nat]
  simp [h₂,h₃,h₅,h₇,bridge,cmp_nat]

theorem nlistEq (xs ys : List Nat) :
    program.value 27 [nl xs,nl ys] = some (.nat (if xs=ys then 1 else 0)) := by
  induction xs generalizing ys with
  | nil =>
    cases ys <;> rw [f_nlist_eq_value,body_f_nlist_eq] <;> read <;>
      simp [nl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat]
  | cons a as ih =>
    cases ys with
    | nil =>
      rw [f_nlist_eq_value,body_f_nlist_eq];read
      simp [nl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat]
    | cons b bs =>
      rw [f_nlist_eq_value,body_f_nlist_eq];read
      simp [nl,lengthEvent,qNE20,cmp_nat,getEvent,qNatEq,ih]
      by_cases h : a=b <;> simp [h]

theorem resValid (xs : List Nat) (p : Nat) :
    program.value 28 [nl xs,.nat p] =
      some (.nat (if ∀ x ∈ xs,x<p then 1 else 0)) := by
  induction xs with
  | nil =>
    rw [f_resvalid_value,body_f_resvalid];read
    simp [nl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat]
  | cons a as ih =>
    have q22 : program.value 8 [.nat 2,.nat 2] = some (.nat 1) := qNatEq 2 2
    rw [f_resvalid_value,body_f_resvalid];read
    simp [nl,lengthEvent,qNE20,q22,getEvent,cmp_nat,bridge,ih]
    by_cases h : a<p
    · simp [h,bridge,cmp_nat] <;> split <;> simp_all [bridge,cmp_nat]
    · simp [h,bridge,cmp_nat] <;> split <;> simp_all [bridge,cmp_nat]

def vl : List Value → Value
  | [] => .empty
  | a::as => .tuple [a,vl as]

theorem lenVal (xs : List Value) :
    program.value 13 [vl xs] = some (.nat xs.length) := by
  induction xs with
  | nil =>
    rw [f_len_value,body_f_len];read
    simp [vl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons a as ih =>
    rw [f_len_value,body_f_len];read
    simp [vl,lengthEvent,qNE20,cmp_nat,getEvent,ih,primEvent,Nat.add_comm]

theorem ev_cas {call env s c j e} : ev call env (.cas s c j e) = (ev call env e).bind fun v => some (.case c j v) := by rw [ev]
theorem natpoly (xs : List Nat) :
    program.value 29 [nl xs] = some (vl (xs.map fun n=> .case ⟨"zrow",2⟩ 0 (.nat n))) := by
  induction xs with
  | nil =>
    rw [f_natpoly_value,body_f_natpoly];read
    simp [nl,vl,Value.empty,lengthEvent,qNE00,cmp_nat]
  | cons a as ih =>
    rw [f_natpoly_value,body_f_natpoly]
    simp only [ev_on,ev_cmp,ev_prim,ev_cas,ev_loc,ev_lit,ev_len,ev_get,ev_call,ev_tup,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
    simp [nl,vl,lengthEvent,qNE20,cmp_nat,getEvent,ih,onCase,primEvent,orderOf,order,Value.empty]
end LoomE3.Poly12
