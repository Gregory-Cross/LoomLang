import Shelf4.Fractions.Proved
/-
The program of `data/fractions.json`, whole: `main` gives x · x + 1/2 for a fraction x, and the nineteen definitions stand after it.
The same steps prove any other `main` that uses them: one theorem of `Proved.lean` for each call.
-/
namespace LoomE4.Fractions

def body_main : Expr :=
  .call ⟨"main", "answer"⟩ 14 [
    .call ⟨"main", "square"⟩ 16 [.loc ⟨"main", "x1"⟩ 0, .loc ⟨"main", "x2"⟩ 0],
    .lit ⟨"main", "half1"⟩ (.tuple [.case ⟨"signed", 2⟩ 0 (.nat 1), .nat 2])]
def program : Program := ⟨[Signed.sign], ⟨"main", 1, .plain body_main⟩ :: Signed.library (· + 1) ++ library (· + 1), 0⟩

theorem has : Has program (· + 1) := by
  constructor
  · intro i d h
    have hi : i < 10 := (List.getElem?_eq_some_iff.1 h).1
    simpa [program, List.getElem?_append_left (show i < (Signed.library (· + 1)).length from hi)] using h
  · intro i d h
    simpa [program, List.getElem?_append_right (show (Signed.library (· + 1)).length ≤ 10 + i from Nat.le_add_right 10 i),
      show 10 + i - (Signed.library (· + 1)).length = i from Nat.add_sub_cancel_left 10 i] using h

theorem main_value {v : Value} {x : Rat} (hv : Means v x) : program.value 0 [v] = some (fraction (x * x + 1 / 2)) := by
  have half : Means (.tuple [.case ⟨"signed", 2⟩ 0 (.nat 1), .nat 2]) (1 / 2) :=
    ⟨_, 1, 2, rfl, ⟨1, .inl ⟨rfl, rfl⟩⟩, by decide, by rw [Rat.mkRat_eq_div]; rfl⟩
  rw [value_plain (P := program) (d := ⟨"main", 1, .plain body_main⟩) rfl rfl, body_main]
  simp [ev, evs, multiply_value has hv hv, add_value has (fraction_means _) half]

/-- Whatever is allowed, and also if somebody may break the run off: a returned answer to x is x · x + 1/2. -/
theorem mainRun {σ : Schedule} {v : Value} {x : Rat} (hv : Means v x) {k : Pair} {o : Outcome} {w : Value} (h : Runs program σ v k o)
    (hr : o.result = .returned w) : w = fraction (x * x + 1 / 2) := by
  have := value_of_run h hr
  rw [show program.entry = 0 from rfl, main_value hv] at this
  exact (Option.some.inj this).symm

theorem mainReturns {v : Value} {x : Rat} (hv : Means v x) : ∃ p, Returns program v (fraction (x * x + 1 / 2)) p := returns_of_value (main_value hv)

end LoomE4.Fractions
