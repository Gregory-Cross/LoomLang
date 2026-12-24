import Parts
namespace LoomE3.Invert

def tv (b : Bool) : Value := .case truth (if b then 1 else 0) .empty
def kOrder (x y : Nat) : Nat := if x<y then 0 else if x=y then 1 else 2

theorem compareNatural {P : Program} {env : List Value} {s : Site} {l r : Expr} {v : Value}
    (h : Eval P env (.prim s .compare l r) v) (hn : v≠Value.none) :
    ∃ x y : Nat, Eval P env l (.nat x) ∧ Eval P env r (.nat y) ∧ v=orderOf x y := by
  obtain ⟨a,b,hl,hr,he⟩ := primInv h
  cases a <;> cases b <;> try (exfalso; apply hn; exact he)
  exact ⟨_,_,hl,hr,he⟩

theorem compareCaseInv {P : Program} {env : List Value} {s sc : Site} {l r : Expr}
    {arms : List (Nat × Expr)} {v : Value}
    (h : Eval P env (.caseOf s (.prim sc .compare l r) order arms none) v)
    (hn : v≠Value.none) :
    ∃ x y : Nat, ∃ e, Eval P env l (.nat x) ∧ Eval P env r (.nat y) ∧
      findArm (kOrder x y) arms=some e ∧ Eval P (.empty::env) e v := by
  obtain ⟨w,next,hw,ha,hb⟩ := branchInv h
  have hwn : w≠Value.none := by
    intro he
    subst w
    have he : next=.ret .none := by simpa [analyse,Value.none,option,order] using ha.symm
    subst next
    cases hb
    exact hn rfl
  obtain ⟨x,y,hl,hr,rfl⟩ := compareNatural hw hwn
  have he : analyse env order arms none (orderOf x y) =
      (findArm (kOrder x y) arms).map (fun e => Control.eval (.empty::env) e) := by
    unfold orderOf kOrder analyse
    simp only [ite_true]
    split <;> simp_all
  rw [he] at ha
  cases hf : findArm (kOrder x y) arms with
  | none => simp [hf] at ha
  | some e =>
    simp [hf] at ha
    subst next
    exact ⟨x,y,e,hl,hr,hf,hb⟩

/-- Inversion of a truth guard that has a literal false arm and no else.
Foreign case choices or wrong kind produce bare none, never a different v. -/
theorem guardInv {P : Program} {env : List Value} {s sf : Site} {e body : Expr} {v : Value}
    (h : Eval P env (.caseOf s e truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) :
    ∃ payload, Eval P env e (.case truth 1 payload) ∧ Eval P (payload::env) body v := by
  obtain ⟨w,next,hw,ha,hb⟩ := branchInv h
  cases w with
  | nat n =>
    simp [analyse] at ha
    subst next
    cases hb
    exact False.elim (hn rfl)
  | tuple vs =>
    simp [analyse] at ha
    subst next
    cases hb
    exact False.elim (hn rfl)
  | «case» c j payload =>
    by_cases he : c=truth
    · subst c
      cases j with
      | zero =>
        simp [analyse,findArm] at ha
        subst next
        exact False.elim (hf (litInv hb))
      | succ j =>
        cases j with
        | zero =>
          simp [analyse,findArm] at ha
          subst next
          exact ⟨payload,hw,hb⟩
        | succ j =>
          simp [analyse,findArm] at ha
    · simp [analyse,he] at ha
      subst next
      cases hb
      exact False.elim (hn rfl)

theorem tvCompareInv {P : Program} {env : List Value} {s sc a b c : Site} {l r : Expr}
    {b0 b1 b2 : Bool} {payload : Value}
    (h : Eval P env (.caseOf s (.prim sc .compare l r) order
      [(0,.lit a (tv b0)),(1,.lit b (tv b1)),(2,.lit c (tv b2))] none)
      (.case truth 1 payload)) :
    ∃ x y : Nat, Eval P env l (.nat x) ∧ Eval P env r (.nat y) ∧
      (if x<y then b0 else if x=y then b1 else b2)=true ∧ payload=.empty := by
  have hn : (Value.case truth 1 payload)≠Value.none := by
    simp [truth,Value.none,option]
  obtain ⟨x,y,e,hl,hr,he,hv⟩ := compareCaseInv h hn
  refine ⟨x,y,hl,hr,?_⟩
  by_cases hlt:x<y
  · simp [kOrder,hlt,findArm] at he
    subst e
    have h := litInv hv
    cases b0 <;> simp [tv,hlt] at h ⊢
    exact h
  · by_cases heq:x=y
    · simp [kOrder,hlt,heq,findArm] at he
      subst e
      have h := litInv hv
      cases b1 <;> simp [tv,hlt,heq] at h ⊢
      exact h
    · simp [kOrder,hlt,heq,findArm] at he
      subst e
      have h := litInv hv
      cases b2 <;> simp [tv,hlt,heq] at h ⊢
      exact h

/-- Two nested case analyses implementing a guarded natural comparison. -/
theorem cmpGuardInv {P : Program} {env : List Value} {s sf sc sp a b c : Site} {l r body : Expr}
    {b0 b1 b2 : Bool} {v : Value}
    (h : Eval P env (.caseOf s (.caseOf sc (.prim sp .compare l r) order
      [(0,.lit a (tv b0)),(1,.lit b (tv b1)),(2,.lit c (tv b2))] none)
      truth [(0,.lit sf (tv false)),(1,body)] none) v)
    (hf:v≠tv false) (hn:v≠Value.none) :
    ∃ x y : Nat, Eval P env l (.nat x) ∧ Eval P env r (.nat y) ∧
      (if x<y then b0 else if x=y then b1 else b2)=true ∧ Eval P (.empty::env) body v := by
  obtain ⟨payload,hp,hb⟩ := guardInv h hf hn
  obtain ⟨x,y,hl,hr,hflag,rfl⟩ := tvCompareInv hp
  exact ⟨x,y,hl,hr,hflag,hb⟩

#print axioms compareNatural
#print axioms compareCaseInv
#print axioms guardInv
#print axioms cmpGuardInv
end LoomE3.Invert
