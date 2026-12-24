# Three mistakes, with real Lean messages

Run the commands from prove/, after the setup in the page. These files are intentionally wrong and are not proof imports.

1. `lean -j1 mistakes/01.lean` gives “Application type mismatch”: Value.nat n has type Value, but valueNat expects Nat. The mathematical natural n is not the Loom value wrapping n. Use `exact valueNat n`.
2. `lean -j1 mistakes/02.lean` gives “Tactic rfl failed: ... is not definitionally equal ...”. Unfolding the outer recursive call has not established the smaller answer. Change `rw [atSucc]` to `rw [atSucc,ih]`; then `simp [primEvent,Nat.add_mul,Nat.mul_add]; omega`. Look at the goal as well as the hypotheses.
3. `lean -j1 mistakes/03.lean` gives “Type mismatch”: h has type Runs program σ x k o, not the value equation. Replace `exact h` by `exact value_of_run h hr`. A run is more data than a value, and a return must be shown.

None of these error messages proves that the program is wrong. Each diagnoses a gap or wrong type in the attempted proof.
