import Concrete
import Acceptance
namespace LoomE3.Poly12
open PolyMath IntList
set_option maxHeartbeats 2000000

theorem primeList_prime (p:Nat) (h:PrimeList p) : PrimeInverse.Prime p := by
  unfold PrimeList at h
  rcases h with rfl|rfl|rfl|rfl
  all_goals
    constructor
    · decide
    · intro d hd
      have hle := Nat.le_of_dvd (by decide) hd
      have hd7 : d=0∨d=1∨d=2∨d=3∨d=4∨d=5∨d=6∨d=7 := by omega
      rcases hd7 with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl <;>
        first | decide | exact False.elim ((by decide : ¬_) hd)

theorem prod_mk (p:Nat) (hp:PrimeInverse.Prime p) (fs:List (List Nat)) :
    SubsetDegrees.prod (domain hp) (fs.map (mk p))=mk p (polyProduct fs) := by
  induction fs with
  | nil => rfl
  | cons a as ih =>
    change mulQ (mk p a) (SubsetDegrees.prod (domain hp) (as.map (mk p)))=mk p (PolyMath.mul a (polyProduct as))
    rw [ih,mul_mk]

theorem map_deg (p:Nat) (hp:PrimeInverse.Prime p) (fs:List (List Nat))
    (h:∀ f∈fs,IrGuard p f) :
    (fs.map (mk p)).map (domain hp).R.deg = fs.map degree := by
  induction fs with
  | nil => rfl
  | cons f fs ih =>
    have hf := h f (by simp)
    have htail : ∀ g∈fs,IrGuard p g := fun g hg=>h g (by simp [hg])
    have hdeg : degQ (mk p f)=f.length-1 := deg_mk (by have:=hp.1;omega)
      (degree_monic_list hp.1 f (by intro hz; have hlen:=hf.1; simp [hz] at hlen) hf.2.1)
    simp only [List.map_cons,ih htail]
    change degQ (mk p f) :: fs.map degree=degree f::fs.map degree
    rw [hdeg]; rfl

theorem chosen_subsum (fs:List (List Nat)) (k:Nat)
    (h:SubsetDegrees.Chosen (fs.map degree) k) : Subsum fs k := by
  induction fs generalizing k with
  | nil =>
    cases h
    exact .nil
  | cons f fs ih =>
    change SubsetDegrees.Chosen (degree f::fs.map degree) k at h
    cases h with
    | skip h => exact .skip (ih _ h)
    | take h => exact .take (ih _ h)

theorem rowDegree_proved : RowDivisorDegree := by
  intro as g h r ham hal hgm hgl hhm hhl hprod hr
  let p:=r.1
  let hp:=primeList_prime p hr.1
  have hp0:0<p := by have:=hp.1;omega
  have hgf := imod_monic p hp.1 g hgm
  have hhf := imod_monic p hp.1 h hhm
  have hgmq : Monic p (imod p g) := monic_list hp.1 _ (by
    intro hz; have h:=hgf.2;rw [hz] at h;simp at h;omega) hgf.1
  have hhmq : Monic p (imod p h) := monic_list hp.1 _ (by
    intro hz; have h:=hhf.2;rw [hz] at h;simp at h;omega) hhf.1
  have hrow := row_product_congruent as r hr
  have hmul := imod_mul p hp0 g h
  rw [←hprod] at hmul
  have he : SubsetDegrees.prod (domain hp) (r.2.map (mk p)) =
      mulQ (mk p (imod p g)) (mk p (imod p h)) := by
    rw [prod_mk,mul_mk]
    exact mk_eq.mpr (congruent_trans (congruent_symm hrow) hmul)
  have hf : ∀ a∈r.2.map (mk p), (domain hp).monic a ∧ EuclidPrime.Irred (domain hp).R a := by
    intro a ha
    rcases List.mem_map.mp ha with ⟨f,hmem,rfl⟩
    have hfg := hr.2.2.1 f hmem
    change monicQ (mk p f) ∧ EuclidPrime.Irred (euclid hp) (mk p f)
    refine ⟨(monic_mk f).mpr (monic_list hp.1 f (by intro hz;have hlen:=hfg.1; simp [hz] at hlen) hfg.2.1),?_⟩
    exact monic_irred_of_noSmall hp f hfg.1 hfg.2.1 hfg.2.2.2
  have hs := SubsetDegrees.degree_of_divisor (domain hp) (r.2.map (mk p))
    (mk p (imod p g)) (mk p (imod p h)) hf ((monic_mk _).mpr hgmq) ((monic_mk _).mpr hhmq) he
  rw [map_deg p hp r.2 hr.2.2.1] at hs
  have hgdeg : degQ (mk p (imod p g))=g.length-1 := by
    have hd := deg_mk hp0 (degree_monic_list hp.1 (imod p g) (by
      intro hz;have h:=hgf.2;rw [hz] at h;simp at h;omega) hgf.1)
    rwa [hgf.2] at hd
  change SubsetDegrees.Chosen (r.2.map degree) (degQ (mk p (imod p g))) at hs
  rw [hgdeg] at hs
  exact (allow_iff _ _).mpr (chosen_subsum _ _ hs)

open Generated
/-- Final whole run theorem, with exactly the rational transfer premise that
    0579 proves independently. All finite-field algebra and source guards
    used by that theorem have been discharged here. -/
theorem answerTwo_sound (QReducible : List Int→Prop)
    (G:RationalTransfer QReducible)
    {x σ k o} (h:Runs program σ x k o) (hr:o.result=.returned (ans 2)) :
    ∃ as:List Int, ∃ rs:List (Nat×List (List Nat)),
    x=.tuple [pl as,.case ⟨"claim",3⟩ 2 (rl rs)] ∧
    2≤as.length ∧ as.getLastD 0=1 ∧ ¬QReducible as :=
  runAnswerTwo_sound rowDegree_proved QReducible G h hr

#print axioms primeList_prime
#print axioms rowDegree_proved
#print axioms answerTwo_sound
end LoomE3.Poly12
