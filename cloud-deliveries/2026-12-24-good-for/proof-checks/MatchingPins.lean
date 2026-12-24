import Shelf4.Matching.Whole
/- PROPOSED. The definitions under the statements of the matching program, each written out once more.
   A definition that is changed or emptied stops this file. -/
open LoomE4 Matching15 MatchingGenerated LoomE4.MatchingShelf
example (es ms : List (Nat × Nat)) : Matching es ms ↔
    (∀ e ∈ ms, e ∈ es) ∧ (ms.map (·.1)).Nodup ∧ (ms.map (·.2)).Nodup := Iff.rfl
example (es ms : List (Nat × Nat)) : Maximum es ms ↔
    Matching es ms ∧ ∀ other : List (Nat × Nat), Matching es other → other.length ≤ ms.length := Iff.rfl
example (es : List (Nat × Nat)) (ls rs : List Nat) : Cover es ls rs ↔ ∀ e ∈ es, e.1 ∈ ls ∨ e.2 ∈ rs := Iff.rfl
example (l r : Nat) (es ms : List (Nat × Nat)) (ls rs : List Nat) : CertGood l r es ms ls rs ↔
    (∀ e ∈ es, e.1 < l ∧ e.2 < r) ∧ (∀ e ∈ ms, e.1 < l ∧ e.2 < r) ∧ (∀ v ∈ ls, v < l) ∧ (∀ v ∈ rs, v < r) ∧
    Matching es ms ∧ Cover es ls rs ∧ ms.length = ls.length + rs.length := Iff.rfl
example (l r : Nat) (es ms : List (Nat × Nat)) (ls rs : List Nat) : input l r es ms ls rs =
    .tuple [.nat l, .nat r, .tuple (es.map fun e => .tuple [.nat e.1, .nat e.2]), .tuple (ms.map fun e => .tuple [.nat e.1, .nat e.2]),
      .tuple (ls.map .nat), .tuple (rs.map .nat)] := rfl
/-- Not every matching is a largest one: the word isn't empty. -/
example : ¬ Maximum [(0,0),(0,1),(1,0)] [(0,0)] := fun h => absurd (h.2 [(0,1),(1,0)] (by unfold Matching; decide)) (by decide)
example {x σ k o} (h : Runs program σ x k o) (hr : o.result = .returned (.nat 1)) :
    ∃ l r g m ls rs, x = input l r g m ls rs ∧ CertGood l r g m ls rs ∧ Maximum g m := ordinaryYes h hr
