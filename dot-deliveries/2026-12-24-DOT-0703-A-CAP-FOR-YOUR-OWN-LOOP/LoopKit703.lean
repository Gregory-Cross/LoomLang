import LoomE3.Rules
namespace LoomE3.LoopKit703

def Bound (P : Program) (env : List Value) (e : Expr) (v : Value) (cap : Pair) : Prop :=
  ∃ p, Computes P env e v p ∧ p ≤ cap

def Args (P : Program) (env : List Value) (es : List Expr) (vs : List Value) (cap : Pair) : Prop :=
  ∃ p, Obtains P env es vs p ∧ p ≤ cap

theorem add_le {a b c d : Pair} (h : a ≤ b) (j : c ≤ d) : a+c ≤ b+d := by
  simp only [Pair.le_def,Pair.add_W,Pair.add_C] at *; omega
theorem refl (p : Pair) : p ≤ p := ⟨Nat.le_refl _,Nat.le_refl _⟩
theorem exact_bound {P env e v p} (h : Computes P env e v p) : Bound P env e v p := ⟨p,h,refl p⟩
theorem exact_args {P env es vs p} (h : Obtains P env es vs p) : Args P env es vs p := ⟨p,h,refl p⟩

theorem call_bound {P env s f es vs d e v a b}
    (ha : Args P env es vs a) (hd : P.defs[f]? = some d)
    (hb : d.body = .plain e) (hv : Bound P vs e v b) :
    Bound P env (.call s f es) v (a+callQuote.price+b) := by
  obtain ⟨p,hp,hpa⟩ := ha
  obtain ⟨q,hq,hqb⟩ := hv
  exact ⟨_,computes_call hp hd hb hq,add_le (add_le hpa (refl _)) hqb⟩

theorem case_bound {P env s e c arms els v env' e' w a b}
    (hs : Bound P env e v a) (ha : analyse env c arms els v = some (.eval env' e'))
    (hb : Bound P env' e' w b) : Bound P env (.caseOf s e c arms els) w (a+b) := by
  obtain ⟨p,hp,hpa⟩ := hs
  obtain ⟨q,hq,hqb⟩ := hb
  exact ⟨_,computes_caseOf hp ha hq,add_le hpa hqb⟩

-- A variable cap is carried by Q; its step must consume one smaller state.
theorem countdown {S : Type} (I : Nat → S → Prop) (Q : Nat → S → Prop)
    (base : ∀ s, I 0 s → Q 0 s)
    (next : ∀ n s, I (n+1) s → ∃ t, I n t ∧ (Q n t → Q (n+1) s)) :
    ∀ n s, I n s → Q n s := by
  intro n
  induction n with
  | zero => exact base
  | succ n ih =>
    intro s hs
    obtain ⟨t,ht,hstep⟩ := next n s hs
    exact hstep (ih t ht)

theorem list_loop {A S : Type} (I : List A → S → Prop) (Q : List A → S → Prop)
    (base : ∀ s, I [] s → Q [] s)
    (next : ∀ a rest s, I (a::rest) s → ∃ t, I rest t ∧ (Q rest t → Q (a::rest) s)) :
    ∀ xs s, I xs s → Q xs s := by
  intro xs
  induction xs with
  | nil => exact base
  | cons a xs ih =>
    intro s hs
    obtain ⟨t,ht,hstep⟩ := next a xs s hs
    exact hstep (ih t ht)

def scale (n : Nat) (p : Pair) : Pair := ⟨n*p.W,n*p.C⟩
theorem uniform_step (n : Nat) (z s : Pair) :
    s+(z+scale n s) = z+scale (n+1) s := by
  apply Pair.ext' <;> simp [scale,Pair.add_W,Pair.add_C,Nat.add_mul] <;> omega

theorem whole {P x v d e cap} (hd : P.defs[P.entry]? = some d)
    (hb : d.body = .plain e) (h : Bound P [x] e v cap) :
    ∃ p, Returns P x v p ∧ p ≤ entryQuote.price+cap := by
  obtain ⟨p,hp,hpc⟩ := h
  exact ⟨_,program_returns_whole hd hb hp,add_le (refl _) hpc⟩

#print axioms call_bound
#print axioms case_bound
#print axioms countdown
#print axioms list_loop
#print axioms uniform_step
#print axioms whole
end LoomE3.LoopKit703
