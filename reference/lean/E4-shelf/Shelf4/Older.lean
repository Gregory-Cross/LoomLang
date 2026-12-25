import Shelf.Walk.Trichotomy
import Shelf.Proved
import Shelf.Planar.Proved
import Shelf.Poly.Product
import Shelf.Table.Typed
import Shelf4.Carry
import Shelf4.Enters
/-
Programs 09, 11, 12 and 14 of the shelf on edition 4. They are written for edition 3 and proved in ../E3-shelf. No proof is written again here:
`returned_back` and `Behaves.carry` of Carry.lean bring each theorem over, the prices with it. `P.on4` is the program as edition 4 reads it,
`lift` a value of edition 3 as one of edition 4, and `lower` undoes that. checks/Audit.lean says each statement in the words of edition 4 and
compares each `P.on4` with what edition 4's reader makes of the shelf's file.
-/
open BothEditions
namespace LoomE3

theorem Returns.on4 {P : Program} {x v : Value} {p : Pair} (h : Returns P x v p) : LoomE4.Returns P.on4 (lift x) (lift v) p.on4 := Behaves.carry h

/-- What a run on edition 4 may return, with some allowance and schedule, is what a run on edition 3 may return. -/
theorem may_return {P : Program} {y w : LoomE4.Value} : (∃ σ k o, LoomE4.Runs P.on4 σ y k o ∧ o.result = .returned w) ↔
    ∃ σ k o, Runs P σ (lower y) k o ∧ o.result = .returned (lower w) := by
  constructor
  · rintro ⟨_, _, _, h, hr⟩
    obtain ⟨k, o, h, hr⟩ := returned_back h hr
    exact ⟨_, k, o, h, hr⟩
  · rintro ⟨_, _, o, h, hr⟩
    have h := same_runs h
    rw [lift_lower] at h
    exact ⟨_, _, _, h, by rw [Outcome.on4, hr, End.on4, lift_lower]⟩

/-- The same for "returns it at some price". -/
theorem returns_on4 {P : Program} {x v : Value} : (∃ p, LoomE4.Returns P.on4 (lift x) (lift v) p) ↔ ∃ p, Returns P x v p := by
  refine ⟨fun ⟨p, h⟩ => ?_, fun ⟨p, h⟩ => ⟨_, h.on4⟩⟩
  obtain ⟨o, ho, _, hr, _⟩ := h p
  obtain ⟨_, _, h, hr⟩ := returned_back ho (hr ⟨Nat.le_refl _, Nat.le_refl _⟩).1
  rw [lower_lift] at h hr
  exact returns_of_value (value_of_run h hr)

theorem enters_as {P : Program} (h : ∀ x, P.enters none x = x.ok P) (y : LoomE4.Value) : P.on4.enters none y = y.ok P.on4 := by
  rw [← lift_lower y, Value.ok_on4, ← h]; exact enters_on4 P none (lower y)
end LoomE3

/-! ## 09, a shortest walk -/
namespace LoomE4.Older09
open LoomE3.CertifiedWalk LoomE3.ShortestShelf
variable {σ : Schedule} {k : Pair} {o : Outcome}

/-- **The walk of the certificate is a cheapest one**, for every allowance and schedule. -/
theorem shortestRun (q : Input) (a b : Nat) (h : Runs program.on4 σ (lift q.encode) k o)
    (hr : o.result = .returned (.case ⟨"shortest", 1⟩ 0 (.tuple [.nat a, .nat b]))) :
    Walk q.edges q.s q.t q.path ∧ cost q.path = (a : Int) - (b : Int) ∧ ∀ other, Walk q.edges q.s q.t other → cost q.path ≤ cost other := by
  obtain ⟨_, _, h, hr⟩ := LoomE3.returned_back h hr
  rw [lower_lift] at h
  exact shelfShortestRun q a b h hr

/-- **No walk leads from s to t.** -/
theorem noPathRun (q : Input) (h : Runs program.on4 σ (lift (encodeCert q (noPathCert q))) k o)
    (hr : o.result = .returned (.case ⟨"no-path", 1⟩ 0 (.tuple []))) : ¬ ∃ es, Walk q.edges q.s q.t es := by
  obtain ⟨_, _, h, hr⟩ := LoomE3.returned_back h hr
  rw [lower_lift] at h
  exact shelfNoPathRun q h hr

/-- **For every whole number there is a cheaper walk from s to t.** -/
theorem unboundedRun (q : Input) (v : Nat) (pre cyc post : List Nat) (h : Runs program.on4 σ (lift (encodeCert q (negativeCert v pre cyc post))) k o)
    (hr : o.result = .returned (.case ⟨"unbounded", 1⟩ 0 (.tuple []))) : ∀ B : Int, ∃ ws, Walk q.edges q.s q.t ws ∧ cost ws < B := by
  obtain ⟨_, _, h, hr⟩ := LoomE3.returned_back h hr
  rw [lower_lift] at h
  exact shelfNegativeRun q v pre cyc post h hr

/-! A certificate of each kind that the program accepts on edition 4, at some price. -/
def Shortest (G : List LoomE3.Edges.Edge) (n s t : Nat) : Prop :=
  ∃ (q : Input) (a b : Nat), (q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t) ∧ ∃ p, Returns program.on4 (lift q.encode) (.case ⟨"shortest", 1⟩ 0 (.tuple [.nat a, .nat b])) p
def NoPath (G : List LoomE3.Edges.Edge) (n s t : Nat) : Prop :=
  ∃ q : Input, (q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t) ∧ ∃ p, Returns program.on4 (lift (encodeCert q (noPathCert q))) (.case ⟨"no-path", 1⟩ 0 (.tuple [])) p
def Unbounded (G : List LoomE3.Edges.Edge) (n s t : Nat) : Prop :=
  ∃ (q : Input) (v : Nat) (pre cyc post : List Nat), (q.G = G ∧ q.n = n ∧ q.s = s ∧ q.t = t) ∧
    ∃ p, Returns program.on4 (lift (encodeCert q (negativeCert v pre cyc post))) (.case ⟨"unbounded", 1⟩ 0 (.tuple [])) p

/-- **Exactly one of the three kinds has a certificate**, if s and t are points, the edges join points, and a or b is 0 in each cost. -/
theorem oneOfThree (G : List LoomE3.Edges.Edge) (n s t : Nat) (hs : 1 ≤ s ∧ s ≤ n) (ht : 1 ≤ t ∧ t ≤ n) (hg : G.all (LoomE3.Edges.Edge.good n) = true) :
    (Shortest G n s t ∧ ¬ NoPath G n s t ∧ ¬ Unbounded G n s t) ∨ (NoPath G n s t ∧ ¬ Shortest G n s t ∧ ¬ Unbounded G n s t) ∨
    (Unbounded G n s t ∧ ¬ Shortest G n s t ∧ ¬ NoPath G n s t) := by
  have h1 : Shortest G n s t ↔ finiteAnswer G n s t :=
    exists_congr fun q => exists_congr fun a => exists_congr fun b => and_congr .rfl (LoomE3.returns_on4 (x := q.encode) (v := finiteResult a b))
  have h2 : NoPath G n s t ↔ noPathAnswer G n s t := exists_congr fun q => and_congr .rfl (LoomE3.returns_on4 (v := noPathResult))
  have h3 : Unbounded G n s t ↔ negativeAnswer G n s t :=
    exists_congr fun q => exists_congr fun v => exists_congr fun a => exists_congr fun b => exists_congr fun c => and_congr .rfl (LoomE3.returns_on4 (v := unboundedResult))
  rw [h1, h2, h3]; exact graphTrichotomy G n s t hs ht hg

theorem enters (q : Input) (v : Nat) (pre cyc post : List Nat) : program.on4.enters none (lift q.encode) = true ∧
    program.on4.enters none (lift (encodeCert q (noPathCert q))) = true ∧ program.on4.enters none (lift (encodeCert q (negativeCert v pre cyc post))) = true :=
  ⟨(LoomE3.enters_on4 _ none _).trans (LoomE3.ShelfProved.enters_finite q), (LoomE3.enters_on4 _ none _).trans (LoomE3.ShelfProved.enters_noPath q),
    (LoomE3.enters_on4 _ none _).trans (LoomE3.ShelfProved.enters_negative q v pre cyc post)⟩
end LoomE4.Older09

/-! ## 11, a graph drawn without crossings -/
namespace LoomE4.Older11
open LoomE3.ShelfPlanar

/-- **The yes means a rotation system with Euler's count**, for every input, allowance and schedule. That such a graph can be drawn isn't proved. -/
theorem rotationRun {σ : Schedule} {y : Value} {k : Pair} {o : Outcome} (h : Runs program.on4 σ y k o)
    (hr : o.result = .returned (.case ⟨"planar", 3⟩ 0 (.tuple []))) :
    ∃ n E R darts faces forest, y = lift (question n E R darts faces forest) ∧ (∀ e ∈ E, e.1 < n ∧ e.2 < n) ∧ EulerTwo n E R := by
  obtain ⟨_, _, h, hr⟩ := LoomE3.returned_back h hr
  obtain ⟨n, E, R, D, F, A, hx, h⟩ := LoomE3.ShelfPlanar.rotationRun _ _ _ _ h hr
  exact ⟨n, E, R, D, F, A, by rw [← hx, lift_lower], h⟩

theorem enters (y : Value) : program.on4.enters none y = y.ok program.on4 := LoomE3.enters_as enters_planar y
end LoomE4.Older11

/-! ## 12, a polynomial that has no factors -/
namespace LoomE4.Older12
open LoomE3.ShelfPoly LoomE3.Poly12 LoomE3.Poly12.Generated

/-- **A yes of either kind means irreducible over the rational numbers**, for every input, allowance and schedule. -/
theorem irreducibleRun {σ : Schedule} {y : Value} {k : Pair} {o : Outcome} (h : Runs program.on4 σ y k o)
    (hr : o.result = .returned (.case ⟨"answer", 3⟩ 1 (.tuple [])) ∨ o.result = .returned (.case ⟨"answer", 3⟩ 2 (.tuple []))) :
    ∃ as c, y = lift (question as c) ∧ as.getLastD 0 = 1 ∧ Irreducible (as.map fun a : Int => (a : Rat)) := by
  have back : ∀ {w : LoomE3.Value}, o.result = .returned (lift w) → ∃ k₀ o₀, LoomE3.Runs program none (lower y) k₀ o₀ ∧ o₀.result = .returned w := fun hr => by
    have h := LoomE3.returned_back h hr
    rwa [lower_lift] at h
  obtain ⟨_, _, h, hr⟩ : ∃ k₀ o₀, LoomE3.Runs program none (lower y) k₀ o₀ ∧ (o₀.result = .returned (yes 1) ∨ o₀.result = .returned (yes 2)) := by
    rcases hr with hr | hr
    · exact let ⟨a, b, h, hr⟩ := back (w := yes 1) hr; ⟨a, b, h, .inl hr⟩
    · exact let ⟨a, b, h, hr⟩ := back (w := yes 2) hr; ⟨a, b, h, .inr hr⟩
  obtain ⟨as, c, hx, h⟩ := LoomE3.ShelfPoly.irreducibleRun _ _ _ _ h hr
  exact ⟨as, c, by rw [← hx, lift_lower], h⟩

/-- **The third answer means a product**: the certificate holds two polynomials, neither a constant, and f is their product. For every input, allowance and schedule. -/
theorem productRun {σ : Schedule} {y : Value} {k : Pair} {o : Outcome} (h : Runs program.on4 σ y k o) (hr : o.result = .returned (.case ⟨"answer", 3⟩ 0 (.tuple []))) :
    ∃ as bs cs, y = lift (question as (factors bs cs)) ∧ as.getLastD 0 = 1 ∧ IsProduct (fractions as) (fractions bs) (fractions cs) ∧
      ¬ Constant (fractions bs) ∧ ¬ Constant (fractions cs) ∧ ¬ Irreducible (fractions as) := by
  have h := LoomE3.returned_back h (w := lift (yes 0)) hr
  rw [lower_lift] at h
  obtain ⟨_, _, h, hr⟩ := h
  obtain ⟨as, bs, cs, hx, h⟩ := LoomE3.ShelfPoly.productRun _ _ _ _ h hr
  exact ⟨as, bs, cs, by rw [← hx, lift_lower], h⟩

/-- Exactly the right certificates get a yes. -/
theorem yes_iff_good (y : Value) :
    ((∃ σ k o, Runs program.on4 σ y k o ∧ o.result = .returned (.case ⟨"answer", 3⟩ 1 (.tuple []))) ↔
      ∃ as p s, y = lift (IntList.eisenInput as p s) ∧ IntList.EisenCertGood as p s) ∧
    ((∃ σ k o, Runs program.on4 σ y k o ∧ o.result = .returned (.case ⟨"answer", 3⟩ 2 (.tuple []))) ↔ ∃ as rs, y = lift (modInput as rs) ∧ ModCertGood as rs) := by
  have e (x : LoomE3.Value) : lower y = x ↔ y = lift x := ⟨fun h => by rw [← h, lift_lower], fun h => by rw [h, lower_lift]⟩
  have h := LoomE3.ShelfPoly.yes_iff_good (lower y)
  simp only [e] at h
  exact ⟨LoomE3.may_return.trans h.1, LoomE3.may_return.trans h.2⟩

/-- And they get it from every allowance that covers some price. -/
theorem accepts : (∀ {as p s}, IntList.EisenCertGood as p s → ∃ q, Returns program.on4 (lift (IntList.eisenInput as p s)) (.case ⟨"answer", 3⟩ 1 (.tuple [])) q) ∧
    ∀ {as rs}, ModCertGood as rs → ∃ q, Returns program.on4 (lift (modInput as rs)) (.case ⟨"answer", 3⟩ 2 (.tuple [])) q :=
  ⟨fun h => let ⟨_, h⟩ := LoomE3.ShelfPoly.accepts.1 h; ⟨_, h.on4⟩, fun h => let ⟨_, h⟩ := LoomE3.ShelfPoly.accepts.2 h; ⟨_, h.on4⟩⟩

/-- The two inputs of the shelf, at the prices of its table. -/
theorem prices : Returns program.on4 (lift (IntList.eisenInput [2, 0, 1] 2 0)) (.case ⟨"answer", 3⟩ 1 (.tuple [])) ⟨2897, 234⟩ ∧
    Returns program.on4 (lift (modInput [1, 0, -7, 3, 1] rows2)) (.case ⟨"answer", 3⟩ 2 (.tuple [])) ⟨54074, 4657⟩ := ⟨returns1.on4, returns2.on4⟩

theorem enters (y : Value) : program.on4.enters none y = y.ok program.on4 := LoomE3.enters_as enters_poly y
end LoomE4.Older12

/-! ## 14, a table that changes -/
namespace LoomE4.Older14
open LoomE3.TableShelf Table14

/-- **The program returns the sum of the numbers last written, at a price with a formula**, if all ways have the depth of the table. -/
theorem returns (d : Nat) (xs : List (Key × Nat)) (ks : List Key) (hx : ∀ c ∈ xs, c.1.length = d) (hk : ∀ j ∈ ks, j.length = d) :
    Returns program.on4 (lift (input d xs ks)) (.nat (ks.map fun j => lastNat 0 j xs).sum) (totalPrice d xs ks).on4 := (typedReturns d xs ks hx hk).on4

/-- Whatever a run returns, with any allowance and schedule, is that sum, and it paid that price. -/
theorem anyRun {d : Nat} {xs : List (Key × Nat)} {ks : List Key} (hx : ∀ c ∈ xs, c.1.length = d) (hk : ∀ j ∈ ks, j.length = d) {σ : Schedule} {k : Pair} {o : Outcome} {v : Value}
    (h : Runs program.on4 σ (lift (input d xs ks)) k o) (hr : o.result = .returned v) :
    v = .nat (ks.map fun j => lastNat 0 j xs).sum ∧ (totalPrice d xs ks).on4 ≤ k ∧ total o.trace = (totalPrice d xs ks).on4 := by
  rcases runs_without_schedule h with ⟨_, _, hi⟩ | h
  · rw [hi] at hr; cases hr
  obtain ⟨o', _, hu, h₁, h₂⟩ := returns d xs ks hx hk k
  obtain rfl := hu o h
  by_cases hp : (totalPrice d xs ks).on4 ≤ k
  · obtain ⟨he, ht, _⟩ := h₁ hp
    exact ⟨(End.returned.inj (hr.symm.trans he)), hp, ht⟩
  · obtain ⟨_, he, _⟩ := h₂ hp
    rw [he] at hr; cases hr

/-- **On any input at all**: what is returned at some price is what `rawMain` says, a function written without steps and prices. -/
theorem anyInput (y w : Value) : (∃ p, Returns program.on4 y w p) ↔ rawMain (lower y) = some (lower w) := by
  have h := LoomE3.returns_on4 (P := program) (x := lower y) (v := lower w)
  rw [lift_lower, lift_lower] at h
  rw [h]
  refine ⟨fun ⟨p, h⟩ => ?_, fun h => let ⟨p, h, _⟩ := (returned_iff _ _).1 h; ⟨p, h⟩⟩
  obtain ⟨o, ho, _, hr, _⟩ := h p
  exact ordinaryReturned ho (hr ⟨Nat.le_refl _, Nat.le_refl _⟩).1

/-- If one way in the input is too short or too long, no run returns a value. -/
theorem wrongWay {d : Nat} {xs : List (Key × Nat)} {ks : List Key} (hl : (∃ c ∈ xs, c.1.length ≠ d) ∨ ∃ j ∈ ks, j.length ≠ d) {σ : Schedule} {k : Pair} {o : Outcome} {v : Value}
    (h : Runs program.on4 σ (lift (input d xs ks)) k o) : o.result ≠ .returned v := fun hr => by
  obtain ⟨_, _, h, hr⟩ := LoomE3.returned_back h hr
  rw [lower_lift] at h
  exact whole_outside hl h hr

theorem enters (y : Value) : program.on4.enters none y = y.ok program.on4 := LoomE3.enters_as enters_table y
end LoomE4.Older14
