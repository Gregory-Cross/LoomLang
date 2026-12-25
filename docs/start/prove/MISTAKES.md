# Three mistakes, and what Lean says

Each file in [mistakes](mistakes) is wrong on purpose. After the steps of [the page](../PROVE.md) try one in this folder, for example `lean mistakes/01.lean`. That Lean refuses a proof doesn't mean that the program is wrong.

1. [01.lean](mistakes/01.lean): "Application type mismatch". `Value.nat n` is a value of Loom, but `valueNat` wants the number n itself. For `exact valueNat (Value.nat n)` write `exact valueNat n`.
2. [02.lean](mistakes/02.lean): "Tactic `rfl` failed". After `atSucc` the call for n is still there; computing doesn't remove it, only the induction hypothesis `ih` does. For `rfl` write `rw [ih]; simp [primEvent, Nat.add_mul, Nat.mul_add]; omega`.
3. [03.lean](mistakes/03.lean): "Type mismatch". `h` is a run, but the goal is an equation. For `exact h` write `exact value_of_run h hr`: a run gives the equation only together with `hr`, that it returned.
