import Shelf.Poly.IntList
import Shelf.Poly.Signed
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 5000000
set_option linter.unusedSimpArgs false

def decZ : Value → Option Int
  | .case c j (.nat n) =>
    if c=⟨"zrow",2⟩ then
      if j=0 then some (.ofNat n) else if j=1 then some (.negSucc n) else none
    else none
  | _ => none

theorem decZ_exact (v : Value) (i : Int) : decZ v = some i ↔ v = z i := by
  constructor
  · intro h
    cases v with
    | nat => contradiction
    | tuple => contradiction
    | case c j w =>
      cases w with
      | tuple _ => contradiction
      | case _ _ _ => contradiction
      | nat n =>
        by_cases hc : c=⟨"zrow",2⟩
        · subst c
          by_cases h0:j=0
          · subst j; simp [decZ] at h; subst i; rfl
          · by_cases h1:j=1
            · subst j; simp [decZ] at h; subst i; rfl
            · simp [decZ,h0,h1,Ne.symm h0,Ne.symm h1] at h
        · simp [decZ,hc] at h
  · rintro rfl; cases i <;> simp [z,decZ]

theorem isIntVal (v : Value) :
    program.value 52 [v] = some (.nat (if (decZ v).isSome then 1 else 0)) := by
  rw [q_isint_value,body_q_isint]
  cases v with
  | nat n => simp [firstMatch,fitHead,Pattern.fit,ev,decZ]
  | tuple vs => simp [firstMatch,fitHead,Pattern.fit,ev,decZ]
  | case c j w =>
    by_cases hc : c=⟨"zrow",2⟩
    · subst c
      by_cases h0 : j=0
      · subst j
        simp [firstMatch,fitHead,Pattern.fit,ev,evs,isNatVal]
        cases w <;> simp [decZ]
      · by_cases h1 : j=1
        · subst j
          simp [firstMatch,fitHead,Pattern.fit,ev,evs,isNatVal]
          cases w <;> simp [decZ]
        · cases w <;> simp [firstMatch,fitHead,Pattern.fit,ev,decZ,h0,h1,Ne.symm h0,Ne.symm h1]
    · have hc' : (⟨"zrow",2⟩ : Choice) ≠ c := Ne.symm hc
      cases w <;> simp [firstMatch,fitHead,Pattern.fit,ev,decZ,hc,hc']

theorem zIsInt (a : Int) : program.value 52 [z a] = some (.nat 1) := by
  rw [isIntVal,(decZ_exact _ _).2 rfl];rfl

def Canon (as : List Int) : Prop := as=[] ∨ as.getLastD 0 ≠ 0
instance (as : List Int) : Decidable (Canon as) := inferInstanceAs (Decidable (as=[] ∨ as.getLastD 0 ≠ 0))

theorem canon_cons_nonempty (a b : Int) (bs : List Int) : Canon (a::b::bs) ↔ Canon (b::bs) := by
  simp [Canon]

theorem validTyped (as : List Int) :
    program.value 12 [pl as] = some (.nat (if Canon as then 1 else 0)) := by
  classical
  induction as with
  | nil =>
    rw [f_valid_value,body_f_valid];read
    simp [pl,vl,Value.empty,lengthEvent,qNE00,cmp_nat,Canon]
  | cons a as ih =>
    have hSize : program.value 0 [z a] = some (.nat a.natAbs) := by
      have h : z a = LoomE3.Poly12.z a := by cases a <;> rfl
      rw [h]; exact sizeIntVal a
    have q22 : program.value 8 [.nat 2,.nat 2] = some (.nat 1) := qNatEq 2 2
    cases as with
    | nil =>
      change program.value 12 [Value.tuple []] = _ at ih
      rw [f_valid_value,body_f_valid];read
      simp [pl_cons,pl,vl,Value.empty,lengthEvent,qNE20,qNE00,q22,cmp_nat,getEvent,zIsInt,hSize,ih,Canon,bridge]
      by_cases h:a=0
      · simp [h,bridge,cmp_nat]
      · have hn : a.natAbs ≠ 0 := by omega
        simp [h,hn,bridge,cmp_nat]
    | cons b bs =>
      rw [f_valid_value,body_f_valid];read
      simp only [pl_cons,lengthEvent,List.length_cons,List.length_nil,Nat.reduceAdd,qNE20,q22,Option.bind_some,cmp_nat,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD_some,zIsInt,hSize]
      have hih := ih
      rw [pl_cons] at hih
      simp only [canon_cons_nonempty]
      by_cases h:Canon (b::bs) <;> simp_all [bridge,cmp_nat]

end LoomE3.Poly12.IntList
