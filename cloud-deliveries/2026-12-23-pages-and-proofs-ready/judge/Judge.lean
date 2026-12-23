import LoomE3
open LoomE3
/- The claim in full, with none of the new definitions. -/
theorem mine (n : Nat) (k : Pair) :
    Parity.program.enters none (.nat n) = true ∧
    ((Parity.fullPrice n).W ≤ k.W ∧ (Parity.fullPrice n).C ≤ k.C →
      (outcome Parity.program none (.nat n) k).result = .returned (.nat (n % 2)) ∧
      total (outcome Parity.program none (.nat n) k).trace = Parity.fullPrice n) ∧
    (k.W < (Parity.fullPrice n).W ∨ k.C < (Parity.fullPrice n).C →
      ∃ r, (outcome Parity.program none (.nat n) k).result = .cut r) := by
  obtain ⟨_, h⟩ := Parity.solves
  obtain ⟨he, hb⟩ := h n
  have h2 := behaves_iff.1 hb k
  refine ⟨he, fun hk => ⟨(h2.1 hk).1, (h2.1 hk).2.1⟩, fun hk => ?_⟩
  obtain ⟨r, hr, _⟩ := h2.2 (fun hh => by have a := hh.1; have b := hh.2; omega)
  exact ⟨r, hr⟩
#print axioms mine
#print axioms Gcd.solves
#print axioms TupleSum.solves
#print axioms Sum.solves
#print axioms Search.solves
#eval (Parity.fullPrice 0, Parity.fullPrice 1, Parity.fullPrice 7)
