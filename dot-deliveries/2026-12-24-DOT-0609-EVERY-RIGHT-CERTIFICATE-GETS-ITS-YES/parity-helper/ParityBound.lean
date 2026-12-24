import Shelf4.Rows.ParityCost
namespace LoomE4.ShelfRows.Price
open LoomE4
set_option maxHeartbeats 10000000
set_option linter.unusedSimpArgs false
/-- Uniform pair bound per reached parity iteration (including guard, continuation call
    if taking the fold, or final AND otherwise). This is a conditional tariff lemma. -/
def Uniform (n : Nat) (P : Pair) : Prop :=
 (∀ s v, 0<s → s<n → v<2^n → guardPrice n s + stepPrice s v ≤ P) ∧
 (∀ s v, 0<s → n≤s → s≤2*n+1 → v<2^n → guardPrice n s + endPrice v ≤ P)
def scale (k:Nat)(P:Pair):Pair := ⟨k*P.W,k*P.C⟩
theorem parityPrice_bound (n s v k:Nat)(P:Pair)(hs:0<s)(hsl:s≤2*n+1)
 (hv:v<2^n)(hk:n≤s*2^k)(hu:Uniform n P) :
 parityPrice n s v ≤ scale (k+1) P := by
 induction k generalizing s v with
 | zero=>
   have hn:n≤s:=by simpa using hk
   rw [parityPrice]
   split
   · omega
   · simpa [scale] using hu.2 s v hs hn hsl hv
 | succ k ih=>
   rw [parityPrice]
   by_cases h:s<n
   · simp only [hs,h,true_and,dite_eq_left]
     have hv' : v^^^(v>>>s)<2^n :=
       Nat.xor_lt_two_pow hv (Nat.lt_of_le_of_lt (Nat.shiftRight_le v s) hv)
     have hk' : n≤(s+s)*2^k := by
       have hh:(s+s)*2^k=s*2^(k+1):=by rw [Nat.pow_succ,Nat.add_mul,← Nat.mul_assoc];omega
       rwa [hh]
     have hi:=ih (s+s) (v^^^(v>>>s)) (by omega) (by omega) hv' hk'
     have hp:=hu.1 s v hs h hv
     constructor
     · have ha:=hp.1;have hb:=hi.1
       simp only [Pair.add_W,scale,Nat.add_mul,Nat.one_mul] at ha hb ⊢
       omega
     · have ha:=hp.2;have hb:=hi.2
       simp only [Pair.add_C,scale,Nat.add_mul,Nat.one_mul] at ha hb ⊢
       omega
   · split
     · omega
     have hp:=hu.2 s v hs (by omega) hsl hv
     constructor
     · have ha:=hp.1
       simp only [scale,Nat.add_mul,Nat.one_mul] at ha ⊢
       omega
     · have ha:=hp.2
       simp only [scale,Nat.add_mul,Nat.one_mul] at ha ⊢
       omega
#print axioms parityPrice_bound
end LoomE4.ShelfRows.Price
