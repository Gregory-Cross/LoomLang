import PackedMain
/- PROPOSED. The statement of the program of rows as numbers and every definition under it, written out once more. -/
open LoomE4 LoomE4.Rows592
example (n : Nat) (rs : List Nat) : Valid n rs ↔ ∀ r ∈ rs, r < 2 ^ (n + 1) := Iff.rfl
example (n r x : Nat) : RowsMath.dot (n + 1) r x = (RowsMath.dot n r x ^^ (r.testBit n && x.testBit n)) := rfl
example (r x : Nat) : RowsMath.dot 0 r x = false := rfl
example (n : Nat) (rs : List Nat) (x : Nat) : RowsMath.Solves n rs x ↔ x < 2 ^ n ∧ ∀ r ∈ rs, RowsMath.dot n r x = r.testBit n := Iff.rfl
example (n : Nat) (rs : List Nat) : RowsMath.Inconsistent n rs ↔ ¬ ∃ x, RowsMath.Solves n rs x := Iff.rfl
example : yesSat = .case ⟨"linear", 2⟩ 0 (.tuple []) ∧ yesUnsat = .case ⟨"linear", 2⟩ 1 (.tuple []) := ⟨rfl, rfl⟩
example (n : Nat) (rs : List Nat) (mode w : Nat) : question n rs mode w = .tuple [.nat n, .tuple (rs.map .nat), .nat mode, .nat w] := rfl
/-- x = 0 and x = 1 together have no solution, x = 1 alone has one: neither word is empty. -/
example : ¬ RowsMath.Inconsistent 1 [3] := fun h => h ⟨1, by decide, by decide⟩
example (σ : Schedule) (v : Value) (k : Pair) (out : Outcome) (h : Runs program σ v k out) (o : Value)
    (ho : o = yesSat ∨ o = yesUnsat) (hr : out.result = .returned o) :
    ∃ n rs mode w, v = question n rs mode w ∧ Valid n rs ∧ ((mode = 0 ∧ o = yesSat ∧ RowsMath.Solves n rs w) ∨
      (mode = 1 ∧ o = yesUnsat ∧ w < 2 ^ rs.length ∧ RowsMath.Inconsistent n rs)) := packed_run_sound σ v k out h o ho hr
