import Init
/- Pure GF(2) rows, no Loom, no evaluator. A row is a natural whose
   low n bits are coefficients and bit n is its augmented right side. -/
namespace RowsMath
def bitNat (b:Bool) : Nat := if b then 1 else 0
def dot : Nat→Nat→Nat→Bool
  | 0,_,_=>false
  | n+1,r,x=>dot n r x ^^ (r.testBit n && x.testBit n)
def parity : Nat→Nat→Bool
  | 0,_=>false
  | n+1,z=>parity n z ^^ z.testBit n
def combine : List Nat→Nat→Nat
  | [],_=>0
  | r::rs,y=>(if y.testBit 0 then r else 0) ^^^ combine rs (y >>> 1)
def Solves (n:Nat) (rs:List Nat) (x:Nat) : Prop :=
  x<2^n ∧ ∀ r∈rs,dot n r x=r.testBit n
def Inconsistent (n:Nat) (rs:List Nat) : Prop := ¬∃ x,Solves n rs x

theorem bitNat_xor (a b:Bool) : bitNat (a ^^ b)=(bitNat a ^^^ bitNat b) := by cases a <;> cases b <;> decide
theorem bitNat_inj {a b:Bool} (h:bitNat a=bitNat b) : a=b := by
  cases a <;> cases b <;> simp [bitNat] at h ⊢
theorem bitNat_low (z:Nat) : bitNat (z.testBit 0)=z&&&1 := by
  by_cases h:z%2=1 <;> simp [bitNat,Nat.testBit_zero,Nat.and_one_is_mod,h] <;> omega
theorem bitNat_rhs (r n:Nat) : bitNat (r.testBit n)=(r>>>n)&&&1 := by
  rw [← bitNat_low,Nat.testBit_shiftRight,Nat.add_zero]

theorem dot_parity (n r x:Nat) : dot n r x=parity n (r&&&x) := by
  induction n with
  | zero=>rfl
  | succ n ih=>simp only [dot,parity,ih,Nat.testBit_and]
theorem xor_bool_assoc (a b c:Bool) : ((a^^b)^^c)=(a^^(b^^c)) := by cases a <;> cases b <;> cases c <;> decide
theorem xor_bool_comm (a b:Bool) : (a^^b)=(b^^a) := by cases a <;> cases b <;> decide
/-- Shift recurrence for the high-first mathematical parity; the checker may read low bits first. -/
theorem parity_low (n z:Nat) : parity (n+1) z=(z.testBit 0 ^^ parity n (z>>>1)) := by
  induction n with
  | zero=>simp [parity]
  | succ n ih=>
    change (parity (n+1) z ^^ z.testBit (n+1)) = (z.testBit 0 ^^ (parity n (z>>>1) ^^ (z>>>1).testBit n))
    rw [ih,Nat.testBit_shiftRight,Nat.add_comm 1 n,xor_bool_assoc]
/-- XOR distributes over a selected coordinate dot product. -/
theorem dot_xor (n a b x:Nat) : dot n (a^^^b) x=(dot n a x ^^ dot n b x) := by
  induction n with
  | zero=>rfl
  | succ n ih=>
    simp only [dot,ih,Nat.testBit_xor]
    cases dot n a x <;> cases dot n b x <;> cases a.testBit n <;> cases b.testBit n <;> cases x.testBit n <;> decide

theorem dot_zero (n x:Nat) : dot n 0 x=false := by
  induction n with
  | zero=>rfl
  | succ n ih=>simp [dot,ih]
theorem dot_powBelow (n k x:Nat) (h:n≤k) : dot n (2^k) x=false := by
  induction n with
  | zero=>rfl
  | succ n ih=>
    simp [dot,ih (by omega),Nat.testBit_two_pow_of_ne (by omega : k≠n)]
theorem combine_agrees (n:Nat) (rs:List Nat) (x y:Nat)
    (h:∀ r∈rs,dot n r x=r.testBit n) :
    dot n (combine rs y) x=(combine rs y).testBit n := by
  induction rs generalizing y with
  | nil=>simp [combine,dot_zero]
  | cons r rs ih=>
    have hr:=h r (by simp)
    have ht:∀ r'∈rs,dot n r' x=r'.testBit n:=fun r' hm=>h r' (by simp [hm])
    have hk:=ih (y>>>1) ht
    simp only [combine]
    by_cases hb:y.testBit 0=true
    · simp [hb,dot_xor,hr,hk,Nat.testBit_xor]
    · have hbf:y.testBit 0=false:=by cases hs:y.testBit 0 <;> simp_all
      simp [hbf,hk]
/-- One row-selection contradiction excludes every solution, not just tested x. -/
theorem contradiction_sound (n:Nat) (rs:List Nat) (y:Nat)
    (h:combine rs y=2^n) : Inconsistent n rs := by
  rintro ⟨x,hx,he⟩
  have hh:=combine_agrees n rs x y he
  rw [h,dot_powBelow n n x (Nat.le_refl _),Nat.testBit_two_pow_self] at hh
  contradiction

theorem parity_acc_step (n z:Nat) (p:Bool) :
    bitNat (p ^^ parity (n+1) z) =
      bitNat ((p ^^ z.testBit 0) ^^ parity n (z>>>1)) := by
  rw [parity_low, xor_bool_assoc]
theorem combine_step (r:Nat) (rs:List Nat) (y a:Nat) :
    (a^^^combine (r::rs) y) = ((a^^^(if y.testBit 0 then r else 0))^^^combine rs (y>>>1)) := by
  rw [combine,Nat.xor_assoc]
#print axioms parity_acc_step
#print axioms combine_step
#print axioms dot_parity
#print axioms parity_low
#print axioms dot_xor
#print axioms contradiction_sound
end RowsMath
