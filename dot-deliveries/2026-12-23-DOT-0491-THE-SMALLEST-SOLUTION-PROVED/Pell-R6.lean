import Std
namespace Pell
def norm (d p q : Int) := p*p-d*q*q
def det (p q r s : Int) := p*s-r*q
theorem detStep (a p q r s : Int) :
  det (a*p+r) (a*q+s) p q = -det p q r s := by
  unfold det
  grind
theorem normMul (d a b c e : Int) :
  norm d (a*c+d*b*e) (a*e+b*c) = norm d a b * norm d c e := by
  unfold norm
  grind
theorem divisorAdvance (d m z a t : Int) (h : d-m*m=z*t) :
  d-(z*a-m)*(z*a-m) = z*(t-z*a*a+2*a*m) := by
  grind
theorem floorAdvance (m z a : Int) :
  z*a-(z*a-m)=m := by omega
theorem basisReconstruction (x y p q r s : Int) (h : det p q r s=1) :
  (x*s-y*r)*p+(p*y-q*x)*r=x ∧
  (x*s-y*r)*q+(p*y-q*x)*s=y := by
  unfold det at h
  constructor <;> grind
theorem basisReconstructionNeg (x y p q r s : Int) (h : det p q r s= -1) :
  -(x*s-y*r)*p-(p*y-q*x)*r=x ∧
  -(x*s-y*r)*q-(p*y-q*x)*s=y := by
  unfold det at h
  constructor <;> grind
theorem oppositeCoeffs (A B q Q y : Int) (hq : 0<q) (hQ : q<Q)
    (hy : 0<y) (hyQ : y<Q) (h : y=A*q+B*Q) (hb : B≠0) :
    (A>0 ∧ B<0) ∨ (A<0 ∧ B>0) := by
  by_cases hbp : B>0
  · have hb1 : B≥1 := by omega
    by_cases ha : A≥0
    · have h1 : A*q≥0 := Int.mul_nonneg ha (by omega)
      have h2 : (B-1)*Q≥0 := Int.mul_nonneg (by omega) (by omega)
      exfalso
      grind
    · omega
  · have hbn : B≤ -1 := by omega
    by_cases ha : A≤0
    · have h1 : A*q≤0 := Int.mul_nonpos_of_nonpos_of_nonneg ha (by omega)
      have h2 : B*Q≤0 := Int.mul_nonpos_of_nonpos_of_nonneg (by omega) (by omega)
      omega
    · omega
theorem scalarPell (d x y A p q : Int)
  (hx : x=A*p) (hy : y=A*q) (hn : norm d x y=1) :
  A=1 ∨ A= -1 := by
  have h : A*A*norm d p q=1 := by
    unfold norm at hn ⊢
    grind
  by_cases hn' : A=1 ∨ A= -1
  · exact hn'
  · exfalso
    have ha : A=0 ∨ A≥2 ∨ A≤ -2 := by omega
    rcases ha with ha | ha | ha
    · simp [ha] at h
    · have hb : 0≤(A-2)*(A+2) := Int.mul_nonneg (by omega) (by omega)
      have hs : A*A≥4 := by grind
      by_cases hc : norm d p q ≤ 0
      · have hd : A*A*norm d p q ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos (by omega) hc
        omega
      · have hd : 0≤A*A*(norm d p q-1) := Int.mul_nonneg (by omega) (by omega)
        grind
    · have hb : 0≤(-A-2)*(-A+2) := Int.mul_nonneg (by omega) (by omega)
      have hs : A*A≥4 := by grind
      by_cases hc : norm d p q ≤ 0
      · have hd : A*A*norm d p q ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos (by omega) hc
        omega
      · have hd : 0≤A*A*(norm d p q-1) := Int.mul_nonneg (by omega) (by omega)
        grind
theorem floorNext (d a0 m z a t : Int)
    (ha0 : 1≤a0) (hl : a0*a0<d) (hu : d<(a0+1)*(a0+1))
    (hm : 0≤m ∧ m≤a0) (hz : 0<z) (ha : 1≤a)
    (hf : a*z≤a0+m ∧ a0+m<(a+1)*z)
    (ht : d-m*m=z*t) :
    let M := z*a-m
    let Z := t-z*a*a+2*a*m
    0≤M ∧ M≤a0 ∧ 0<Z ∧ Z≤a0+M ∧ d-M*M=z*Z := by
  let M := z*a-m
  let Z := t-z*a*a+2*a*m
  change 0≤M ∧ M≤a0 ∧ 0<Z ∧ Z≤a0+M ∧ d-M*M=z*Z
  have hMhigh : M≤a0 := by grind
  have hfloor : a0<M+z := by grind
  have hMlow : 0≤M := by
    by_cases hzm : z≤m
    · omega
    · have h : 0≤z*(a-1) := Int.mul_nonneg (by omega) (by omega)
      grind
  have he : d-M*M=z*Z := divisorAdvance d m z a t ht
  have hm2 : 0≤(a0-M)*(a0+M) := Int.mul_nonneg (by omega) (by omega)
  have hd : 0<d-M*M := by grind
  have hZpos : 0<Z := by
    by_cases h : Z≤0
    · have hh : z*Z≤0 := Int.mul_nonpos_of_nonneg_of_nonpos (by omega) h
      omega
    · omega
  have hZhi : Z≤a0+M := by
    by_cases h : Z≤a0+M
    · exact h
    · have h1 : 0≤(z-(a0+1-M))*(a0+1+M) :=
        Int.mul_nonneg (by omega) (by omega)
      have h2 : 0≤z*(Z-(a0+1+M)) := Int.mul_nonneg (by omega) (by omega)
      grind
  exact ⟨hMlow,hMhigh,hZpos,hZhi,he⟩

theorem tailInit (d a0 : Int) :
    a0*a0-d*1= -(d-a0*a0)*1 ∧ a0-a0*1=(d-a0*a0)*0 := by grind

theorem tailStep (d m z a M Z p q r s : Int)
    (hz0 : z≠0) (hm : M=z*a-m) (hz : d-M*M=z*Z)
    (h1 : m*p-d*q= -z*r) (h2 : p-m*q=z*s) :
    M*(a*p+r)-d*(a*q+s)= -Z*p ∧
    (a*p+r)-M*(a*q+s)=Z*q := by
  have hp : z*(a*p+r)=M*p+d*q := by grind
  have hq : z*(a*q+s)=M*q+p := by grind
  have hp' : z*(M*(a*p+r)-d*(a*q+s)) = z*(-Z*p) := by grind
  have hq' : z*((a*p+r)-M*(a*q+s))=z*(Z*q) := by grind
  exact ⟨Int.eq_of_mul_eq_mul_left hz0 hp' ,Int.eq_of_mul_eq_mul_left hz0 hq'⟩
theorem quotientFloor (n z : Int) (hz : 0<z) (hn : z≤n) :
    1≤n/z ∧ (n/z)*z≤n ∧ n<((n/z)+1)*z := by
  have he := Int.ediv_mul_add_emod n z
  have hr := Int.emod_nonneg n (by omega : z≠0)
  have ht := Int.emod_lt_of_pos n z hz
  have h1 : 1≤n/z := (Int.le_ediv_iff_mul_le hz).2 (by simpa using hn)
  exact ⟨h1, by omega, by grind⟩
#print axioms quotientFloor
#print axioms tailInit
#print axioms tailStep
#print axioms floorNext
#print axioms detStep
#print axioms normMul
#print axioms divisorAdvance
#print axioms basisReconstruction
#print axioms basisReconstructionNeg
#print axioms oppositeCoeffs
#print axioms scalarPell
end Pell
