import Shelf4.Cost.Cost
/-
An evaluation that costs at most b (`Bounded`), and how such bounds add up.
-/
set_option linter.unusedSimpArgs false
namespace LoomE4.Cost
set_option maxRecDepth 30000
set_option maxHeartbeats 2000000

theorem pair_refl (p:Pair) : p≤p := ⟨Nat.le_refl _,Nat.le_refl _⟩
theorem pair_trans {a b c:Pair} (hab:a≤b) (hbc:b≤c) : a≤c :=
  ⟨Nat.le_trans hab.1 hbc.1,Nat.le_trans hab.2 hbc.2⟩
theorem pair_add_le {a b c d:Pair} (ha:a≤b) (hc:c≤d) : a+c≤b+d :=
  ⟨Nat.add_le_add ha.1 hc.1,Nat.add_le_add ha.2 hc.2⟩

/-- Exactly the real cost is some p beneath the budget B; no claim of equality B=p. -/
def Bounded (P:Program) (env:List Value) (e:Expr) (v:Value) (B:Pair) : Prop :=
  ∃ p, Big P env e v p ∧ p≤B
def BoundedList (P:Program) (env:List Value) (es:List Expr) (vs:List Value) (B:Pair) : Prop :=
  ∃ p, BigList P env es vs p ∧ p≤B
theorem Bounded.weaken {P env e v A B} (h:Bounded P env e v A) (hAB:A≤B) :
    Bounded P env e v B := by
  obtain ⟨p,hp,hA⟩:=h
  exact ⟨p,hp,pair_trans hA hAB⟩
theorem Bounded.loc {P env s i v} (h:env[i]?=some v) :
    Bounded P env (.loc s i) v localQuote.price := ⟨_,.loc h,pair_refl _⟩
theorem Bounded.lit {P env s v} :
    Bounded P env (.lit s v) v literalQuote.price := ⟨_,.lit,pair_refl _⟩
theorem Bounded.letIn {P env s a b v w A B}
    (ha:Bounded P env a v A) (hb:Bounded P (v::env) b w B) :
    Bounded P env (.letIn s a b) w (A+B) := by
  obtain ⟨p,h₁,hp⟩:=ha
  obtain ⟨q,h₂,hq⟩:=hb
  exact ⟨_,.letIn h₁ h₂,pair_add_le hp hq⟩
theorem BoundedList.nil {P env} : BoundedList P env [] [] ⟨0,0⟩ :=
  ⟨_,.nil,pair_refl _⟩
theorem BoundedList.cons {P env e es v vs A B}
    (ha:Bounded P env e v A) (hb:BoundedList P env es vs B) :
    BoundedList P env (e::es) (v::vs) (A+B) := by
  obtain ⟨p,h₁,hp⟩:=ha
  obtain ⟨q,h₂,hq⟩:=hb
  exact ⟨_,.cons h₁ h₂,pair_add_le hp hq⟩
theorem Bounded.tup {P env s es vs A}
    (h:BoundedList P env es vs A) :
    Bounded P env (.tup s es) (.tuple vs) (A+(tupleQuote vs).price) := by
  obtain ⟨p,hp,hA⟩:=h
  exact ⟨_,.tup hp,pair_add_le hA (pair_refl _)⟩
theorem Bounded.cas {P env s c j e v A}
    (h:Bounded P env e v A) :
    Bounded P env (.cas s c j e) (.case c j v) (A+(caseQuote v).price) := by
  obtain ⟨p,hp,hA⟩:=h
  exact ⟨_,.cas hp,pair_add_le hA (pair_refl _)⟩
theorem Bounded.prim {P env s op l r v w A B}
    (ha:Bounded P env l v A) (hb:Bounded P env r w B) :
    Bounded P env (.prim s op l r) (primEvent op v w).2 (A+B+(primEvent op v w).1.price) := by
  obtain ⟨p,h₁,hp⟩:=ha
  obtain ⟨q,h₂,hq⟩:=hb
  exact ⟨_,.prim h₁ h₂,pair_add_le (pair_add_le hp hq) (pair_refl _)⟩
theorem Bounded.len {P env s e v A} (h:Bounded P env e v A) :
    Bounded P env (.len s e) (lengthEvent v).2 (A+(lengthEvent v).1.price) := by
  obtain ⟨p,hp,hA⟩:=h
  exact ⟨_,.len hp,pair_add_le hA (pair_refl _)⟩
theorem Bounded.get {P env s e i v w A B}
    (ha:Bounded P env e v A) (hb:Bounded P env i w B) :
    Bounded P env (.get s e i) (getEvent v w).2 (A+B+(getEvent v w).1.price) := by
  obtain ⟨p,h₁,hp⟩:=ha
  obtain ⟨q,h₂,hq⟩:=hb
  exact ⟨_,.get h₁ h₂,pair_add_le (pair_add_le hp hq) (pair_refl _)⟩
theorem Bounded.caseOf {P env s e c arms els v env' e' w A B}
    (ha:Bounded P env e v A) (hs:analyse env c arms els v=some (.eval env' e'))
    (hb:Bounded P env' e' w B) :
    Bounded P env (.caseOf s e c arms els) w (A+B) := by
  obtain ⟨p,h₁,hp⟩:=ha
  obtain ⟨q,h₂,hq⟩:=hb
  exact ⟨_,.caseOf h₁ hs h₂,pair_add_le hp hq⟩
theorem Bounded.outside {P env s e c arms els v A}
    (ha:Bounded P env e v A) (hs:analyse env c arms els v=some (.ret .none)) :
    Bounded P env (.caseOf s e c arms els) .none A := by
  obtain ⟨p,hp,hA⟩:=ha
  exact ⟨_,.outside hp hs,hA⟩
theorem Bounded.call {P env s f es vs d e w A B}
    (ha:BoundedList P env es vs A) (hd:P.defs[f]?=some d) (hb:d.body=.plain e)
    (hc:Bounded P vs e w B) :
    Bounded P env (.call s f es) w (A+callQuote.price+B) := by
  obtain ⟨p,h₁,hp⟩:=ha
  obtain ⟨q,h₂,hq⟩:=hc
  exact ⟨_,.call h₁ hd hb h₂,pair_add_le (pair_add_le hp (pair_refl _)) hq⟩

end LoomE4.Cost
