import PackedMain604
import SieveFold604
namespace LoomE4.Packed604

theorem foldCorrect604 : FoldCorrect := Sieve604.SWAR.fold_correct

theorem prime_count_value (N:Nat):
    program.value program.entry [.nat N]=some (.nat (Sieve604.primeCount N)) :=
  count_value_of_fold foldCorrect604 N

theorem prime_count_run (N:Nat) (σ:Schedule) (k:Pair) (o:Outcome)
    (hr:Runs program σ (.nat N) k o) (v:Value) (hv:o.result=.returned v):
    v=.nat (Sieve604.primeCount N) :=
  count_running_of_fold foldCorrect604 N σ k o hr v hv

theorem prime_count_returns (N:Nat):
    ∃ p,Returns program (.nat N) (.nat (Sieve604.primeCount N)) p :=
  count_returns_of_fold foldCorrect604 N

theorem malformed (v:Value) (hn:∀ n,v≠.nat n):
    program.value program.entry [v]=some (.case ⟨"truth",2⟩ 0 (.tuple [])) := by
  change program.value 9 [v]=_
  body604 sem_check frame_check
  cases v with
  | nat n=>exact False.elim (hn n rfl)
  | tuple vs=>rfl
  | case c i p=>rfl
#print axioms foldCorrect604
#print axioms prime_count_value
#print axioms prime_count_run
#print axioms prime_count_returns
#print axioms malformed
end LoomE4.Packed604
