import PolyGuards685
namespace LoomE4.Poly682.Packed
open LoomE4.Poly682.Arithmetic LoomE4.Poly682.Guards
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def pack (T:Nat) : List Nat→Nat
 | [] => 0
 | x::xs => x+T*pack T xs

def lower (P T:Nat) : Nat→List Nat
 | 0 => []
 | k+1 => P%T::lower (P/T) T k

theorem lower_length (P T k:Nat): (lower P T k).length=k := by
 induction k generalizing P with
 | zero => rfl
 | succ k ih => simp [lower,ih]

theorem digitsMeaning (P T M z k:Nat) (h:digitsCode P T M z k=1) :
  (∀ c∈lower P T k,c<M) ∧ pack T (lower P T k++[z])=P := by
 induction k generalizing P with
 | zero =>
   have hz:P=z:=by
     by_cases hp:P=z
     · exact hp
     · simp [digitsCode,hp] at h
   simp [lower,pack,hz]
 | succ k ih =>
   by_cases hx:P%T<M
   · have ht:digitsCode (P/T) T M z k=1:=by simpa [digitsCode,hx] using h
     obtain ⟨hb,hpack⟩:=ih _ ht
     constructor
     · intro c hc
       simp only [lower,List.mem_cons] at hc
       rcases hc with rfl|hh
       · exact hx
       · exact hb _ hh
     · simp [lower,pack,hpack,Nat.mod_add_div]
   · simp [digitsCode,hx] at h

theorem evalMeaning (P T B k:Nat) :
  evaluateCode P T B k=pack B (lower P T k) := by
 induction k generalizing P with
 | zero => rfl
 | succ k ih => simp [evaluateCode,lower,pack,ih]

def subDigits (M:Nat)(xs ys:List Nat):List Nat :=
  List.zipWith (fun a b=>((a%M+M-b%M)%M)) xs ys

theorem subMeaning (x y T M k:Nat) :
  subCode x y T M k=pack T (subDigits M (lower x T k) (lower y T k)) := by
 induction k generalizing x y with
 | zero => rfl
 | succ k ih => simp [subCode,pack,subDigits,lower,ih]

theorem packBelow (T:Nat) (hT:0<T) (xs:List Nat) (h:∀ x∈xs,x<T) :
 pack T xs < T^xs.length := by
 induction xs with
 | nil => simp [pack]
 | cons x xs ih =>
   have hx:=h x (by simp)
   have ht:=ih (fun a ha=>h a (by simp [ha]))
   have hh:=Nat.mul_le_mul_left T (show pack T xs+1≤T^xs.length by omega)
   rw [Nat.mul_add,Nat.mul_one] at hh
   simp only [pack,List.length_cons,Nat.pow_succ]
   rw [Nat.mul_comm (T^xs.length) T]
   omega

theorem packHead (T x P:Nat) (hT:0<T) (hx:x<T) :
 (x+T*P)%T=x ∧ (x+T*P)/T=P := by
 constructor
 · simp [Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt hx]
 · rw [Nat.add_mul_div_left _ _ hT]
   simp [Nat.div_eq_of_lt hx]

theorem lowerPack (T:Nat) (hT:0<T) (xs:List Nat) (h:∀ x∈xs,x<T) :
 lower (pack T xs) T xs.length=xs := by
 induction xs with
 | nil => rfl
 | cons x xs ih =>
   have hx:=h x (by simp)
   have hh:=packHead T x (pack T xs) hT hx
   simp [lower,pack,hh.1,hh.2,ih (fun a ha=>h a (by simp [ha]))]

theorem candidateCovers (p T:Nat)(hp:0<p)(xs:List Nat)(h:∀ x∈xs,x<p) :
  ∃ code:Nat, code<p^xs.length ∧ candidateCode code p T xs.length=pack T (xs++[1]) := by
 refine ⟨pack p xs,packBelow p hp xs h,?_⟩
 induction xs with
 | nil => simp [pack,candidateCode]
 | cons x xs ih =>
   have hx:=h x (by simp)
   have hh:=packHead p x (pack p xs) hp hx
   simp [pack,candidateCode,hh.1,hh.2,ih (fun a ha=>h a (by simp [ha]))]

theorem maxDigBound (x y T a k:Nat) :
  a≤maxDigCode x y T a k ∧
  (∀ c∈lower x T k,c≤maxDigCode x y T a k) ∧
  (∀ c∈lower y T k,c≤maxDigCode x y T a k) := by
 induction k generalizing x y a with
 | zero => simp [maxDigCode,lower]
 | succ k ih =>
   have ht:=ih (x/T) (y/T) (max a (max (x%T) (y%T)))
   simp only [maxDigCode,lower]
   obtain ⟨ha,hx,hy⟩:=ht
   refine ⟨Nat.le_trans (Nat.le_max_left _ _) ha,?_,?_⟩
   · intro c hc
     rcases List.mem_cons.mp hc with rfl|hh
     · exact Nat.le_trans (Nat.le_trans (Nat.le_max_left _ _) (Nat.le_max_right _ _)) ha
     · exact hx _ hh
   · intro c hc
     rcases List.mem_cons.mp hc with rfl|hh
     · exact Nat.le_trans (Nat.le_trans (Nat.le_max_right _ _) (Nat.le_max_right _ _)) ha
     · exact hy _ hh

#print axioms digitsMeaning
#print axioms evalMeaning
#print axioms subMeaning
#print axioms packBelow
#print axioms lowerPack
#print axioms candidateCovers
#print axioms maxDigBound
end LoomE4.Poly682.Packed
