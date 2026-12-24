import Init
namespace Polynomial654

-- Finite list of factor degrees retains multiplicity. This is a mathematical
-- specification of the degree-set check, not a proof about the source reader.
def sums : List Nat → List Nat
 | [] => [0]
 | d::ds => let s:=sums ds; s ++ s.map (d+·)

inductive SelectSum : List Nat → Nat → Prop where
 | nil : SelectSum [] 0
 | skip (h:SelectSum ds k) : SelectSum (d::ds) k
 | take (h:SelectSum ds k) : SelectSum (d::ds) (d+k)

theorem sums_complete (ds:List Nat)(k:Nat) : k∈sums ds ↔ SelectSum ds k := by
  induction ds generalizing k with
  | nil =>
    simp [sums]
    constructor
    · rintro rfl; exact .nil
    · intro h;cases h;rfl
  | cons d ds ih =>
    simp only [sums,List.mem_append,List.mem_map]
    constructor
    · rintro (h|⟨j,hj,rfl⟩)
      · exact .skip ((ih k).mp h)
      · exact .take ((ih j).mp hj)
    · intro h
      cases h with
      | skip h=>exact Or.inl ((ih k).mpr h)
      | take h=>exact Or.inr ⟨_,(ih _).mpr h,rfl⟩

def mask : List Nat → Nat
 | []=>1
 | d::ds=>let m:=mask ds; m ||| (m <<< d)

theorem mask_exact (ds:List Nat)(k:Nat) : (mask ds).testBit k=true ↔ SelectSum ds k := by
  induction ds generalizing k with
  | nil =>
    cases k with
    | zero=>constructor <;> intro _; exact .nil; rfl
    | succ k=>
      constructor
      · simp [mask,Nat.testBit_one_eq_true_iff_self_eq_zero]
      · intro h;cases h
  | cons d ds ih=>
    simp only [mask,Nat.testBit_or,Nat.testBit_shiftLeft,Bool.or_eq_true,Bool.and_eq_true]
    constructor
    · rintro (h|⟨hd,h⟩)
      · exact .skip ((ih k).mp h)
      · have hdk:d≤k:=of_decide_eq_true hd
        have he:d+(k-d)=k:=by omega
        rw [←he]
        exact .take ((ih (k-d)).mp h)
    · intro h
      cases h with
      | skip h=>exact .inl ((ih k).mpr h)
      | take h=>
        exact .inr ⟨by simp,by simpa using (ih _).mpr h⟩

#print axioms mask_exact

def possible (n:Nat)(ds:List Nat) : List Nat :=
 (sums ds).filter fun k=> 0<k && k≤n/2

theorem possible_exact (n k:Nat)(ds:List Nat) :
    k∈possible n ds ↔ 0<k ∧ k≤n/2 ∧ SelectSum ds k := by
  simp [possible,sums_complete,and_assoc,and_comm,and_left_comm]

def common (n:Nat)(rows:List (List Nat)) : List Nat :=
 (List.range (n/2+1)).filter fun k=> 0<k && rows.all (fun ds=>(sums ds).contains k)
theorem common_exact (n k:Nat)(rows:List (List Nat)) :
    k∈common n rows ↔ 0<k ∧ k≤n/2 ∧ ∀ ds∈rows, SelectSum ds k := by
  simp [common,List.mem_range,sums_complete,Nat.lt_succ_iff,and_assoc,and_comm,and_left_comm]

-- Algebraic input: a nontrivial integer factorization of a monic polynomial
-- of degree n has a smaller positive factor degree k≤n/2, realized as an
-- irreducible-factor submultiset degree in every complete field row.
-- That reduction/Gauss/UFD theorem is a paper premise, not hidden as an axiom.
theorem exclusions_sound (n:Nat)(rows:List (List Nat))(h:common n rows=[])
    (factor_degree : ∃ k, 0<k ∧ k≤n/2 ∧ ∀ ds∈rows,SelectSum ds k) : False := by
  obtain ⟨k,hk,hhi,hsub⟩:=factor_degree
  have m: k∈common n rows := (common_exact n k rows).mpr ⟨hk,hhi,hsub⟩
  simp [h] at m

theorem two_rows_exclude : common 4 [[1,3],[2,2]]=[] := by decide
theorem biquadratic_rows_leave : 2∈common 4 [[1,1,1,1],[2,2]] := by decide

-- Convolution prefix arithmetic. sumThrough f n is the sum at indices <n.
def sumThrough (f:Nat→Nat) : Nat→Nat
 | 0=>0
 | n+1=>sumThrough f n+f n
theorem sum_zero (f:Nat→Nat)(n:Nat)(h:∀ i,i<n→f i=0) : sumThrough f n=0 := by
  induction n with
  | zero=>rfl
  | succ n ih=>
    have a:sumThrough f n=0:=ih (fun i hi=>h i (Nat.lt.step hi))
    simp [sumThrough,a,h n (Nat.lt_succ_self n)]
theorem sum_one (f:Nat→Nat)(n r:Nat)(hr:r<n)(h:∀ i,i<n→i≠r→f i=0) :
    sumThrough f n=f r := by
  induction n with
  | zero=>omega
  | succ n ih=>
    by_cases he:r=n
    · subst r
      have hz:sumThrough f n=0:=sum_zero f n (fun i hi=>h i (Nat.lt.step hi) (by omega))
      simp [sumThrough,hz]
    · have hn:r<n:=by omega
      have ih' := ih hn (fun i hi hi' => h i (Nat.lt.step hi) hi')
      have hlast : f n=0:= h n (Nat.lt_succ_self n) (by omega)
      simp [sumThrough,ih',hlast]
def coeff (a b:Nat→Nat)(k:Nat):Nat :=
  sumThrough (fun i=>a i*b (k-i)) (k+1)

theorem first_coeff (a b:Nat→Nat)(r s:Nat)
    (ha:∀ i,i<r→a i=0)(hb:∀ i,i<s→b i=0) :
    coeff a b (r+s)=a r*b s := by
  unfold coeff
  have h : ∀ i,i<r+s+1→i≠r→a i*b (r+s-i)=0 := by
    intro i hi hne
    by_cases hlt:i<r
    · simp [ha i hlt]
    · have hsub:r+s-i<s:=by omega
      simp [hb _ hsub]
  rw [sum_one _ _ r (by omega) h]
  simp

-- The finite-field integral-domain assumption appears only as a nonzero
-- product premise at the two first nonzero residues; the prefix proof is
-- independent of the representation of F_p.
theorem monomial_factor_constants (a b:Nat→Nat)(p r s da db:Nat)
    (ha:∀ i,i<r→a i=0)(hb:∀ i,i<s→b i=0)
    (hra:r≤da)(hsb:s≤db)(hda:0<da)(hdb:0<db)
    (nonzero:(a r*b s)%p≠0)
    (product_monomial:∀ k,k<da+db→coeff a b k % p=0) :
    a 0=0 ∧ b 0=0 := by
  have eq:r+s=da+db:=by
    by_cases he:r+s=da+db
    · exact he
    · have hlt:r+s<da+db:=by omega
      have z:=product_monomial (r+s) hlt
      rw [first_coeff a b r s ha hb] at z
      exact False.elim (nonzero z)
  have er:r=da:=by omega
  have es:s=db:=by omega
  exact ⟨ha 0 (by omega),hb 0 (by omega)⟩

theorem sq_divides_product (p a b:Int)(ha:p∣a)(hb:p∣b) : p*p ∣ a*b := by
  obtain ⟨x,rfl⟩:=ha;obtain ⟨y,rfl⟩:=hb
  exact ⟨x*y,by ac_rfl⟩

theorem eisenstein_constant_contradiction (p a0 b0 f0:Int)
  (constant:f0=a0*b0)(ha:p∣a0)(hb:p∣b0)(hf:¬p*p∣f0) : False := by
  exact hf (constant ▸ sq_divides_product p a0 b0 ha hb)

#print axioms sums_complete
#print axioms common_exact
#print axioms exclusions_sound
#print axioms two_rows_exclude
#print axioms biquadratic_rows_leave
#print axioms first_coeff
#print axioms monomial_factor_constants
#print axioms eisenstein_constant_contradiction
end Polynomial654
