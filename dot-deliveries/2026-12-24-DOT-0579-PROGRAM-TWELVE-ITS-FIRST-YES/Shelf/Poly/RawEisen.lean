import Shelf.Poly.EisenRun
namespace LoomE3.Poly12.IntList
open Generated LoomE3.Poly12
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false

noncomputable local instance : DecidableEq Value := fun a b => Classical.propDecidable (a=b)

/-- Exact one-level helper equation on ANY values. A direct call can accept a malformed
head when the tail is an empty tuple: the entry guard is not a theorem about every helper call. -/
theorem lowerRaw (f p : Value) :
    program.value 24 [f,p] =
      if (lengthEvent (getEvent f (.nat 1)).2).2 = .nat 0 then some (.nat 1)
      else (program.value 23 [(getEvent f (.nat 0)).2,p]).bind fun v =>
        match v with
        | .nat n => if n=0 then program.value 24 [(getEvent f (.nat 1)).2,p] else some (.nat 0)
        | _ => some Value.none := by
  rw [f_eisenlower_value,body_f_eisenlower];read
  cases h : (lengthEvent (getEvent f (.nat 1)).2).2 with
  | tuple vs =>
    simp [qNatEq_all,cmp_nat]
    cases program.value 23 [(getEvent f (.nat 0)).2,p] with
    | none => simp
    | some v =>
      cases v <;> simp [cmp,bridge,Value.none,cmp_nat]
      rename_i m
      by_cases hm:m=0 <;> simp [hm,cmp_nat,bridge]
  | case c j w =>
    simp [qNatEq_all,cmp_nat]
    cases program.value 23 [(getEvent f (.nat 0)).2,p] with
    | none => simp
    | some v =>
      cases v <;> simp [cmp,bridge,Value.none,cmp_nat]
      rename_i m
      by_cases hm:m=0 <;> simp [hm,cmp_nat,bridge]
  | nat n =>
    by_cases hn:n=0
    · simp [qNatEq_all,hn,cmp_nat]
    · simp [qNatEq_all,hn,cmp_nat]
      cases program.value 23 [(getEvent f (.nat 0)).2,p] with
      | none => simp
      | some v =>
        cases v <;> simp [cmp,bridge,Value.none,cmp_nat]
        rename_i m
        by_cases hm:m=0 <;> simp [hm,cmp_nat,bridge]

theorem lowerRawYes (f p : Value) :
    program.value 24 [f,p]=some (.nat 1) ↔
      (lengthEvent (getEvent f (.nat 1)).2).2 = .nat 0 ∨
      (program.value 23 [(getEvent f (.nat 0)).2,p]=some (.nat 0) ∧
        program.value 24 [(getEvent f (.nat 1)).2,p]=some (.nat 1)) := by
  rw [lowerRaw]
  split
  · simp_all
  · rename_i h
    simp only [h,false_or]
    cases program.value 23 [(getEvent f (.nat 0)).2,p] with
    | none => simp
    | some v =>
      cases v with
      | case c j w => simp [Value.none]
      | tuple vs => simp [Value.none]
      | nat n =>
        by_cases hn:n=0 <;> simp [hn]

/-- The arbitrary-value f_eisen guard on natural p,s, after their kind extraction.
No polynomial well-formedness premise occurs. A raw success has the actual helper
successes, not yet mathematical divisibility on a decoded integer list. -/
theorem eisenRawYes (f : Value) (p s : Nat) :
    program.value 25 [f,.nat p,.nat s]=some (.nat 1) ↔
    (p=2∨p=3∨p=5∨p=7) ∧ (s=0∨s=1) ∧
    ∃ fs : Value, (if s=0 then some f else program.value 21 [f])=some fs ∧
    program.value 24 [fs,.nat p]=some (.nat 1) ∧
    ∃ n : Nat, n≠0 ∧ program.value 23 [(getEvent fs (.nat 0)).2,.nat (p*p)]=some (.nat n) := by
  rw [f_eisen_value,body_f_eisen]; read
  simp only [primeVal,Option.bind_some,cmp_nat,bridge]
  by_cases hp : p=2∨p=3∨p=5∨p=7
  · simp only [hp,ite_true,Nat.lt_irrefl,ite_false,Option.bind_some,bridge,cmp_nat,true_and]
    by_cases hs0:s=0
    · subst s
      simp [cmp_nat,bridge,nmulVal]
      cases h : program.value 24 [f,.nat p] with
      | none => simp
      | some v =>
        cases v with
        | case c j w => simp [cmp,Value.none]
        | tuple vs => simp [cmp,Value.none]
        | nat n =>
          by_cases hn:n=1
          · subst n
            simp [cmp_nat,bridge]
            cases program.value 23 [(getEvent f (.nat 0)).2,.nat (p*p)] with
            | none => simp
            | some v =>
              cases v with
              | case c j w => simp [cmp,bridge,Value.none]
              | tuple vs => simp [cmp,bridge,Value.none]
              | nat n =>
                by_cases h0:n=0 <;> simp [h0,cmp_nat,bridge] <;> omega
          · simp [hn,cmp_nat]
    · by_cases hs1:s=1
      · subst s
        simp [cmp_nat,bridge,nmulVal]
        cases hs : program.value 21 [f] with
        | none => simp
        | some fs =>
          simp
          cases program.value 24 [fs,.nat p] with
          | none => simp
          | some v =>
            cases v with
            | case c j w => simp [cmp,Value.none]
            | tuple vs => simp [cmp,Value.none]
            | nat n =>
              by_cases hn:n=1
              · subst n
                simp [cmp_nat,bridge]
                cases program.value 23 [(getEvent fs (.nat 0)).2,.nat (p*p)] with
                | none => simp
                | some v =>
                  cases v with
                  | case c j w => simp [cmp,bridge,Value.none]
                  | tuple vs => simp [cmp,bridge,Value.none]
                  | nat n =>
                    by_cases h0:n=0 <;> simp [h0,cmp_nat,bridge] <;> omega
              · simp [hn,cmp_nat]
      · simp [hs0,hs1,cmp_nat,bridge]
  · simp [hp,cmp_nat,bridge]

theorem eisenRawAny (f p s : Value) :
    program.value 25 [f,p,s]=some (.nat 1) ↔
    ∃ pn sn, p=.nat pn ∧ s=.nat sn ∧
    (pn=2∨pn=3∨pn=5∨pn=7) ∧ (sn=0∨sn=1) ∧
    ∃ fs : Value, (if sn=0 then some f else program.value 21 [f])=some fs ∧
    program.value 24 [fs,.nat pn]=some (.nat 1) ∧
    ∃ n : Nat, n≠0 ∧ program.value 23 [(getEvent fs (.nat 0)).2,.nat (pn*pn)]=some (.nat n) := by
  constructor
  · intro h
    obtain ⟨pn,sn,rfl,rfl⟩ := eisenArgs h
    exact ⟨pn,sn,rfl,rfl,(eisenRawYes f pn sn).1 h⟩
  · rintro ⟨pn,sn,rfl,rfl,h⟩
    exact (eisenRawYes f pn sn).2 h

theorem claimRawIff (f cert : Value) :
    program.value 49 [f,cert]=some (ans 1) ↔
    ∃ p s : Nat, cert=eisCert p s ∧ program.value 25 [f,.nat p,.nat s]=some (.nat 1) := by
  constructor
  · exact claimExtract
  · rintro ⟨p,s,rfl,he⟩
    rw [f_claim_value,body_f_claim]
    simp only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_cas,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ]
    simp [eisCert,onCase,evArms,lengthEvent,qNatEq,cmp_nat,getEvent,he,ans]
    rfl

#print axioms eisenRawAny
#print axioms claimRawIff
#print axioms lowerRaw
#print axioms lowerRawYes
#print axioms eisenRawYes
end LoomE3.Poly12.IntList
