import Shelf.Poly.EisenValue
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 15000000
set_option linter.unusedSimpArgs false

def eisCert (p s : Nat) : Value := .case ⟨"claim",3⟩ 1 (.tuple [.nat p,.nat s])

theorem cmpNotAns (x y : Value) (a b c : Option Value)
    (ha : a ≠ some (ans 1)) (hb : b ≠ some (ans 1)) (hc : c ≠ some (ans 1)) :
    cmp x y a b c ≠ some (ans 1) := by
  cases x <;> cases y <;> simp [cmp,Value.none,ans] at *
  split <;> first | assumption | (split <;> assumption)

theorem bindNotAns (a : Option Value) (f : Value → Option Value)
    (hf : ∀ v, f v ≠ some (ans 1)) : a.bind f ≠ some (ans 1) := by
  cases a <;> simp [hf]

theorem claimExtract {f cert : Value}
    (h : program.value 49 [f,cert]=some (ans 1)) :
    ∃ p s : Nat, cert=eisCert p s ∧ program.value 25 [f,.nat p,.nat s]=some (.nat 1) := by
  rw [f_claim_value,body_f_claim] at h
  simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_cas,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] at h
  cases cert with
  | nat n => simp [onCase,Value.none,ans] at h
  | tuple vs => simp [onCase,Value.none,ans] at h
  | case c j w =>
    by_cases hc:c=⟨"claim",3⟩
    · subst c
      cases j with
      | zero =>
        simp [onCase,evArms] at h
        -- answer.0 branch cannot construct answer.1
        exfalso
        revert h
        simp [ans,Value.none]
        apply bindNotAns; intro
        apply cmpNotAns
        · simp [ans]
        · apply bindNotAns; intro
          apply cmpNotAns <;> simp [ans]
        · simp [ans]
      | succ j =>
        cases j with
        | zero =>
          simp [onCase,evArms] at h
          cases w with
          | nat n => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none,ans] at h
          | case c j w => simp [lengthEvent,qNatEq_all,cmp_nat,Value.none,ans] at h
          | tuple vs =>
            cases vs with
            | nil => simp [lengthEvent,qNatEq,cmp_nat,ans] at h
            | cons p ps =>
              cases ps with
              | nil => simp [lengthEvent,qNatEq,cmp_nat,ans] at h
              | cons s ss =>
                cases ss with
                | nil =>
                  simp [lengthEvent,qNatEq,cmp_nat,getEvent] at h
                  cases he : program.value 25 [f,p,s] with
                  | none => simp [he] at h
                  | some v =>
                    rw [he] at h
                    cases v <;> simp [cmp,ans,Value.none] at h
                    rename_i n
                    by_cases hn:n=1
                    · subst n
                      obtain ⟨pn,sn,rfl,rfl⟩ := eisenArgs he
                      exact ⟨pn,sn,rfl,he⟩
                    · simp [hn] at h
                | cons a as =>
                  have hlen : (p::s::a::as).length ≠ 2 := by simp
                  simp [lengthEvent,qNatEq,cmp_nat,hlen,ans] at h
        | succ j =>
          cases j with
          | zero =>
            simp [onCase,evArms] at h
            exfalso
            revert h
            simp [ans,Value.none]
            apply bindNotAns; intro
            apply cmpNotAns <;> simp [ans]
          | succ j =>
            simp [onCase,evArms,Value.none,ans] at h
    · simp [onCase,hc,Ne.symm hc,Value.none,ans] at h

#print axioms claimExtract
end LoomE3.Poly12.IntList
