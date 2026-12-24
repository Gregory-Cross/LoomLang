import PackedSem604
import SieveJoin604
namespace LoomE4.Packed604
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

theorem sieve_sem (N p z:Nat) (hp:2≤p):
    program.value 6 [.nat p,.nat N,.nat (2^N-1),.nat z]=some (.nat (Sieve604.sourceLoop N p z)) := by
  body604 sem_sieve frame_sieve
  rw [Sieve604.sourceLoop]
  by_cases hc:p*p<N
  · simp only [hc,if_true,Nat.reduceEqDiff,Option.bind_some]
    rw [strike_sem N p (by omega)]
    simp only [Option.bind_some,bxor_nat,band_nat]
    change program.value 6 [.nat (p+1),.nat N,.nat (2^N-1),.nat (Sieve604.strike N z (Periodic604.strike p N))]=_
    exact sieve_sem N (p+1) _ (by omega)
  · simp [hc]
termination_by N-p
decreasing_by
  have hm:=Nat.mul_le_mul_left p (show 1≤p by omega)
  rw [Nat.mul_one] at hm
  omega

theorem sourceSieve_bounded (N:Nat):Sieve604.sourceSieve N<2^N := by
  apply Nat.lt_pow_two_of_testBit
  intro k hk
  cases h:Sieve604.sourceSieve N |>.testBit k
  · rfl
  · have hh:=(Sieve604.sourceSieve_prime_bits N k).1 h
    omega

theorem pack_sem (N:Nat):
    program.value 8 [.nat N]=some (.nat (Fold604.fold (Sieve604.sourceSieve N) 1 N)) := by
  body604 sem_pack frame_pack
  by_cases hn:N<2
  · simp [hn,Sieve604.sourceSieve]
    rw [Fold604.fold]
    simp [show ¬1<N by omega]
  · simp only [hn,if_false,Nat.reduceEqDiff,Option.bind_some,sub_nat,shl_nat,one_shl]
    rw [sieve_sem N 2 (2^N-1-3) (by decide)]
    simp only [Option.bind_some]
    rw [fold_sem N 1 _ (by decide)]
    simp [Sieve604.sourceSieve, Sieve604.all,hn]

theorem source_value (N:Nat):
    program.value program.entry [.nat N]=some (.nat (Fold604.fold (Sieve604.sourceSieve N) 1 N)) := by
  change program.value 9 [.nat N]=_
  rw [check_nat,pack_sem]

theorem source_returns (N:Nat):∃ p,Returns program (.nat N) (.nat (Fold604.fold (Sieve604.sourceSieve N) 1 N)) p :=
  returns_of_value (source_value N)

-- This named premise is discharged only by a separate pure SWAR theorem.
def FoldCorrect : Prop := ∀ N z, z<2^N → Fold604.fold z 1 N=Sieve604.bitCount N z

theorem count_value_of_fold (hFold:FoldCorrect) (N:Nat):
    program.value program.entry [.nat N]=some (.nat (Sieve604.primeCount N)) := by
  rw [source_value,hFold N _ (sourceSieve_bounded N),Sieve604.sourceAnswer_correct]

theorem count_running_of_fold (hFold:FoldCorrect) (N:Nat) (σ:Schedule) (k:Pair) (o:Outcome)
    (hr:Runs program σ (.nat N) k o) (v:Value) (hv:o.result=.returned v):
    v=.nat (Sieve604.primeCount N) := by
  have hh:=value_of_run hr hv
  rw [count_value_of_fold hFold] at hh
  exact (Option.some.inj hh).symm

theorem count_returns_of_fold (hFold:FoldCorrect) (N:Nat):
    ∃ p,Returns program (.nat N) (.nat (Sieve604.primeCount N)) p :=
  returns_of_value (count_value_of_fold hFold N)
#print axioms source_value
#print axioms source_returns
#print axioms sourceSieve_bounded
#print axioms count_running_of_fold
#print axioms count_returns_of_fold
end LoomE4.Packed604
