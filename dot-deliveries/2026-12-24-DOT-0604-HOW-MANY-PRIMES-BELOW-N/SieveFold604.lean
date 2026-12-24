import SieveJoin604
import SwarJoin604
namespace Sieve604

theorem sourceSieve_bounded (n : Nat) : sourceSieve n < 2^n := by
  apply Classical.byContradiction
  intro hn
  obtain ⟨i,hi,hb⟩ := Nat.exists_ge_and_testBit_of_ge_two_pow (x := sourceSieve n) (n := n) (by omega)
  have hk := (sourceSieve_prime_bits n i).mp hb
  omega

/-- Exact arithmetic result for the actual bit-sieve and actual SWAR
    recurrence (no mask or population-count premises remain). -/
theorem packed_answer_correct (n : Nat) :
    Fold604.fold (sourceSieve n) 1 n = primeCount n := by
  rw [SWAR.fold_correct n _ (sourceSieve_bounded n)]
  exact sourceAnswer_correct n

end Sieve604
#print axioms Sieve604.packed_answer_correct
