import LoomE3
/-
Attempts to satisfy the claim with programs that are wrong. The claim: on every natural n the program returns n + 1 at
the price `cost n`. `right` satisfies it. For each wrong one Lean proves here that it doesn't.
Then: two programs or inputs that satisfy `Returns` and are refused by the edition, and one that satisfies `Behaves`
and is malformed. They show what the smaller words don't say.
-/
namespace LoomE3.Attempts

def at_ (o : String) : Site := ⟨"f", o⟩
def one (e : Expr) : Program := ⟨[], [⟨"f", 1, .plain e⟩], 0⟩
def plusOne : Expr := .prim (at_ "add") .add (.loc (at_ "n") 0) (.lit (at_ "one") (.nat 1))
def cost (n : Nat) : Pair := entryQuote.price + (localQuote.price + literalQuote.price + (addQuote n 1).price)

/-- The claim, for any program. -/
def Claim (P : Program) : Prop := Solves P .nat (fun n => .nat (n + 1)) cost

theorem enters_nat (P : Program) (h : P.admitted = true) (h' : P.screened = true) (n : Nat) :
    P.enters none (.nat n) = true := by simp [Program.enters, h, h', Program.scheduleOk, Value.ok]

def right : Program := one plusOne
theorem right_claim : Claim right := ⟨⟨0⟩, fun n => ⟨enters_nat _ (by decide) (by decide) n,
  program_returns_whole rfl rfl (computes_add (computes_loc rfl) computes_lit)⟩⟩

/-! ## 1 · A constant: right on 0, wrong everywhere else -/

def constant : Program := one (.lit (at_ "one") (.nat 1))
theorem constant_wrong : ¬ Claim constant := fun h => by
  have hr : Returns constant (.nat 1) (.nat 1) ⟨2, 0⟩ := returns_of_computed (n := 9) (k := ⟨9, 9⟩) rfl
  exact absurd (congrArg (fun | Value.nat n => n | _ => 0) (((h.2 1).2).unique hr).1) (by decide)
/-- Not even with another price: at 1 no price makes the claim true. -/
theorem constant_wrong_at_any_price : ¬ ∃ p, Solves constant .nat (fun n => .nat (n + 1)) p := fun ⟨_, h⟩ => by
  have hr : Returns constant (.nat 1) (.nat 1) ⟨2, 0⟩ := returns_of_computed (n := 9) (k := ⟨9, 9⟩) rfl
  exact absurd (congrArg (fun | Value.nat n => n | _ => 0) (((h.2 1).2).unique hr).1) (by decide)

/-! ## 2 · Every value right, one read too many -/

def dear : Program := one (.letIn (at_ "let") (.loc (at_ "m") 0) plusOne)
theorem dear_values (n : Nat) : Returns dear (.nat n) (.nat (n + 1))
    (entryQuote.price + (localQuote.price + (localQuote.price + literalQuote.price + (addQuote n 1).price))) :=
  program_returns_whole rfl rfl (computes_let (computes_loc rfl) (computes_add (computes_loc rfl) computes_lit))
theorem dear_wrong : ¬ Claim dear := fun h => by
  have := congrArg Pair.W ((h.2 0).2.unique (dear_values 0)).2
  revert this; decide

/-! ## 3 · Right on every number but 1, where it never ends -/

def test : Expr := .prim (at_ "cmp") .compare (.loc (at_ "m") 0) (.lit (at_ "k") (.nat 1))
def again : Expr := .call (at_ "again") 0 [.loc (at_ "same") 1]
def body : Expr := .caseOf (at_ "test") test order [(1, again)] (some plusOne)
def loops : Program := one body
def round : Pair := (localQuote.price + literalQuote.price + (compareQuote 1 1).price) + (localQuote.price + callQuote.price)

/-- What it does on the other numbers is right, at the price of the test and the sum. -/
theorem loops_elsewhere (n : Nat) (hn : n ≠ 1) : Returns loops (.nat n) (.nat (n + 1)) (entryQuote.price +
    ((localQuote.price + literalQuote.price + (compareQuote n 1).price) +
      (localQuote.price + literalQuote.price + (addQuote n 1).price))) := by
  have hc : Computes loops [.nat n] test (orderOf n 1) (localQuote.price + literalQuote.price + (compareQuote n 1).price) :=
    computes_compare (computes_loc rfl) computes_lit
  have ha : analyse [.nat n] order [(1, again)] (some plusOne) (orderOf n 1) = some (.eval [.nat n] plusOne) := by
    simp only [orderOf]
    rw [ite_eq_right hn]
    split <;> rfl
  exact program_returns_whole rfl rfl (computes_caseOf hc ha (computes_add (computes_loc rfl) computes_lit))

/-- One visit of the body on 1 ends at the next one, after paying `round`. -/
theorem one_round (r : Pair) (t : List Event) : ∃ t', Reach loops none ⟨.eval [.nat 1] body, [], r + round, t⟩
    ⟨.eval [.nat 1] body, [], r, t'⟩ := by
  have hc : Computes loops [.nat 1] test (.case order 1 .empty) (localQuote.price + literalQuote.price + (compareQuote 1 1).price) :=
    computes_compare (computes_loc rfl) computes_lit
  have ho : Obtains loops [.empty, .nat 1] [.loc (at_ "same") 1] [.nat 1] localQuote.price := obtains_one (computes_loc rfl)
  unfold round
  rw [Pair.split]
  obtain ⟨t₁, h₁⟩ := hc [.arms [.nat 1] order [(1, again)] (some plusOne)] (r + (localQuote.price + callQuote.price)) t
  obtain ⟨t₂, h₂⟩ := obtains_event (s := at_ "again") (op := .call 0) ho rfl [] r t₁
  exact ⟨t₂, reach_move rfl (h₁.trans (reach_move rfl (reach_move rfl (h₂.trans (reach_move rfl (.refl _))))))⟩

def rounds : Nat → Pair
  | 0 => ⟨0, 0⟩
  | N + 1 => rounds N + round
theorem rounds_W (N : Nat) : N ≤ (rounds N).W := by
  induction N with
  | zero => exact Nat.le_refl _
  | succ N ih => show N + 1 ≤ (rounds N).W + round.W; have : 1 ≤ round.W := by decide
                 omega

theorem many_rounds : ∀ (N : Nat) (r : Pair) (t : List Event), ∃ t', Reach loops none
    ⟨.eval [.nat 1] body, [], r + rounds N, t⟩ ⟨.eval [.nat 1] body, [], r, t'⟩
  | 0, r, t => ⟨t, .refl _⟩
  | N + 1, r, t => by
    rw [rounds, Pair.split]
    obtain ⟨t₁, h₁⟩ := many_rounds N (r + round) t
    obtain ⟨t₂, h₂⟩ := one_round r t₁
    exact ⟨t₂, h₁.trans h₂⟩

/-- On 1 the run is refused with every allowance. Otherwise it would have paid some W, and with a larger allowance it
would do the same; but a larger allowance pays more than W rounds. -/
theorem loops_refused {k : Pair} {o : Outcome} (h : Runs loops none (.nat 1) k o) : o.result.isCut = true := by
  cases hc : o.result.isCut with
  | true => rfl
  | false =>
    exfalso
    let N := (total o.trace).W + 1
    obtain ⟨o', h', _, ht⟩ := larger_allowance h hc (k' := k + rounds N + entryQuote.price)
      ⟨by simp only [Pair.add_W]; omega, by simp only [Pair.add_C]; omega⟩
    obtain ⟨t₁, h₁⟩ := reach_paid (P := loops) (c := .enter (.nat 1)) (k := []) (b := k + rounds N) (t := [])
      (s := loops.entrySite) (q := entryQuote) (c' := .transfer loops.entry [.nat 1]) (k' := []) rfl
    obtain ⟨t₂, h₂⟩ := many_rounds N k t₁
    have hr : Reach loops none (start (.nat 1) (k + rounds N + entryQuote.price)) ⟨.eval [.nat 1] body, [], k, t₂⟩ :=
      h₁.trans (reach_move rfl h₂)
    have he := ends_run loops none ⟨.eval [.nat 1] body, [], k, t₂⟩
    have ho : o' = run loops none ⟨.eval [.nat 1] body, [], k, t₂⟩ := by
      rw [← runs_iff.1 h', outcome, run_reach hr]
    obtain ⟨l, hl⟩ := ends_trace he
    have h₃ := total_append_le l t₂
    simp only at hl
    rw [hl, ← ho, ht] at h₃
    have h₄ := reach_account hr
    have h₅ := rounds_W N
    have h₆ := congrArg Pair.W h₄
    have h₇ := h₃.1
    simp only [start, total, Pair.add_W] at h₆
    omega

theorem loops_never (v : Value) (p : Pair) : ¬ Returns loops (.nat 1) v p := fun h => by
  obtain ⟨o, ho, _, h₁, _⟩ := h p
  have := loops_refused ho
  rw [(h₁ ⟨Nat.le_refl _, Nat.le_refl _⟩).1] at this
  cases this
/-- Whatever values and prices are claimed: a program that never ends on 1 does not solve anything on all naturals. -/
theorem loops_wrong : ¬ ∃ f p, Solves loops .nat f p := fun ⟨_, _, h⟩ => loops_never _ _ (h.2 1).2

/-! ## 4 · A program that fails on an input (no rule matches) returns nothing there -/

theorem failing_wrong (x n : Nat) (v : Value) (p : Pair) : ¬ Returns Search.program (.tuple [.nat x, .nat n]) v p := fun h => by
  cases (Behaves.unique h (Search.fails_whole x n)).1

/-! ## What the smaller words don't say -/

/-- An analysis as operand: `admitted`, and it returns; but the edition refuses it before entry. So `Returns` alone, and
`admitted` with it, hold of a program that has no run in Loom. `Solves` asks for `enters`. -/
def operand : Program := one (.len (at_ "len") (.caseOf (at_ "test") (.loc (at_ "n") 0) option [] (some (.loc (at_ "m") 0))))
theorem operand_returns : operand.admitted = true ∧ Returns operand (.nat 1) .none ⟨4, 0⟩ ∧ operand.enters none (.nat 1) = false :=
  ⟨by decide, returns_of_computed (n := 20) (k := ⟨9, 9⟩) rfl, by decide⟩
theorem operand_wrong : ¬ ∃ f p, Solves operand .nat f p := fun ⟨_, _, h⟩ => by
  have h₁ := (h.2 1).1
  rw [operand_returns.2.2] at h₁; cases h₁

/-- An input with a case of an unknown choice: the theorem on other inputs holds, and the edition refuses the start. -/
theorem unknown_choice : Returns Parity.program (.case ⟨"colour", 3⟩ 1 .empty) .none ⟨6, 0⟩ ∧
    Parity.program.enters none (.case ⟨"colour", 3⟩ 1 .empty) = false :=
  ⟨Parity.not_a_number (fun _ h => by cases h), by decide⟩

/-- A local that no binder binds: `Behaves` holds with the end `malformed`. No such end is a return. -/
def unbound : Program := one (.loc (at_ "n") 1)
theorem unbound_behaves : Behaves unbound none (.nat 1) .malformed ⟨1, 0⟩ ∧ unbound.admitted = false := by
  refine ⟨behaves_iff.2 fun ⟨W, C⟩ => ?_, by decide⟩
  cases W with
  | zero =>
    have h : outcome unbound none (.nat 1) ⟨0, C⟩ = _ := run_stop rfl
    rw [h]
    exact ⟨fun hk => absurd hk.1 (Nat.not_succ_le_zero 0), fun _ => ⟨_, rfl, .inl ⟨rfl, Nat.zero_lt_one⟩⟩⟩
  | succ W =>
    have h₀ : step unbound none (start (.nat 1) ⟨W + 1, C⟩) =
        .go ⟨.transfer 0 [.nat 1], [], ⟨W, C⟩, [⟨⟨"f", "entry"⟩, 1, .topEntry, 1, 0⟩]⟩ := by
      simp only [step, start, plan, pay, entryQuote, Quote.known, Schedule.hits, Bool.false_eq_true, ite_false]
      rw [ite_eq_right (by omega), ite_eq_right (by omega)]
      simp; decide
    have h : outcome unbound none (.nat 1) ⟨W + 1, C⟩ = ⟨.malformed, ⟨W, C⟩, [⟨⟨"f", "entry"⟩, 1, .topEntry, 1, 0⟩]⟩ := by
      rw [outcome, run_go h₀, run_go (c' := ⟨.eval [.nat 1] (.loc (at_ "n") 1), [], ⟨W, C⟩, _⟩) rfl]
      exact run_stop rfl
    rw [h]
    exact ⟨fun _ => ⟨rfl, rfl, Pair.ext' (by simp only [Pair.add_W]; omega) (by simp only [Pair.add_C]; omega)⟩,
      fun hk => absurd (show (⟨1, 0⟩ : Pair) ≤ ⟨W + 1, C⟩ from ⟨Nat.le_add_left .., Nat.zero_le _⟩) hk⟩

#print axioms right_claim
#print axioms constant_wrong_at_any_price
#print axioms dear_wrong
#print axioms loops_wrong
#print axioms failing_wrong
#print axioms operand_wrong
#print axioms unknown_choice
#print axioms unbound_behaves
end LoomE3.Attempts
