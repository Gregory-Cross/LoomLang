import Close646
/- A sketch: what is the same in every proof about a loop, stated once. -/
namespace LoomE3.Common646
open Classical in
/-- An oracle that knows one call, and nothing else. -/
noncomputable def only (f : Nat) (ws : List Value) (v : Value) (b : Pair) : Oracle := fun g us => if g = f ∧ us = ws then some (v, b) else none
/-- What the reading of a body gives, without its list of charges. -/
noncomputable def sums (o : Oracle) (env : List Value) (e : Expr) : Option (Value × Pair) := (eval exactTariff o env 100 e).map fun a => (a.v, a.b)
theorem sums_sound {P o env e v p c} (ho : OracleOK P o) (h : sums o env e = some (v, p)) (hc : p ≤ c) : BExpr P env e v c := by
  unfold sums at h
  obtain ⟨a, ha, hh⟩ := Option.map_eq_some_iff.1 h
  cases hh
  exact (eval_sound P _ _ env _ e a ha (eval_checks P _ _ exactOK ho env _ e a ha)).weaken hc
/-- A body that calls nothing. -/
theorem no_call {P env e v p c} (h : sums (fun _ _ => none) env e = some (v, p)) (hc : p ≤ c) : BExpr P env e v c :=
  sums_sound (fun _ _ _ _ h => by cases h) h hc
/-- A body that makes one call costs what its text adds up to: no charge is left to check. -/
theorem one_call {P env e f ws w b v p c} (hf : BCall P f ws w b) (h : sums (only f ws w b) env e = some (v, p)) (hc : p ≤ c) : BExpr P env e v c :=
  sums_sound (fun g us w c hh => by
    unfold only at hh; split at hh
    · rename_i hg; cases hh; obtain ⟨rfl, rfl⟩ := hg; exact hf
    · cases hh) h hc
/-- A loop from i up to n: each round costs at most `step`, and the end at most `last`. -/
theorem rounds {P f n v step last} {st : Nat → List Value} (hend : BCall P f (st n) v last)
    (hstep : ∀ i b, i < n → BCall P f (st (i + 1)) v b → BCall P f (st i) v (b + step)) :
    ∀ k i, i + k = n → BCall P f (st i) v ⟨last.W + k * step.W, last.C + k * step.C⟩
  | 0, i, h => by obtain rfl : i = n := h; simpa using hend
  | k + 1, i, h => by
    have := hstep i _ (by omega) (rounds hend hstep k (i + 1) (by omega))
    have e : (⟨last.W + (k + 1) * step.W, last.C + (k + 1) * step.C⟩ : Pair) = ⟨last.W + k * step.W, last.C + k * step.C⟩ + step := by
      apply Pair.ext' <;> simp [Nat.add_mul, Nat.add_assoc]
    rwa [e]
end LoomE3.Common646
namespace LoomE3.Common646
theorem BCall.weaken {P f vs v b c} (h : BCall P f vs v b) (hc : b ≤ c) : BCall P f vs v c :=
  let ⟨d, e, env, h1, h2, h3⟩ := h; ⟨d, e, env, h1, h2, h3.weaken hc⟩
theorem BCall.plain {P : Program} {f vs v b d e} (hd : P.defs[f]? = some d) (hb : d.body = .plain e) (h : BExpr P vs e v b) : BCall P f vs v b :=
  ⟨d, e, vs, hd, .inl ⟨hb, rfl⟩, h⟩
end LoomE3.Common646

namespace LoomE3.Common646
open Classical in
noncomputable def two (f g:Nat) (as bs:List Value) (v w:Value) (p q:Pair) : Oracle :=
  fun h xs => if h=f ∧ xs=as then some (v,p) else if h=g ∧ xs=bs then some (w,q) else none
theorem two_calls {P env e f g as bs v w p q z r c}
    (hf:BCall P f as v p) (hg:BCall P g bs w q)
    (h:sums (two f g as bs v w p q) env e=some (z,r)) (hc:r≤c) : BExpr P env e z c :=
  sums_sound (fun j xs a b hh => by
    unfold two at hh
    split at hh
    · rename_i he; cases hh; obtain ⟨rfl,rfl⟩:=he;exact hf
    · split at hh
      · rename_i he; cases hh; obtain ⟨rfl,rfl⟩:=he;exact hg
      · cases hh) h hc
/-- For a scan which may stop early with a different mathematical answer,
the callback hypothesis covers every possible continued answer. -/
theorem rounds_any {P f n step last} {st:Nat→List Value}
    (hend:∃ v,BCall P f (st n) v last)
    (hstep:∀ i b, i<n → (∃ v,BCall P f (st (i+1)) v b) →
                      ∃ v,BCall P f (st i) v (b+step)) :
    ∀ k i, i+k=n → ∃ v,BCall P f (st i) v ⟨last.W+k*step.W,last.C+k*step.C⟩
  | 0,i,h => by obtain rfl:i=n:=h;simpa using hend
  | k+1,i,h => by
    have h1 := hstep i _ (by omega) (rounds_any hend hstep k (i+1) (by omega))
    have eq : (⟨last.W+(k+1)*step.W,last.C+(k+1)*step.C⟩:Pair) = ⟨last.W+k*step.W,last.C+k*step.C⟩+step := by
      apply Pair.ext' <;> simp [Nat.add_mul,Nat.add_assoc]
    rwa [eq]
#print axioms two_calls
#print axioms rounds_any
end LoomE3.Common646
