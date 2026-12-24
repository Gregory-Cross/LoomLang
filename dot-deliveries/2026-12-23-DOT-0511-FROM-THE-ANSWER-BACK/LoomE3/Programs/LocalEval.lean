import LoomE3.Programs.Loop

/- A bounded structural evaluator for a local fragment. Calls to named helpers are
certified separately; a terminal call may pass to another body. No allowance or
physical execution is approximated: the soundness theorem produces an exact
Computes or Passes price. None is lack of a local certificate, not refusal. -/
namespace LoomE3.LocalEval

inductive Answer where
  | value (v : Value)
  | transfer (env : List Value) (body : Expr)

abbrev Oracle := Nat → List Value → Option Answer

def values (eval : Expr → Option Answer) : List Expr → Option (List Value)
  | [] => some []
  | e::es => match eval e, values eval es with
    | some (.value v), some vs => some (v::vs)
    | _,_ => none

def eval (oracle : Oracle) : Nat → List Value → Expr → Option Answer
  | 0, _, _ => none
  | n+1, env, e =>
    let sub := eval oracle n env
    match e with
    | .loc _ i => (env[i]?).map .value
    | .lit _ v => some (.value v)
    | .letIn _ a b => match sub a with
      | some (.value v) => eval oracle n (v::env) b
      | _ => none
    | .call _ f es => (values sub es).bind (oracle f)
    | .tup _ es => (values sub es).map (fun vs => .value (.tuple vs))
    | .cas _ c j a => match sub a with
      | some (.value v) => some (.value (.case c j v))
      | _ => none
    | .caseOf _ a c arms els => match sub a with
      | some (.value v) => match analyse env c arms els v with
        | some (.eval env' b) => eval oracle n env' b
        | some (.ret v') => some (.value v')
        | _ => none
      | _ => none
    | .prim _ op l r => match sub l, sub r with
      | some (.value v), some (.value w) => some (.value (primEvent op v w).2)
      | _,_ => none
    | .len _ a => match sub a with
      | some (.value v) => some (.value (lengthEvent v).2)
      | _ => none
    | .get _ a i => match sub a,sub i with
      | some (.value v),some (.value w) => some (.value (getEvent v w).2)
      | _,_ => none

def Cert (P : Program) (env : List Value) (e : Expr) : Answer → Prop
  | .value v => ∃ p, Computes P env e v p
  | .transfer env' body => ∃ p, Passes P env e env' body p

def OracleSound (P : Program) (oracle : Oracle) : Prop :=
  ∀ env s f es vs p a, Obtains P env es vs p → oracle f vs = some a →
    Cert P env (.call s f es) a

/-- Composition with a free/paid prefix is exact for either kind of local answer. -/
theorem cert_after {P env e env' e' p a} (hp : Passes P env e env' e' p)
    (hc : Cert P env' e' a) : Cert P env e a := by
  cases a with
  | value v => obtain ⟨q,hq⟩ := hc; exact ⟨p+q,hp.computes hq⟩
  | transfer vs body => obtain ⟨q,hq⟩ := hc; exact ⟨p+q,hp.trans hq⟩

/-- All children of a locally evaluated operation return and have exact ordered prices. -/
theorem values_sound {P env ev es vs}
    (he : ∀ e v, ev e = some (.value v) → ∃ p, Computes P env e v p)
    (hv : values ev es = some vs) : ∃ p, Obtains P env es vs p := by
  induction es generalizing vs with
  | nil => simp [values] at hv; subst vs; exact ⟨_,obtains_nil⟩
  | cons e es ih =>
    simp only [values] at hv
    split at hv
    · rename_i v ws h₁ h₂
      simp at hv
      subst vs
      obtain ⟨p,hp⟩ := he e v h₁
      obtain ⟨q,hq⟩ := ih h₂
      exact ⟨_,obtains_cons hp hq⟩
    · contradiction

/-- Soundness of the local interpreter. No statement about an unresolved oracle call. -/
theorem sound {P oracle} (ho : OracleSound P oracle) (n : Nat) (env : List Value) (e : Expr) (a : Answer)
    (h : eval oracle n env e = some a) : Cert P env e a := by
  induction n generalizing env e a with
  | zero => simp [eval] at h
  | succ n ih =>
    cases e with
    | loc s i =>
      simp only [eval] at h
      cases hx : env[i]? <;> simp [hx] at h
      subst a; exact ⟨_,computes_loc hx⟩
    | lit s v => simp [eval] at h; subst a; exact ⟨_,computes_lit⟩
    | letIn s x b =>
      simp only [eval] at h
      split at h
      · rename_i v hx
        obtain ⟨p,hp⟩ : ∃ p, Computes P env x v p := ih _ _ _ hx
        exact cert_after (passes_let hp) (ih _ _ _ h)
      · contradiction
    | call s f es =>
      simp only [eval] at h
      cases hv : values (eval oracle n env) es with
      | none => simp [hv] at h
      | some vs =>
        simp only [hv,Option.bind_some] at h
        obtain ⟨p,hp⟩ := values_sound (P:=P) (env:=env) (fun e v he => ih _ _ _ he) hv
        exact ho _ _ _ _ _ _ _ hp h
    | tup s es =>
      simp only [eval] at h
      cases hv : values (eval oracle n env) es with
      | none => simp [hv] at h
      | some vs =>
        simp [hv] at h; subst a
        obtain ⟨p,hp⟩ := values_sound (P:=P) (env:=env) (fun e v he=>ih _ _ _ he) hv
        exact ⟨_,computes_tup hp⟩
    | cas s c j x =>
      simp only [eval] at h
      split at h
      · rename_i v hx
        simp at h; subst a
        obtain ⟨p,hp⟩ : ∃ p, Computes P env x v p := ih _ _ _ hx
        exact ⟨_,computes_cas hp⟩
      · contradiction
    | caseOf s x c arms els =>
      simp only [eval] at h
      split at h
      · rename_i v hx
        obtain ⟨p,hp⟩ : ∃ p, Computes P env x v p := ih _ _ _ hx
        split at h
        · rename_i env' body hb
          exact cert_after (passes_caseOf hp hb) (ih _ _ _ h)
        · rename_i v' hv'
          simp at h; subst a
          have hn : v' = Value.none := by
            cases v <;> simp_all [analyse] <;> split at hv' <;> simp_all <;> split at hv' <;> simp_all
          subst v'
          exact ⟨_,computes_caseOf_outside hp hv'⟩
        · contradiction
      · contradiction
    | prim s op l r =>
      simp only [eval] at h
      split at h
      · rename_i v w hl hr
        simp at h; subst a
        obtain ⟨p,hp⟩ : ∃ p, Computes P env l v p := ih _ _ _ hl
        obtain ⟨q,hq⟩ : ∃ q, Computes P env r w q := ih _ _ _ hr
        exact ⟨_,computes_prim hp hq⟩
      · contradiction
    | len s x =>
      simp only [eval] at h
      split at h
      · rename_i v hx
        simp at h; subst a
        obtain ⟨p,hp⟩ : ∃ p, Computes P env x v p := ih _ _ _ hx
        exact ⟨_,computes_len hp⟩
      · contradiction
    | get s x i =>
      simp only [eval] at h
      split at h
      · rename_i v w hx hi
        simp at h; subst a
        obtain ⟨p,hp⟩ : ∃ p, Computes P env x v p := ih _ _ _ hx
        obtain ⟨q,hq⟩ : ∃ q, Computes P env i w q := ih _ _ _ hi
        exact ⟨_,computes_get hp hq⟩
      · contradiction

#print axioms sound
end LoomE3.LocalEval
