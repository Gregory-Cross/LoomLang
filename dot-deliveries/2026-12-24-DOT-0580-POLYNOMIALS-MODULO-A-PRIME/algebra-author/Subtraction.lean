import Shelf.Poly.Algebra
namespace PolyMath

/-- Additive inverse of each residue. Outside the list coefficients remain zero. -/
def negN (p : Nat) (a : List Nat) : List Nat :=
  a.map (fun x=>(p-x%p)%p)

def subN (p : Nat) (a b : List Nat) : List Nat := add a (negN p b)

theorem coeff_neg (p : Nat) (a : List Nat) (i : Nat) :
    coeff (negN p a) i=(p-coeff a i%p)%p := by
  induction a generalizing i with
  | nil=>simp [negN,coeff]
  | cons a as ih=>
    cases i with
    | zero=>rfl
    | succ i=>exact ih i

theorem coeff_sub (p : Nat) (a b : List Nat) (i : Nat) :
    coeff (subN p a b) i=coeff a i+(p-coeff b i%p)%p := by
  rw [subN,coeff_add,coeff_neg]

theorem congruent_neg {p : Nat} {a b : List Nat} (h : Congruent p a b) :
    Congruent p (negN p a) (negN p b) := by
  intro i; rw [coeff_neg,coeff_neg,h i]

theorem congruent_sub {p : Nat} {a b c d : List Nat} (h : Congruent p a c) (k : Congruent p b d) :
    Congruent p (subN p a b) (subN p c d) :=
  congruent_add h (congruent_neg k)

theorem add_zero_exact (a : List Nat) : EqP (add a []) a := by
  intro i; simp [coeff_add,coeff]

theorem add_zero (p : Nat) (a : List Nat) : Congruent p (add a []) a :=
  (add_zero_exact a).mod p

theorem add_comm_exact (a b : List Nat) : EqP (add a b) (add b a) := by
  intro i; simp [coeff_add,Nat.add_comm]

theorem add_assoc_exact (a b c : List Nat) : EqP (add (add a b) c) (add a (add b c)) := by
  intro i; simp [coeff_add,Nat.add_assoc]

theorem add_comm (p : Nat) (a b : List Nat) : Congruent p (add a b) (add b a) := (add_comm_exact a b).mod p

theorem add_assoc (p : Nat) (a b c : List Nat) : Congruent p (add (add a b) c) (add a (add b c)) :=
  (add_assoc_exact a b c).mod p

theorem residue_add_neg {p : Nat} (hp : 0<p) (x : Nat) :
    (x+(p-x%p)%p)%p=0 := by
  have hlt:=Nat.mod_lt x hp
  rw [Nat.add_mod x _,Nat.mod_mod]
  have hsum : x%p+(p-x%p)=p := by omega
  have he := (Nat.add_mod (x%p) (p-x%p) p).symm
  simp only [Nat.mod_mod] at he
  rw [he,hsum,Nat.mod_self]

theorem add_neg {p : Nat} (hp : 0<p) (a : List Nat) :
    Congruent p (add a (negN p a)) [] := by
  intro i; rw [coeff_add,coeff_neg,residue_add_neg hp]; rfl

theorem neg_unique {p : Nat} (hp : 0<p) {a b : List Nat}
    (h : Congruent p (add a b) []) : Congruent p b (negN p a) := by
  intro i
  have h' := congruent_trans h (congruent_symm (add_neg hp a)) i
  rw [coeff_add,coeff_add] at h'
  exact mod_cancel_left hp h'

theorem add_sub_left {p : Nat} (hp : 0<p) (a b : List Nat) :
    Congruent p (subN p (add a b) a) b := by
  intro i
  rw [coeff_sub,coeff_add]
  have he : coeff a i+coeff b i+(p-coeff a i%p)%p =
      (coeff a i+(p-coeff a i%p)%p)+coeff b i := by omega
  rw [he,Nat.add_mod (coeff a i+(p-coeff a i%p)%p) (coeff b i) p,residue_add_neg hp]
  simp

theorem mul_neg {p : Nat} (hp : 0<p) (a b : List Nat) :
    Congruent p (mul a (negN p b)) (negN p (mul a b)) := by
  apply neg_unique hp
  have h1 := (mul_add_right_exact a b (negN p b)).mod p
  apply congruent_trans (congruent_symm h1)
  apply congruent_trans (congruent_mul_right a (add_neg hp b))
  exact mul_zero p a

theorem mul_sub {p : Nat} (hp : 0<p) (a b c : List Nat) :
    Congruent p (mul a (subN p b c)) (subN p (mul a b) (mul a c)) := by
  apply congruent_trans ((mul_add_right_exact a b (negN p c)).mod p)
  exact congruent_add (congruent_refl p (mul a b)) (mul_neg hp a c)

#print axioms congruent_sub
#print axioms add_sub_left
#print axioms mul_sub
end PolyMath
