import Kit608
namespace LoomE4.Learner608

-- From input n, start accumulator at 1. Each turn reduces n by one
-- and shifts the accumulator left by one bit.
def start : Expr :=
  .call ⟨"start", "loop"⟩ 1 [
    .loc ⟨"start", "input"⟩ 0,
    .lit ⟨"start", "one"⟩ (.nat 1)]
def done : Expr := .loc ⟨"loop", "finish"⟩ 2
def again : Expr := .call ⟨"loop", "recur"⟩ 1 [
  .prim ⟨"loop", "subtract"⟩ .sub
    (.loc ⟨"loop", "counter"⟩ 1) (.lit ⟨"loop", "one"⟩ (.nat 1)),
  .prim ⟨"loop", "double"⟩ .shl
    (.loc ⟨"loop", "accumulator"⟩ 2) (.lit ⟨"loop", "shift"⟩ (.nat 1))]
def body : Expr :=
  .caseOf ⟨"loop", "branch"⟩
    (.prim ⟨"loop", "compare"⟩ .compare
      (.loc ⟨"loop", "guard_counter"⟩ 0) (.lit ⟨"loop", "zero"⟩ (.nat 0)))
    ⟨"order",3⟩ [(0, .lit ⟨"loop", "impossible"⟩ .none), (1, done), (2, again)] none
def startDef : Def := ⟨"start", 1, .plain start⟩
def loopDef : Def := ⟨"loop", 2, .plain body⟩
def P : Program := ⟨[], [startDef,loopDef], 0⟩

theorem start_eq (n : Nat) : P.value 0 [.nat n] = P.value 1 [.nat n,.nat 1] := by
  rw [value_plain (d:=startDef) (e:=start) (by rfl) (by rfl)]
  unfold start
  reads

theorem loop_eq (n a : Nat) :
    P.value 1 [.nat n,.nat a] =
      if n = 0 then some (.nat a)
      else P.value 1 [.nat (n-1), .nat (a <<< 1)] := by
  rw [value_plain (d:=loopDef) (e:=body) (by rfl) (by rfl)]
  unfold body done again
  reads
  have sub_val : (primEvent .sub (.nat n) (.nat 1)).2 = .nat (n-1) := rfl
  simp [cmp_nat, Nat.not_lt_zero, sub_val, Kit608.shl_nat]

theorem loop_result (n a : Nat) : P.value 1 [.nat n,.nat a] = some (.nat (a * 2^n)) := by
  rw [loop_eq]
  split
  · rename_i h
    simp [h]
  · rename_i h
    rw [loop_result (n-1) (a <<< 1)]
    have hn : n - 1 + 1 = n := by omega
    rw [← hn, Nat.pow_succ]
    simp [Nat.shiftLeft_eq, Nat.mul_assoc, Nat.mul_comm]
termination_by n
decreasing_by omega

theorem value_result (n : Nat) : P.value P.entry [.nat n] = some (.nat (2^n)) := by
  change P.value 0 [.nat n] = _
  rw [start_eq, loop_result]
  simp

theorem returned (n : Nat) {σ k o} (h : Runs P σ (.nat n) k o)
    {v : Value} (ret : o.result = .returned v) : v = .nat (2^n) := by
  have eq := Kit608.with_result h ret
  rw [value_result] at eq
  exact Option.some.inj eq.symm

theorem exists_return (n : Nat) : ∃ p, Returns P (.nat n) (.nat (2^n)) p :=
  returns_of_value (value_result n)

end LoomE4.Learner608
#print axioms LoomE4.Learner608.value_result
#print axioms LoomE4.Learner608.returned
#print axioms LoomE4.Learner608.exists_return
