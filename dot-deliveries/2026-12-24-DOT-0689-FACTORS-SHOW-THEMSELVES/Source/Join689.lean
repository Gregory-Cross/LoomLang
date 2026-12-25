import Missing685
import PolyRawFinal685
namespace LoomE4.Poly682.Appearance689
open LoomE4.Poly682.Final LoomE4.Poly682.Main LoomE4.Poly682.Missing LoomE4.Poly682.Subsets LoomE4.Poly682.Valid
open LoomE4.Poly682
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

theorem congr_trans (m:Int)(a b c:Poly685.Poly)(h:Poly685.Cong m a b)
    (h':Poly685.Cong m b c) : Poly685.Cong m a c := by
  intro i
  have hh:=Int.dvd_add (h i) (h' i)
  exact (show a i-b i+(b i-c i)=a i-c i by omega) ▸ hh

theorem congr_sym (m:Int)(a b:Poly685.Poly)(h:Poly685.Cong m a b):
    Poly685.Cong m b a := by
  intro i
  have hh:=Int.dvd_neg.mpr (h i)
  exact (show -(a i-b i)=b i-a i by omega) ▸ hh

theorem congr_reduce (p:Int)(a:Nat)(ha:0<a)(f g:Poly685.Poly)
    (h:Poly685.Cong (p^a) f g) : Poly685.Cong p f g := by
  intro i
  exact Int.dvd_trans (by
    obtain ⟨j,rfl⟩:=Nat.exists_eq_succ_of_ne_zero (by omega:a≠0)
    exact ⟨p^j,by rw [Int.pow_succ,Int.mul_comm]⟩) (h i)

theorem degree_selected (T M d P:Nat)(xs:List (Nat×Nat)) :
    (selected T M d P xs).1=d+(xs.map Prod.fst).sum := by
  induction xs generalizing d P with
  | nil => simp [selected]
  | cons x xs ih => simp [selected,ih]; omega

/-- Explicit bridge for the size of the smaller factor, and exact mathematical
split -> lifted product identity. Separates arithmetic from height and division. -/
def LiftFromValidation : Prop :=
  ∀ n p a Fp Fm:Nat, ∀ gs:List (Nat×Nat), ∀ q r:List Int,
    mainFacts n p a Fp Fm (gs.map fval) →
    validFacts (gs.map fval) n p (sourceM p a) (sourceT n p a)
      (Arithmetic.subCode Fp Fm (sourceT n p a) (sourceM p a) (n+1)) gs 0 0 1 →
    Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r →
    q.length≤r.length →
    ∃ chosen:List (Nat×Nat), Subsets.Choice gs chosen ∧
      (selected (sourceT n p a) (sourceM p a) 0 1 chosen).1=q.length-1 ∧
      0<q.length-1 ∧ 2*(q.length-1)≤n ∧
      Poly685.Cong (sourceM p a) (Poly685.coeffs q)
        (liftPoly (sourceT n p a) (selected (sourceT n p a) (sourceM p a) 0 1 chosen))

/-- The exact prior conditional theorem can be joined as soon as all four premises are proved.
No unproved proposition is introduced as an axiom. Symmetry of factors is explicit. -/
def FactorsCommutative : Prop :=
  ∀ f q r:List Int, Factors f q r → Factors f r q

theorem appearance_join (hcomm:FactorsCommutative) (hlift:LiftFromValidation)
    (hbound:TightBoundClaim) (hcenter:LiftedCandidateBridge) : CheckedAppearanceClaim := by
  intro n p a Fp Fm gs hm hv
  intro q r hf
  have small (q r:List Int) (hf:Factors (fcoeff Fp Fm (sourceT n p a) (n+1)) q r)
      (hsize:q.length≤r.length) : ∃ chosen:List (Nat×Nat), Subsets.Choice gs chosen ∧
      0<(selected (sourceT n p a) (sourceM p a) 0 1 chosen).1 ∧
      2*(selected (sourceT n p a) (sourceM p a) 0 1 chosen).1≤n ∧
      CenterJoin.goodDigits (selected (sourceT n p a) (sourceM p a) 0 1 chosen).2
        (sourceT n p a) (sourceM p a) (sourceH n p a Fp Fm)
        ((selected (sourceT n p a) (sourceM p a) 0 1 chosen).1+1) ∧
      CenterJoin.signedEval (selected (sourceT n p a) (sourceM p a) 0 1 chosen).2
        (sourceT n p a) (sourceM p a) (sourceB n p a Fp Fm)
        ((selected (sourceT n p a) (sourceM p a) 0 1 chosen).1+1) ∣ (sourceN n p a Fp Fm:Int) := by
    obtain ⟨chosen,hc,hd,hpos,hs,hcong⟩:=hlift n p a Fp Fm gs q r hm hv hf hsize
    obtain ⟨hb,hdiv⟩:=hcenter n p a Fp Fm gs chosen q r hm hf hc hd (hbound n p a Fp Fm gs hm q r hf hsize) hcong
    exact ⟨chosen,hc,by omega,by omega,hb,hdiv⟩
  by_cases hsize:q.length≤r.length
  · exact small q r hf hsize
  · exact small r q (hcomm _ _ _ hf) (by omega)
#print axioms congr_trans
#print axioms congr_sym
#print axioms congr_reduce
#print axioms degree_selected
#print axioms appearance_join
end LoomE4.Poly682.Appearance689
