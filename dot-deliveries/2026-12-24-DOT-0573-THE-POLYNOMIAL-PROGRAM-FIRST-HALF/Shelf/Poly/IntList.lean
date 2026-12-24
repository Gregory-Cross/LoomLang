import Shelf.Poly.ListChecks
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 4000000
set_option linter.unusedSimpArgs false

def z (i : Int) : Value := match i with
  | .ofNat n => .case ⟨"zrow",2⟩ 0 (.nat n)
  | .negSucc n => .case ⟨"zrow",2⟩ 1 (.nat n)
def pl (xs : List Int) : Value := vl (xs.map z)

def consP (a : Int) (as : List Int) : List Int :=
  if as.isEmpty && a==0 then [] else a::as
def addP : List Int → List Int → List Int
  | [],bs => bs
  | as,[] => as
  | a::as,b::bs => consP (a+b) (addP as bs)
def scaleP (b : Int) : List Int → List Int
  | [] => []
  | a::as => if b=0 then [] else (a*b)::scaleP b as
def mulP : List Int → List Int → List Int
  | [],_ => []
  | _,[] => []
  | a::as,b::bs => addP (scaleP a (b::bs)) (consP 0 (mulP as (b::bs)))
def shiftP : List Int → List Int
  | [] => []
  | a::as => addP (consP a []) (mulP [1,1] (shiftP as))

/- Each hypothesis is one named earlier arithmetic function only. They are kept explicit
until that function's source semantics is separately established. -/
variable (hSize : ∀ a : Int, program.value 0 [z a] = some (.nat a.natAbs))
variable (hAdd : ∀ a b : Int, program.value 2 [z a,z b] = some (z (a+b)))
variable (hMul : ∀ a b : Int, program.value 7 [z a,z b] = some (z (a*b)))

theorem pl_cons (a : Int) (as : List Int) : pl (a::as) = .tuple [z a,pl as] := rfl

include hSize in
theorem consVal (a : Int) (as : List Int) :
    program.value 16 [z a,pl as] = some (pl (consP a as)) := by
  cases as with
  | nil =>
    rw [f_cons_value,body_f_cons];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,bridge,hSize,consP]
    by_cases h : a=0
    · simp [h,bridge,cmp_nat,vl,Value.empty]
    · have hn : a.natAbs ≠ 0 := by omega
      simp [h,hn,bridge,cmp_nat,vl,Value.empty]
  | cons b bs =>
    rw [f_cons_value,body_f_cons];read
    simp [pl_cons,lengthEvent,qNE20,cmp_nat,bridge,consP]

include hSize hAdd in
theorem addVal (as bs : List Int) :
    program.value 17 [pl as,pl bs] = some (pl (addP as bs)) := by
  induction as generalizing bs with
  | nil =>
    rw [f_add_value,body_f_add];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,addP]
  | cons a as ih =>
    cases bs with
    | nil =>
      rw [f_add_value,body_f_add];read
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat,addP]
    | cons b bs =>
      rw [f_add_value,body_f_add];read
      simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,hAdd]
      simp [ih,consVal hSize,addP]

include hSize hMul in
theorem scaleVal (as : List Int) (b : Int) :
    program.value 18 [pl as,z b] = some (pl (scaleP b as)) := by
  induction as with
  | nil =>
    rw [f_scale_value,body_f_scale];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,scaleP]
  | cons a as ih =>
    rw [f_scale_value,body_f_scale];read
    simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,hSize,hMul,bridge,ih]
    by_cases h : b=0
    · simp [h,scaleP,pl,vl,Value.empty,bridge,cmp_nat]
    · have hn : b.natAbs ≠ 0 := by omega
      simp [h,hn,scaleP,pl_cons,bridge,cmp_nat]

include hSize hAdd hMul in
theorem mulVal (as bs : List Int) :
    program.value 19 [pl as,pl bs] = some (pl (mulP as bs)) := by
  induction as generalizing bs with
  | nil =>
    rw [f_mul_value,body_f_mul];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,mulP]
  | cons a as ih =>
    cases bs with
    | nil =>
      rw [f_mul_value,body_f_mul];read
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat,mulP]
    | cons b bs =>
      rw [f_mul_value,body_f_mul]
      simp only [ev_loc, ev_lit,ev_cas,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
      have hm := ih (b::bs)
      have hs := scaleVal hSize hMul (b::bs) a
      rw [pl_cons] at hm hs
      simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,hm,hs]
      have hz : Value.case ⟨"zrow",2⟩ 0 (.nat 0) = z 0 := rfl
      rw [hz]
      simp [consVal hSize,addVal hSize hAdd,mulP]

include hSize hAdd hMul in
theorem shiftVal (as : List Int) :
    program.value 21 [pl as] = some (pl (shiftP as)) := by
  induction as with
  | nil =>
    rw [f_shift_value,body_f_shift];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,shiftP]
  | cons a as ih =>
    rw [f_shift_value,body_f_shift]
    simp only [ev_loc, ev_lit,ev_cas,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
    simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,ih]
    have h1 : Value.tuple [Value.case ⟨"zrow",2⟩ 0 (.nat 1),Value.tuple [Value.case ⟨"zrow",2⟩ 0 (.nat 1),Value.tuple []]] = pl [1,1] := rfl
    rw [h1]
    have he : Value.tuple [] = pl [] := rfl
    rw [he]
    simp [consVal hSize,mulVal hSize hAdd hMul,addVal hSize hAdd,shiftP]

theorem topVal (a : Int) (as : List Int) :
    program.value 14 [pl (a::as)] = some (z ((a::as).getLastD 0)) := by
  induction as generalizing a with
  | nil =>
    rw [f_top_value,body_f_top];read
    simp [pl_cons,pl,vl,Value.empty,getEvent,lengthEvent,qNE00,cmp_nat]
  | cons b bs ih =>
    rw [f_top_value,body_f_top];read
    simp [pl_cons,getEvent,lengthEvent,qNE20,cmp_nat]
    simpa [pl_cons] using ih b

theorem lenP (as : List Int) : program.value 13 [pl as] = some (.nat as.length) := by
  simpa [pl] using lenVal (as.map z)

variable (hCmp : ∀ a b : Int, program.value 3 [z a,z b] =
  some (.case order (if a<b then 0 else if a=b then 1 else 2) .empty))

include hCmp in
theorem zEq (a b : Int) :
    ((program.value 3 [z a,z b]).bind fun w=>program.value 51 [w]) =
      some (.nat (if a=b then 1 else 0)) := by
  rw [hCmp]
  by_cases h : a=b
  · subst b; simp [q_order_eq_value,body_q_order_eq,firstMatch,fitHead,Pattern.fit,Value.empty,ev,order]
  · simp only [h,ite_false,Option.bind_some]
    split <;> simp [q_order_eq_value,body_q_order_eq,firstMatch,fitHead,Pattern.fit,Value.empty,ev,order]

include hCmp in
theorem eqVal (as bs : List Int) :
    program.value 20 [pl as,pl bs] = some (.nat (if as=bs then 1 else 0)) := by
  induction as generalizing bs with
  | nil =>
    cases bs <;> rw [f_eq_value,body_f_eq] <;> read <;>
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat]
  | cons a as ih =>
    cases bs with
    | nil =>
      rw [f_eq_value,body_f_eq];read
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE00,qNE20,cmp_nat]
    | cons b bs =>
      rw [f_eq_value,body_f_eq];read
      simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some]
      rw [hCmp]
      by_cases h : a=b
      · subst b
        simp [q_order_eq_value,body_q_order_eq,firstMatch,fitHead,Pattern.fit,Value.empty,ev,order,cmp_nat,ih]
      · simp [h]
        split <;> simp [q_order_eq_value,body_q_order_eq,firstMatch,fitHead,Pattern.fit,Value.empty,ev,order,cmp_nat]

end LoomE3.Poly12.IntList
