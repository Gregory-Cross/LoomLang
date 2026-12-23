import Checker
open Card465

-- These are executable controls, not substitutes for a general proof.
#eval checkPrime [] 0
#eval checkPrime [] 1
#eval checkPrime [] 2
#eval checkPrime [] 3
#eval checkPrime [⟨3,1,2⟩] 3
#eval checkPrime [⟨5,2,2⟩] 5
#eval checkPrime [⟨9,4,8⟩] 9
#eval checkPrime [⟨561,280,2⟩] 561
-- Wrong composite interior 4 in a certificate claiming prime 13.
#eval checkPrime [⟨4,1,3⟩,⟨13,3,2⟩] 13
#eval primeStep 15 ⟨31,2,3⟩
#eval checkPrime [⟨15,7,14⟩,⟨31,2,3⟩] 31
#eval checkPrime [⟨3,1,2⟩,⟨7,2,3⟩] 7
#eval weakLoop [⟨15,7,14⟩] 2 15
#eval checkPrime [⟨15,7,14⟩] 15

-- Factorisation accepts a repeated prime, rejects wrong product, rejects
-- wrong inner proof, and does not claim arbitrary factor generation.
#eval checkFactor 4 2 2 [] []
#eval checkFactor 21 3 7 [⟨3,1,2⟩] [⟨3,1,2⟩,⟨7,2,3⟩]
#eval checkFactor 22 3 7 [⟨3,1,2⟩] [⟨3,1,2⟩,⟨7,2,3⟩]
#eval checkFactor 21 3 7 [⟨3,1,1⟩] [⟨3,1,2⟩,⟨7,2,3⟩]

-- Second plant: factor product equality reversed, everything else unchanged.
def wrongFactor (target p q : Nat) (ps qs : List Row) : Bool :=
  if p*q ≠ target then
    if checkPrime ps p then checkPrime qs q else false
  else false
#eval checkFactor 5 2 2 [] []
#eval wrongFactor 5 2 2 [] []

-- Supplemental Fermat proof: same standard library, independent of soundness.
namespace Card465Fermat
def Prime (n : Nat) : Prop := 1<n ∧ ∀ d : Nat, d∣n → d=1 ∨ d=n

theorem mul_congr {a b c d m : Nat} (h1 : a%m=b%m) (h2 : c%m=d%m) :
    (a*c)%m=(b*d)%m := by
  calc
    (a*c)%m = (a%m*(c%m))%m := Nat.mul_mod _ _ _
    _ = (b%m*(d%m))%m := by rw [h1,h2]
    _ = (b*d)%m := (Nat.mul_mod _ _ _).symm

-- Supplement: Fermat from a permutation of nonzero residues (not used by soundness).
theorem prime_coprime (p x : Nat) (hp : Prime p) (hx : 0<x) (hxp : x<p) :
    Nat.Coprime p x := by
  have h := hp.2 (p.gcd x) (Nat.gcd_dvd_left p x)
  rcases h with h|h
  · exact h
  · have hd : p∣x := h ▸ Nat.gcd_dvd_right p x
    have hle := Nat.le_of_dvd hx hd
    omega

theorem cancel_mod (a x y p : Nat) (ha : Nat.Coprime p a)
    (h : (a*x)%p = (a*y)%p) : x%p=y%p := by
  by_cases hxy : x≤y
  · have hd : p∣(a*y-a*x) := Nat.dvd_of_mod_eq_zero (Nat.sub_mod_eq_zero_of_mod_eq h.symm)
    rw [← Nat.mul_sub_left_distrib] at hd
    have hd' : p∣y-x := ha.dvd_of_dvd_mul_left hd
    have ha' : x+(y-x)=y := by omega
    calc
      x%p = (x+(y-x))%p := by rw [Nat.add_mod,Nat.mod_eq_zero_of_dvd hd',Nat.add_zero,Nat.mod_mod]
      _ = y%p := by rw [ha']
  · have hd : p∣(a*x-a*y) := Nat.dvd_of_mod_eq_zero (Nat.sub_mod_eq_zero_of_mod_eq h)
    rw [← Nat.mul_sub_left_distrib] at hd
    have hd' : p∣x-y := ha.dvd_of_dvd_mul_left hd
    have ha' : y+(x-y)=x := by omega
    calc
      x%p = (y+(x-y))%p := by rw [ha']
      _ = y%p := by rw [Nat.add_mod,Nat.mod_eq_zero_of_dvd hd',Nat.add_zero,Nat.mod_mod]

def product : List Nat → Nat
  | [] => 1
  | x::xs => x*product xs

theorem product_perm (xs ys : List Nat) (h : xs.Perm ys) : product xs=product ys := by
  induction h with
  | nil => rfl
  | cons a h ih => simp [product,ih]
  | swap a b l => simp [product,Nat.mul_left_comm]
  | trans h1 h2 ih1 ih2 => exact ih1.trans ih2

theorem map_residue_product (a p : Nat) (xs : List Nat) :
    product (xs.map (fun x => a*x%p))%p=(a^xs.length * product xs)%p := by
  induction xs with
  | nil => simp [product]
  | cons x xs ih =>
    simp only [List.map_cons,product,List.length_cons,Nat.pow_succ]
    calc
      ((a*x%p)*product (List.map (fun x => a*x%p) xs))%p =
        ((a*x)*(a^xs.length * product xs))%p :=
          mul_congr (Nat.mod_mod _ _) ih
      _ = (a^xs.length * a * (x*product xs))%p := by
        congr 1
        ac_rfl

theorem product_coprime (p : Nat) (xs : List Nat)
    (h : ∀ x∈xs, Nat.Coprime p x) : Nat.Coprime p (product xs) := by
  induction xs with
  | nil => simp [product]
  | cons x xs ih =>
    exact (h x (List.mem_cons_self ..)).mul_right
      (ih fun y hy => h y (List.mem_cons_of_mem _ hy))

theorem fermat (p a : Nat) (hp : Prime p) (ha : 0<a) (hap : a<p) :
    a^(p-1)%p=1 := by
  let R := List.range' 1 (p-1)
  let L := R.map (fun x => a*x%p)
  have hp1 := hp.1
  have hac := prime_coprime p a hp ha hap
  have hrange : ∀ x, x∈R ↔ 0<x ∧ x<p := by
    intro x
    simp [R,List.mem_range'_1]
    omega
  have hrn : R.Nodup := List.nodup_range' 1 (by decide : 0 < 1)
  have hln : L.Nodup := by
    unfold L List.Nodup
    rw [List.pairwise_iff_getElem]
    intro i j hi hj hij
    simp only [List.length_map] at hi hj
    simp only [List.getElem_map]
    have hri := (hrange _).1 (List.getElem_mem hi)
    have hrj := (hrange _).1 (List.getElem_mem hj)
    intro h
    have heq := cancel_mod a R[i] R[j] p hac h
    rw [Nat.mod_eq_of_lt hri.2,Nat.mod_eq_of_lt hrj.2] at heq
    have hh := hrn.eq_of_getElem_eq hi hj heq
    omega
  have hsub : L ⊆ R := by
    intro x hx
    obtain ⟨u,hu,he⟩ := List.mem_map.mp hx
    have hu' := (hrange _).1 hu
    rw [←he,hrange]
    refine ⟨?_,Nat.mod_lt _ (by omega)⟩
    by_cases hz : a*u%p=0
    · have hd := Nat.dvd_of_mod_eq_zero hz
      have hdu := hac.dvd_of_dvd_mul_left hd
      have hh := Nat.le_of_dvd hu'.1 hdu
      omega
    · omega
  have hlength : L.length=R.length := List.length_map _
  have hsup : R ⊆ L := by
    intro x hx
    classical
    by_cases h : x∈L
    · exact h
    · have hn : (x::L).Nodup := List.nodup_cons.mpr ⟨h,hln⟩
      have hs : x::L ⊆ R := by
        intro y hy
        rcases List.mem_cons.mp hy with hy|hy
        · simpa [hy] using hx
        · exact hsub hy
      have hle := List.Nodup.length_le_of_subset hn hs
      simp at hle
      omega
  have hperm : L.Perm R := (List.perm_ext_iff_of_nodup hln hrn).mpr (fun x => ⟨fun hx => hsub hx, fun hx => hsup hx⟩)
  have hprod : product L=product R := product_perm L R hperm
  have hmod := map_residue_product a p R
  change product L%p=(a^R.length*product R)%p at hmod
  rw [hprod] at hmod
  have hc : Nat.Coprime p (product R) := product_coprime p R fun x hx =>
    prime_coprime p x hp ((hrange x).1 hx).1 ((hrange x).1 hx).2
  have h' : (product R * 1)%p = (product R * a^R.length)%p := by
    simpa [Nat.mul_comm] using hmod
  have hcancel := cancel_mod (product R) 1 (a^R.length) p hc h'
  rw [Nat.mod_eq_of_lt hp1] at hcancel
  have hrlen : R.length=p-1 := by simp [R]
  rw [hrlen] at hcancel
  exact hcancel.symm

#print axioms fermat
end Card465Fermat
