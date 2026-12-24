import MixedMain657
namespace MixedWitness
open LinearWitness

theorem scale_le_iff (D a b:Rat)(hD:0<D):D*a≤D*b ↔ a≤b := by
 constructor
 · intro h
   apply Rat.not_lt.mp
   intro hlt
   exact (Rat.not_le.mpr (Rat.mul_lt_mul_of_pos_left hlt hD)) h
 · exact fun h=>Rat.mul_le_mul_of_nonneg_left h (Rat.le_of_lt hD)

theorem scale_lt_iff (D a b:Rat)(hD:0<D):D*a<D*b ↔ a<b := by
 constructor
 · intro h
   apply Rat.not_le.mp
   intro hle
   exact (Rat.not_le.mpr h) (Rat.mul_le_mul_of_nonneg_left hle (Rat.le_of_lt hD))
 · exact fun h=>Rat.mul_lt_mul_of_pos_left h hD

theorem scale_eq_iff (D a b:Rat)(hD:0<D):D*a=D*b ↔ a=b := by
 constructor
 · intro h
   apply Rat.le_antisymm
   · exact (scale_le_iff D a b hD).1 (by rw [h];exact Rat.le_refl)
   · exact (scale_le_iff D b a hD).1 (by rw [h];exact Rat.le_refl)
 · intro h;rw [h]

theorem scale_row_iff (t:Nat)(D a b:Rat)(hD:0<D):RowHolds t (D*a) (D*b) ↔ RowHolds t a b := by
 simp only [RowHolds,scale_le_iff _ _ _ hD,scale_lt_iff _ _ _ hD,scale_eq_iff _ _ _ hD]

theorem scaled_mixed_iff (m n:Nat)(tag:Nat→Nat)(A:Nat→Nat→Rat)(b:Nat→Rat)
 (B:Nat→Nat→Int)(c:Nat→Int)(x:Nat→Rat)(D:Rat)(hD:0<D)
 (hA:∀ i,i<m→∀ j,j<n→(B i j:Rat)=D*A i j)(hb:∀ i,i<m→(c i:Rat)=D*b i):
 SolvesInt m n tag B c x ↔ Solves m n tag A b x := by
 have hs:∀ i,i<m→sumN n (fun j=>(B i j:Rat)*x j)=D*sumN n (fun j=>A i j*x j):=by
   intro i hi
   calc
    _=sumN n (fun j=>D*(A i j*x j)):=by
      apply sumR_congr;intro j hj;rw [hA i hi j hj,Rat.mul_assoc]
    _= _ :=sumR_mul_left n _ _
 constructor
 · intro h i hi
   have he:=h i hi
   change RowHolds (tag i) (sumN n (fun j=>(B i j:Rat)*x j)) (c i:Rat) at he
   rw [hs i hi,hb i hi] at he
   exact (scale_row_iff _ _ _ _ hD).1 he
 · intro h i hi
   change RowHolds (tag i) (sumN n (fun j=>(B i j:Rat)*x j)) (c i:Rat)
   rw [hs i hi,hb i hi]
   exact (scale_row_iff _ _ _ _ hD).2 (h i hi)
#print axioms scaled_mixed_iff
end MixedWitness
