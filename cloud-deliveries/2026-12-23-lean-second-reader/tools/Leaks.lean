import LoomE3
/-
What `Solves` lets through, and what it shuts out. Every line here is proved; it isn't meant for the folder of the text.
-/
namespace LoomE3.Leaks

def at_ (o : String) : Site := ⟨"f", o⟩
def one (e : Expr) : Program := ⟨[], [⟨"f", 1, .plain e⟩], 0⟩

theorem enters_ok {P : Program} (h : P.admitted = true) (h' : P.screened = true) {x : Value} (hx : x.ok P = true) :
    P.enters none x = true := by simp [Program.enters, h, h', hx, Program.scheduleOk]

/-! 1 · The coding carries the answer. This program reads field 2, and `Solves` calls that the greatest common divisor. -/
def reads : Program := one (.get (at_ "g") (.loc (at_ "p") 0) (.lit (at_ "two") (.nat 2)))
theorem answer_beside_input : ∃ p, Solves reads (fun q : Nat × Nat => .tuple [.nat q.1, .nat q.2, .nat (Nat.gcd q.1 q.2)])
    (fun q => .nat (Nat.gcd q.1 q.2)) p :=
  ⟨_, ⟨(0, 0)⟩, fun _ => ⟨enters_ok (by decide) (by decide) rfl,
    program_returns_whole rfl rfl (computes_get_inside (computes_loc rfl) computes_lit rfl)⟩⟩

/-! 2 · A task that asks too little: "a common divisor", with 1 as the answer that f picks. -/
def always : Program := one (.lit (at_ "one") (.nat 1))
theorem a_common_divisor : ∃ (f : Nat × Nat → Nat) (p : Nat × Nat → Pair), Solves always (fun q : Nat × Nat => .tuple [.nat q.1, .nat q.2]) (fun q => .nat (f q)) p ∧
    ∀ q, f q ∣ q.1 ∧ f q ∣ q.2 :=
  ⟨fun _ => 1, _, ⟨⟨(0, 0)⟩, fun _ => ⟨enters_ok (by decide) (by decide) rfl, program_returns_whole rfl rfl computes_lit⟩⟩,
    fun _ => ⟨Nat.one_dvd _, Nat.one_dvd _⟩⟩

/-! 3 · All sites have one name. No document says this program, since the reader refuses a name used twice. -/
def same : Program := one (.tup (at_ "s") [.loc (at_ "s") 0, .loc (at_ "s") 0])
theorem one_name_for_all_sites : ∃ p, Solves same .nat (fun n => .tuple [.nat n, .nat n]) p :=
  ⟨_, ⟨0⟩, fun _ => ⟨enters_ok (by decide) (by decide) rfl,
    program_returns_whole rfl rfl (computes_tup (obtains_two (computes_loc rfl) (computes_loc rfl)))⟩⟩

/-! 4 · A wasteful program, right all the same: its price has 2^m digits' worth of work that nobody needs. -/
def wasteful (m : Nat) : Program := one (.letIn (at_ "let") (.prim (at_ "add") .add (.lit (at_ "a") (.nat (2 ^ 2 ^ m)))
  (.lit (at_ "b") (.nat 0))) (.loc (at_ "n") 1))
theorem wasteful_solves (m : Nat) : ∃ p, Solves (wasteful m) .nat .nat p ∧ ∀ n, 2 ^ m ≤ (p n).W := by
  have hs : ∀ n, Returns (wasteful m) (.nat n) (.nat n) _ := fun n =>
    program_returns_whole rfl rfl (computes_let (computes_add computes_lit computes_lit) (computes_loc (v := .nat n) rfl))
  refine ⟨_, ⟨⟨0⟩, fun n => ⟨enters_ok rfl rfl rfl, hs n⟩⟩, fun n => ?_⟩
  have hb : bits (2 ^ 2 ^ m) = 2 ^ m + 1 := bits_two_pow _
  simp only [Pair.add_W, Quote.price, addQuote, hb]; omega

/-! 5 · Shut out, though a person might call it right: it says "no answer" by failing. `Behaves` can say it, `Solves` can't. -/
theorem failing_is_no_solution (f p) : ¬ Solves Search.program (fun q : Nat × Nat => .tuple [.nat q.1, .nat q.2]) f p := fun h => by
  cases (Behaves.unique (h.2 (0, 0)).2 (Search.fails_whole 0 0)).1

end LoomE3.Leaks
