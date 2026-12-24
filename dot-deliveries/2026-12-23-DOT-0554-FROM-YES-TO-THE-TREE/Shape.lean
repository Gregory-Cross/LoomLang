import Guard
namespace LoomE3.Invert
theorem choiceInv {P : Program} {env : List Value} {s : Site} {subject : Expr}
    {c : Choice} {arms : List (Nat × Expr)} {v : Value}
    (h : Eval P env (.caseOf s subject c arms none) v) (hn:v≠Value.none) :
    ∃ j payload body, Eval P env subject (.case c j payload) ∧ findArm j arms=some body ∧
       Eval P (payload::env) body v := by
  obtain ⟨w,next,hw,ha,hb⟩ := branchInv h
  cases w with
  | nat n =>
    simp [analyse] at ha; subst next; cases hb; exact False.elim (hn rfl)
  | tuple vs =>
    simp [analyse] at ha; subst next; cases hb; exact False.elim (hn rfl)
  | «case» c' j payload =>
    by_cases he:c'=c
    · subst c'
      simp only [analyse,ite_true] at ha
      cases hf : findArm j arms with
      | none => simp [hf] at ha
      | some body =>
        simp [hf] at ha
        subst next
        exact ⟨j,payload,body,hw,hf,hb⟩
    · simp [analyse,he] at ha
      subst next
      cases hb
      exact False.elim (hn rfl)

theorem lengthNatural {P : Program} {env : List Value} {s : Site} {e : Expr} {n : Nat}
    (h : Eval P env (.len s e) (.nat n)) :
    ∃ xs, Eval P env e (.tuple xs) ∧ xs.length=n := by
  obtain ⟨w,hw,he⟩ := lengthInv h
  cases w with
  | nat => cases he
  | tuple xs => exact ⟨xs,hw,by cases he; rfl⟩
  | «case» => cases he

theorem knownGet {P : Program} {env : List Value} {s st si : Site} {j i : Nat} {xs : List Value} {w v : Value}
    (h : Eval P env (.get s (.loc st j) (.lit si (.nat i))) v)
    (hj : env[j]?=some (.tuple xs)) (hi : xs[i]?=some w) : v=w := by
  obtain ⟨a,b,ha,hb,he⟩ := getInv h
  have ha' := locInv ha
  rw [hj] at ha'
  cases ha'
  have hb' := litInv hb
  subst b
  simpa [getEvent,hi] using he

theorem knownLoc {P : Program} {env : List Value} {s : Site} {i : Nat} {v w : Value}
    (h : Eval P env (.loc s i) v) (he : env[i]?=some w) : v=w := by
  have h' := locInv h
  rw [he] at h'
  exact (Option.some.inj h').symm

theorem argsOne {P : Program} {env : List Value} {e : Expr} {ws : List Value}
    (h : Args P env [e] ws) : ∃ w, ws=[w] ∧ Eval P env e w := by
  cases h with | cons h ht => cases ht; exact ⟨_,rfl,h⟩
theorem argsTwo {P : Program} {env : List Value} {e f : Expr} {ws : List Value}
    (h : Args P env [e,f] ws) : ∃ a b, ws=[a,b] ∧ Eval P env e a ∧ Eval P env f b := by
  cases h with | cons h ht => cases ht with | cons h2 ht => cases ht; exact ⟨_,_,rfl,h,h2⟩
theorem argsThree {P : Program} {env : List Value} {e f g : Expr} {ws : List Value}
    (h : Args P env [e,f,g] ws) : ∃ a b c, ws=[a,b,c] ∧ Eval P env e a ∧ Eval P env f b ∧ Eval P env g c := by
  cases h with | cons h ht => obtain ⟨b,c,rfl,hb,hc⟩ := argsTwo ht; exact ⟨_,_,_,rfl,h,hb,hc⟩
theorem argsValues {P : Program} {env : List Value} {es : List Expr} {ws ws' : List Value}
    (h : Args P env es ws) (h' : Args P env es ws') : ws=ws' := by
  induction h generalizing ws' with
  | nil => cases h'; rfl
  | cons h ht ih =>
    cases h' with
    | cons hw htail => rw [valUnique h hw,ih htail]

#print axioms choiceInv
#print axioms lengthNatural
#print axioms knownGet
#print axioms argsValues
end LoomE3.Invert
