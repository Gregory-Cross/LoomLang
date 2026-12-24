import Shelf
/-
What FROZEN.md asks for, written out by the second reader and derived from the package. Read `Yes`, `MyGood` and the statements; the rest is proof.
-/
open LoomE3
namespace Second
/-- Some run of program 08 on v, with the allowance k and under the schedule σ, returned prime.0(⟨⟩). -/
def Yes (σ : Schedule) (v : Value) (k : Pair) : Prop :=
  ∃ o, Runs ShelfPrime.program σ v k o ∧ o.result = .returned (.case ⟨"prime", 1⟩ 0 (.tuple []))

/-! 08, sound: no premise on v, k, σ. -/
theorem sound08 (σ : Schedule) (v : Value) (k : Pair) (h : Yes σ v k) :
    ∃ (n : Nat) (c : Value), v = .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c] ∧ 2 ≤ n ∧ ∀ d : Nat, (∃ e, n = d * e) → d = 1 ∨ d = n := by
  obtain ⟨o, h, hy⟩ := h; exact ShelfPrime.primeRun σ v k o h hy

/-! 08, exact: my own right certificates, with every test that the program makes. -/
mutual
inductive MyGood : Nat → Value → Prop where
  | two : MyGood 2 (.case ⟨"pcert", 2⟩ 0 (.tuple []))
  | tree {n g r rs} : 2 < n → 1 < g → g < n → MyRows n g 1 1 (r :: rs) → g ^ (n - 1) % n = 1 → MyGood n (.case ⟨"pcert", 2⟩ 1 (.tuple [.nat g, .tuple (r :: rs)]))
/-- The rows, as a list: all q above `last`, and `acc` times the product of the q^k is n − 1. -/
inductive MyRows : Nat → Nat → Nat → Nat → List Value → Prop where
  | none {n g last} : MyRows n g last (n - 1) []
  | row {n g last acc q k t c rs} : last < q → q < n → 1 ≤ k → k ≤ n - 1 → 1 ≤ t → t ≤ n - 1 → q * t = n - 1 → MyGood q c → g ^ t % n ≠ 1 →
      1 ≤ acc * q ^ k → acc * q ^ k ≤ n - 1 → MyRows n g q (acc * q ^ k) rs → MyRows n g last acc (.tuple [.nat q, .nat k, .nat t, c] :: rs)
end
open ShelfPrime in
theorem good_of_mine {n c} (h : MyGood n c) : Good n c := by
  refine MyGood.rec (motive_1 := fun n c _ => Good n c)
    (motive_2 := fun n g last acc rs _ => ∀ fs i, fs.drop i = rs → i ≤ fs.length → GoodRows n g fs i last acc) .leaf ?_ ?_ ?_ h
  · intro n g r rs h1 h2 h3 _ h5 ih
    exact .node h1 h2 h3 (by simp) (ih _ 0 rfl (by simp)) h5
  · intro n g last fs i he hi
    have : fs.length ≤ i := List.drop_eq_nil_iff.1 he
    obtain rfl : i = fs.length := by omega
    exact .done
  · intro n g last acc q k t c rs h1 h2 h3 h4 h5 h6 h7 _ h9 h10 h11 _ ihc ihr fs i he hi
    have hl : i < fs.length := by
      rcases Nat.lt_or_ge i fs.length with h | h
      · exact h
      · rw [List.drop_eq_nil_of_le h] at he; cases he
    rw [List.drop_eq_getElem_cons hl] at he
    injection he with e1 e2
    exact .next (by rw [List.getElem?_eq_getElem hl, e1]) h1 h3 h7 h9 ihc h11 (ihr fs (i + 1) e2 hl)
open ShelfPrime in
theorem mine_of_good {n c} (h : Good n c) : MyGood n c := by
  refine Good.rec (motive_1 := fun n c _ => MyGood n c)
    (motive_2 := fun n g fs i prev acc _ => 1 < n → 0 < prev → 0 < acc → MyRows n g prev acc (fs.drop i)) .two ?_ ?_ ?_ h
  · intro n g fs h1 h2 h3 h4 _ h6 ih
    have := ih (by omega) (by omega) (by omega)
    cases fs with
    | nil => simp at h4
    | cons r rs => exact .tree h1 h2 h3 this h6
  · intro n g fs prev _ _ _; rw [List.drop_length]; exact .none
  · intro n g fs i prev acc q k t c hr hp hk ht hu _ hc _ ihc ihr hn hp0 ha
    obtain ⟨b1, b2, b3, b4, b5⟩ := row_bounds hn (by omega) ha ht hc
    obtain ⟨hl, e⟩ := List.getElem?_eq_some_iff.1 hr
    rw [List.drop_eq_getElem_cons hl, e]
    exact .row hp b1 hk b2 b3 b4 ht ihc hu b5 hc (ihr hn (by omega) b5)

/-- Sharp in the allowance: for each v there is one price; a question with a right certificate gets the yes from every allowance that covers it and
from no other, and anything else gets it from none. The schedule here is the one without interruption. -/
theorem exact08 (v : Value) : (∃ n c, v = .tuple [.nat n, .case ⟨"claim", 3⟩ 0 c] ∧ MyGood n c) ↔ ∃ p : Pair, ∀ k : Pair, Yes none v k ↔ p.W ≤ k.W ∧ p.C ≤ k.C := by
  constructor
  · rintro ⟨n, c, rfl, h⟩
    obtain ⟨p, hp⟩ := ShelfPrime.accepts (good_of_mine h)
    refine ⟨p, fun k => ?_⟩
    obtain ⟨o, ho, hu, h1, h2⟩ := hp k
    constructor
    · rintro ⟨o', h', hy⟩
      obtain rfl := hu o' h'
      by_cases hk : p ≤ k
      · exact hk
      · obtain ⟨r, hr, _⟩ := h2 hk; rw [hr] at hy; cases hy
    · intro hk; exact ⟨o, ho, (h1 hk).1⟩
  · rintro ⟨p, hp⟩
    obtain ⟨o, ho, hy⟩ := (hp p).2 ⟨Nat.le_refl _, Nat.le_refl _⟩
    obtain ⟨n, c, e, h⟩ := (ShelfPrime.yes_iff_good v).1 ⟨_, _, o, ho, hy⟩
    exact ⟨n, c, e, mine_of_good h⟩

/-- A small allowance gives no yes, even with a right certificate: so the condition can't be left out. -/
theorem condition_needed : (∃ c, MyGood 7 c ∧ ¬ Yes none (.tuple [.nat 7, .case ⟨"claim", 3⟩ 0 c]) ⟨8625, 630⟩) := by
  refine ⟨ShelfPrime.cert7, mine_of_good ShelfPrime.good7, ?_⟩
  rintro ⟨o, ho, hy⟩
  obtain ⟨o', _, hu, _, h2⟩ := ShelfPrime.returns7 ⟨8625, 630⟩
  obtain rfl := hu o ho
  obtain ⟨r, hr, _⟩ := h2 (by intro h; exact absurd h.1 (by decide)); rw [hr] at hy; cases hy

/-! `P.value`: exactly what runs return, in both directions, for the entry; and what it says when no run returns. -/
theorem value_none (P : Program) (x : Value) : P.value P.entry [x] = none ↔ ∀ σ k o v, Runs P σ x k o → o.result ≠ .returned v := by
  constructor
  · intro h σ k o v hr hv; rw [value_of_run hr hv] at h; cases h
  · intro h; cases hv : P.value P.entry [x] with
    | none => rfl
    | some v => obtain ⟨σ, k, o, hr, he⟩ := value_iff_run.1 hv; exact absurd he (h σ k o v hr)
/-- A program that calls itself without end has no value, and one whose rules don't fit has none. -/
def loop : Program := ⟨[], [⟨"f", 1, .plain (.call ⟨"f", "s"⟩ 0 [.loc ⟨"f", "x"⟩ 0])⟩], 0⟩
example (x : Value) : loop.value 0 [x] = none := by
  cases h : loop.value 0 [x] with
  | none => rfl
  | some v =>
    exfalso
    have key : ∀ c v, Gives loop c v → (c = .transfer 0 [x] ∨ c = .eval [x] (.call ⟨"f", "s"⟩ 0 [.loc ⟨"f", "x"⟩ 0]) ∨
        c = .obtain [x] ⟨"f", "s"⟩ (.call 0) [] [.loc ⟨"f", "x"⟩ 0] ∨ c = .obtain [x] ⟨"f", "s"⟩ (.call 0) [x] []) → False := by
      intro c v h
      induction h with
      | plain hd hb _ ih => rintro (e | e | e | e) <;> cases e; cases hd; cases hb; exact ih (.inr (.inl rfl))
      | call _ ih => rintro (e | e | e | e) <;> cases e; exact ih (.inr (.inr (.inl rfl)))
      | child h _ _ ih => rintro (e | e | e | e) <;> cases e; cases h; rename_i h; cases h; exact ih (.inr (.inr (.inr rfl)))
      | event he _ ih => rintro (e | e | e | e) <;> cases e; cases he; exact ih (.inl rfl)
      | ruled hd hb => rintro (e | e | e | e) <;> cases e; cases hd; cases hb
      | _ => rintro (e | e | e | e) <;> cases e
    exact key _ _ (value_iff.1 h) (.inl rfl)
def stuck : Program := ⟨[], [⟨"f", 1, .ruled [⟨[.con0 truth 1], .lit ⟨"f", "s"⟩ (.nat 1)⟩]⟩], 0⟩
example : stuck.value 0 [.nat 5] = none := by rw [value_ruled rfl rfl]; rfl
example : stuck.value 0 [.case truth 1 .empty] = some (.nat 1) := by rw [value_ruled rfl rfl]; rfl

/-! 06 -/
theorem all06 (σ : Schedule) (x : Value) (k : Pair) (o : Outcome) (v : Value) (h : Runs ShelfDouble.program σ x k o) (hv : o.result = .returned v) :
    (v = .case ⟨"truth", 2⟩ 1 (.tuple []) ↔ ∃ n q more, x = .tuple (.nat n :: .nat q :: more) ∧ n = 2 * q) ∧
    (v = .case ⟨"truth", 2⟩ 0 (.tuple []) ↔ ∃ n q more, x = .tuple (.nat n :: .nat q :: more) ∧ n ≠ 2 * q) := by
  obtain rfl := ShelfDouble.answerRun h hv
  constructor
  · refine (ShelfDouble.yes_iff x).trans ?_; simp only [ShelfDouble.input, Nat.two_mul]
  · constructor
    · intro h
      by_cases hx : ∃ n q more, x = .tuple (.nat n :: .nat q :: more)
      · obtain ⟨n, q, more, rfl⟩ := hx
        refine ⟨n, q, more, rfl, fun e => ?_⟩
        rw [show ShelfDouble.answer (.tuple (.nat n :: .nat q :: more)) = ShelfDouble.yes from ite_eq_left (by omega)] at h
        simp [ShelfDouble.yes] at h
      · have : ShelfDouble.answer x = .none := by
          unfold ShelfDouble.answer; split
          · exact absurd ⟨_, _, _, rfl⟩ hx
          · rfl
        rw [this] at h; simp [Value.none, option] at h
    · rintro ⟨n, q, more, rfl, h⟩; exact ite_eq_right (by omega)
theorem enough06 (n q : Nat) (k : Pair) (hk : ShelfDouble.price n q ≤ k) :
    ∃ o, Runs ShelfDouble.program none (.tuple [.nat n, .nat q]) k o ∧ (o.result = .returned (.case ⟨"truth", 2⟩ 1 (.tuple [])) ↔ n = 2 * q) := by
  obtain ⟨o, ho, _, h, _⟩ := ShelfDouble.whole n q [] k
  refine ⟨o, ho, ?_⟩; rw [(h hk).1]
  by_cases e : n = q + q
  · simp only [e, ite_true, ShelfDouble.yes, truth, Value.empty, true_iff]; omega
  · simp only [e, ite_false, ShelfDouble.no, truth, Value.empty]
    exact ⟨fun h => by simp at h, fun h => absurd h (by omega)⟩
#print axioms sound08
#print axioms exact08
#print axioms value_none
#print axioms all06
#print axioms enough06

/-! Where the words of a statement come from: every constant that its unfolded text uses, by module, down to Lean's core. -/
open Lean in
partial def reach (env : Environment) (todo : List Name) (seen : NameSet) : NameSet := match todo with
  | [] => seen
  | n :: r => if seen.contains n then reach env r seen else match env.find? n with
    | none => reach env r seen
    | some i =>
      let own := match env.getModuleIdxFor? n with | some k => let m := env.header.moduleNames[k.toNat]!; m.getRoot == `Shelf || m.getRoot == `LoomE3 | none => true
      let next := if !own then [] else i.type.getUsedConstants.toList ++ (match i with
        | .defnInfo d => d.value.getUsedConstants.toList | .inductInfo d => d.ctors | _ => [])
      reach env (next ++ r) (seen.insert n)
open Lean Elab Command in
run_cmd do
  let env ← getEnv
  for t in [`LoomE3.ShelfPrime.primeRun, `LoomE3.ShelfPrime.yes_iff_good, `LoomE3.ShelfDouble.answerRun] do
    let some i := env.find? t | throwError "no {t}"
    let s := reach env i.type.getUsedConstants.toList {}
    let mut by_ : Std.TreeMap String (List String) := {}
    for n in s.toList do
      let m := match env.getModuleIdxFor? n with | some k => toString env.header.moduleNames[k.toNat]! | none => "here"
      if m.startsWith "Shelf" || m.startsWith "LoomE3" then by_ := by_.insert m ((toString (n.replacePrefix `LoomE3 .anonymous)) :: by_.getD m [])
    logInfo m!"{t}\n{"\n".intercalate (by_.toList.map fun (m, l) => s!"  {m} ({l.length}): {" ".intercalate (l.filter fun x => (x.splitOn "match_").length < 2 && (x.splitOn "._").length < 2)}")}"
end Second
