import Shelf.Poly.Subtraction
namespace PolyMath

def reduceCoeffs (p : Nat) (a : List Nat) := a.map (fun x=>x%p)

theorem coeff_reduce (p : Nat) (a : List Nat) (i : Nat) :
    coeff (reduceCoeffs p a) i=coeff a i%p := by
  induction a generalizing i with
  | nil=>simp [reduceCoeffs,coeff]
  | cons x xs ih=>
    cases i with
    | zero=>rfl
    | succ i=>exact ih i

theorem reduce_congr (p : Nat) (a : List Nat) : Congruent p a (reduceCoeffs p a) := by
  intro i; rw [coeff_reduce,Nat.mod_mod]

theorem reduce_reduced {p : Nat} (hp : 0<p) (a : List Nat) : Reduced p (reduceCoeffs p a) := by
  intro x hx
  obtain ⟨y,hy,he⟩:=List.mem_map.mp hx
  rw [←he]
  exact Nat.mod_lt _ hp

theorem degree_lt_length {p : Nat} {a : List Nat} {n : Nat} (h : Degree p a n) : n<a.length := by
  by_cases hn:n<a.length
  · exact hn
  · exfalso; apply h.1
    rw [coeff_ge_length (by omega),Nat.zero_mod]

theorem division_lists {p : Nat} (hp : PrimeInverse.Prime p) (f b : List Nat)
    {n : Nat} (hb : Degree p b n) :
    ∃ q r : List Nat, Congruent p f (add (mul b q) r) ∧
      (Congruent p r [] ∨ ∃ k, Degree p r k ∧ k<n) := by
  have hp0:0<p:=by have := hp.1; omega
  obtain ⟨u,hu,hu1,hm,hd⟩ := normalize_lead hp hb
  have htop : coeff (scale u b) n%p=1 := by rw [coeff_scale,hu1]
  obtain ⟨d,hdlen,hdr,heq⟩:=monic_repr hp.1 hd htop
  let f' := reduceCoeffs p f
  have hf' : Reduced p f' := reduce_reduced hp0 f
  have hfc : Congruent p f f' := reduce_congr p f
  obtain ⟨q,r,hqr,hr⟩ : ∃ q r : List Nat, Congruent p f' (add (mul q (d++[1])) r) ∧
      (Congruent p r [] ∨ ∃ k, Degree p r k ∧ k<n) := by
    by_cases hdn:d=[]
    · refine ⟨f',[],?_,Or.inl (congruent_refl p [])⟩
      simp only [hdn,List.nil_append]
      exact congruent_trans (congruent_symm (mul_one p f')) (congruent_symm (add_zero p _))
    · obtain ⟨q,hq⟩:=horner_decomp hp0 d f' hdn hf'
      let r := remN p d f'
      refine ⟨q,r,hq,?_⟩
      classical
      by_cases hr:Congruent p r []
      · exact Or.inl hr
      · obtain ⟨k,hk⟩:=degree_exists r hr
        have hkl := degree_lt_length hk
        change k<(remN p d f').length at hkl
        rw [rem_length,hdlen] at hkl
        exact Or.inr ⟨k,hk,hkl⟩
  refine ⟨scale u q,r,congruent_trans hfc (congruent_trans hqr ?_),hr⟩
  apply congruent_add _ (congruent_refl p r)
  apply congruent_trans (congruent_mul_right q (congruent_symm heq))
  apply congruent_trans ((mul_scale_right_exact u q b).mod p)
  apply congruent_trans (congruent_scale (x:=u) (mul_comm p q b))
  exact congruent_symm ((mul_scale_right_exact u b q).mod p)

#print axioms division_lists
end PolyMath
