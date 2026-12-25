import Shelf4.Signed.Proved
/-
The program of `data/signed.json`, whole: `main` gives x² − 10x + 3 for a number x from 0 on, and the ten definitions stand after it.
The same steps prove any other `main` that uses them: one theorem of `Proved.lean` for each call.
-/
namespace LoomE4.Signed

def body_main : Expr :=
  .call ⟨"main", "answer"⟩ 7 [
    .call ⟨"main", "left"⟩ 1 [.prim ⟨"main", "sum"⟩ .add (.prim ⟨"main", "square"⟩ .mul (.loc ⟨"main", "x1"⟩ 0) (.loc ⟨"main", "x2"⟩ 0)) (.lit ⟨"main", "three1"⟩ (.nat 3))],
    .call ⟨"main", "right"⟩ 1 [.prim ⟨"main", "tenfold"⟩ .mul (.lit ⟨"main", "ten1"⟩ (.nat 10)) (.loc ⟨"main", "x3"⟩ 0)]]
def program : Program := ⟨[sign], ⟨"main", 1, .plain body_main⟩ :: library (· + 1), 0⟩

theorem has : Has program (· + 1) := fun i d h => by simpa [program] using h

theorem main_value (x : Nat) : program.value 0 [.nat x] = some (signed (x * x - 10 * x + 3)) := by
  rw [value_plain (P := program) (d := ⟨"main", 1, .plain body_main⟩) rfl rfl, body_main]
  simp [ev, evs, primEvent, fromNat_value has, subtract_value has (signed_stands _) (signed_stands _)]
  congr 1; omega

/-- Whatever is allowed, and also if somebody may break the run off: a returned answer to x is x² − 10x + 3. -/
theorem mainRun {σ : Schedule} {x : Nat} {k : Pair} {o : Outcome} {v : Value} (h : Runs program σ (.nat x) k o) (hr : o.result = .returned v) :
    v = signed (x * x - 10 * x + 3) := by
  have := value_of_run h hr
  rw [show program.entry = 0 from rfl, main_value] at this
  exact (Option.some.inj this).symm

theorem mainReturns (x : Nat) : ∃ p, Returns program (.nat x) (signed (x * x - 10 * x + 3)) p := returns_of_value (main_value x)

end LoomE4.Signed
