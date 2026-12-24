import Lean
namespace ShelfPrime
/-- Unmetered mathematical model of the single-subtraction branch. -/
def addMod (a b n : Nat) : Nat := if a+b<n then a+b else a+b-n
theorem addMod_correct {a b n : Nat} (ha:a<n) (hb:b<n) : addMod a b n=(a+b)%n := by
  unfold addMod
  split
  · rename_i h; exact (Nat.mod_eq_of_lt h).symm
  · rename_i h
    rw [Nat.mod_eq_sub_mod (by omega : n≤a+b),Nat.mod_eq_of_lt (by omega : a+b-n<n)]

/-- Quotient form of the doubling/odd-bit recurrences. They do not themselves
assert any relationship to the paid program transition relation. -/
def binaryMul (a k : Nat) : Nat :=
  if _h : k=0 then 0 else
    let rest := binaryMul (2*a) (k/2)
    if k%2=0 then rest else rest + a
termination_by k
decreasing_by omega

theorem binaryMul_correct (a k : Nat) : binaryMul a k = a*k := by
  induction k using Nat.strongRecOn generalizing a with
  | ind k ih =>
    rw [binaryMul]
    split
    · rename_i h; simp [h]
    · rename_i h
      rw [ih (k/2) (by omega)]
      have e : k = 2*(k/2) + k%2 := (Nat.div_add_mod k 2).symm
      split <;> rename_i hmod
      · have e' : k = 2*(k/2) := by omega
        calc
          2*a*(k/2) = a*(2*(k/2)) := by ac_rfl
          _ = a*k := by rw [←e']
      · have e' : k = 2*(k/2)+1 := by omega
        calc
          2*a*(k/2)+a = a*(2*(k/2))+a := by ac_rfl
          _ = a*(2*(k/2)+1) := by rw [Nat.mul_add,Nat.mul_one]
          _ = a*k := by rw [←e']

def binaryPow (g k n : Nat) : Nat :=
  if _h:k=0 then 1%n else
    let rest := binaryPow ((g*g)%n) (k/2) n
    if k%2=0 then rest else (rest*g)%n
termination_by k
decreasing_by omega

theorem binaryPow_correct (g k n : Nat) : binaryPow g k n = g^k%n := by
  induction k using Nat.strongRecOn generalizing g with
  | ind k ih =>
    rw [binaryPow]
    split
    · rename_i h; simp [h]
    · rename_i h
      rw [ih (k/2) (by omega),←Nat.pow_mod,←Nat.pow_two]
      -- The doubled exponent is two times the quotient.
      rw [←Nat.pow_mul]
      have e := Nat.div_add_mod k 2
      split <;> rename_i hmod
      · have e' : 2*(k/2)=k := by omega
        rw [e']
      · have e' : 2*(k/2)+1=k := by omega
        rw [Nat.mod_mul_mod,←Nat.pow_succ,Nat.succ_eq_add_one,e']

def cappedProduct (lim acc q k : Nat) : Nat :=
  if _h:k=0 then acc else
    if acc*q>lim then 0 else cappedProduct lim (acc*q) q (k-1)
termination_by k
decreasing_by omega

theorem cappedProduct_correct (lim acc q k : Nat) (ha:acc≤lim) (hq:0<q) :
    cappedProduct lim acc q k = if acc*q^k≤lim then acc*q^k else 0 := by
  induction k using Nat.strongRecOn generalizing acc with
  | ind k ih =>
    rw [cappedProduct]
    split
    · rename_i h; simp [h,ha]
    · rename_i hn
      have e : k=k-1+1 := by omega
      have he : acc*q^k = (acc*q)*q^(k-1) := by
        calc
          acc*q^k = acc*q^(k-1+1) := congrArg (fun j => acc*q^j) e
          _ = acc*(q^(k-1)*q) := by rw [Nat.pow_succ]
          _ = (acc*q)*q^(k-1) := by ac_rfl

      rw [he]
      split
      · rename_i hh
        have hp : 0<q^(k-1) := Nat.pow_pos hq
        have hle : acc*q≤acc*q*q^(k-1) := by
          calc
            acc*q = (acc*q)*1 := by simp
            _ ≤ (acc*q)*q^(k-1) := Nat.mul_le_mul_left _ (by omega)
        simp [show ¬acc*q*q^(k-1)≤lim by omega]
      · rename_i hh
        exact ih (k-1) (by omega) (acc*q) (by omega)
/-- Exact chunk identities for the actual recursive index doubling. -/
theorem chunkBase (y p : Nat) (_hp : 0<p) (hpy : p≤y) (hlt : y<2*p) :
    y/p=1 ∧ y%p=y-p := by
  have hq : y/p=1 := Nat.div_eq_of_lt_le (by simpa using hpy) (by simpa using hlt)
  refine ⟨hq,?_⟩
  have e := Nat.div_add_mod y p
  rw [hq,Nat.mul_one] at e
  omega

theorem chunkStep (y p : Nat) (hp : 0<p) :
    (y/(2*p) = (y/p)/2) ∧
    ((y%(2*p)<p) ↔ y/p%2=0) ∧
    (if y%(2*p)<p then y%(2*p) else y%(2*p)-p)=y%p := by
  have he : y%(2*p)=y%p+p*(y/p%2) := by rw [Nat.mul_comm 2 p,Nat.mod_mul]
  have hlt := Nat.mod_lt y hp
  refine ⟨?_,?_,?_⟩
  · rw [Nat.div_div_eq_div_mul,Nat.mul_comm]
  · by_cases h : y/p%2=0
    · rw [he,h]; simp [hlt]
    · have h1 : y/p%2=1 := by omega
      rw [he,h1,Nat.mul_one]
      omega
  · by_cases h : y/p%2=0
    · rw [he,h]; simp [hlt]
    · have h1 : y/p%2=1 := by omega
      rw [he,h1,Nat.mul_one]
      simp [show ¬y%p+p<p by omega]

#print axioms chunkBase
#print axioms chunkStep
#print axioms addMod_correct
#print axioms binaryMul_correct
#print axioms binaryPow_correct
#print axioms cappedProduct_correct
end ShelfPrime
