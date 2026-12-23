import Unified
namespace LoomE4.NewPrograms
open LoomE3

/-- Mathematical loop for repeated modular multiplication; totalised at m=0. -/
def powMod (a m : Nat) : Nat → Nat
  | 0 => 1 % m
  | n+1 => (powMod a m n * a) % m

theorem powMod_correct (a m n : Nat) : powMod a m n = a^n % m := by
  induction n with
  | zero => rfl
  | succ n ih => rw [powMod,ih,Nat.pow_succ,Nat.mul_mod]; simp [Nat.mul_mod]

/-- Euclid by divmod (using the remainder), total for every pair. -/
def gcdDiv (a b : Nat) : Nat :=
  if h : b = 0 then a else gcdDiv b (a%b)
termination_by b
decreasing_by exact Nat.mod_lt _ (by omega)

theorem gcdDiv_correct (a b : Nat) : gcdDiv a b = Nat.gcd a b := by
  rw [gcdDiv]
  split
  · rename_i h; subst b; simp
  · rename_i h
    rw [gcdDiv_correct b (a%b), Nat.gcd_comm b (a%b), ← Nat.gcd_rec b a, Nat.gcd_comm b a]
termination_by b
decreasing_by exact Nat.mod_lt _ (by omega)

/-- Exact funded primitive quote, because the chosen ops never use symbolic shl refusal. -/
def primitiveWork (pol : Policy) (op : LoomE4.Op) (a b : Nat) : Nat :=
  ((quote pol op (header (.nat a)) (header (.nat b)) 0).map Price.work).getD 0

def primitiveConstruction (op : LoomE4.Op) (a b : Nat) : Nat :=
  if op = .divmod && b=0 then 3 else consCharge (answer op a b)

/-- Recurrence accounts for the primitive work of the mathematical loop only,
not the surrounding Loom reads, calls, branch tests or tuple extraction. -/
def powWork (pol : Policy) (a m : Nat) : Nat → Nat
  | 0 => primitiveWork pol .divmod 1 m
  | n+1 => powWork pol a m n +
      primitiveWork pol .mul (powMod a m n) a +
      primitiveWork pol .divmod (powMod a m n * a) m

def gcdWork (pol : Policy) (a b : Nat) : Nat :=
  if h : b=0 then 0 else primitiveWork pol .divmod a b + gcdWork pol b (a%b)
termination_by b
decreasing_by exact Nat.mod_lt _ (by omega)

#print axioms powMod_correct
#print axioms gcdDiv_correct
end LoomE4.NewPrograms
