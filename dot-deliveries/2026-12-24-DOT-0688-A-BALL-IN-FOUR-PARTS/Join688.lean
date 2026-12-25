import Geometry688
import Criterion688

namespace Ball688
open FiniteObstruction688
set_option maxHeartbeats 2000000

theorem normalization (D z:Nat)(hD:0<D):
  withinUnit (4*(z:Rat)/(D:Rat)) ↔ Within3Scaled D z := by
  let d:Rat:=D
  let v:Rat:=z
  let t:Rat:=4*v/d
  change withinUnit t ↔ _
  have hd:0<d:=Rat.natCast_pos.mpr hD
  have hp:0<d*d:=Rat.mul_pos hd hd
  have hm:t*d=4*v:=Rat.div_mul_cancel (by grind)
  have hA:t≤2 ↔ 2*v≤d:=by
    constructor
    · intro h
      have hh:=Rat.mul_le_mul_of_nonneg_right h (show 0≤d by grind)
      grind
    · intro h
      apply Rat.le_of_mul_le_mul_right (c:=d) _ hd
      grind
  have hB:2≤t ↔ d≤2*v:=by
    constructor
    · intro h
      have hh:=Rat.mul_le_mul_of_nonneg_right h (show 0≤d by grind)
      grind
    · intro h
      apply Rat.le_of_mul_le_mul_right (c:=d) _ hd
      grind
  have hC:3*(t-2)*(t-2)≤4 ↔ 3*(2*v-d)*(2*v-d)≤d*d:=by
    have he:(t-2)*d=2*(2*v-d):=by grind
    have hpoly: (3*(t-2)*(t-2))*(d*d) = 4*(3*(2*v-d)*(2*v-d)) := by
      calc
        _ = 3*((t-2)*d)*((t-2)*d) := by grind only
        _ = _ := by rw [he]; grind only
    constructor
    · intro h
      have hh:=Rat.mul_le_mul_of_nonneg_right h (show 0≤d*d by grind)
      rw [hpoly] at hh
      grind
    · intro h
      apply Rat.le_of_mul_le_mul_right (c:=d*d) _ hp
      rw [hpoly]
      grind
  have hcast2:(2*v≤d) ↔ 2*z≤D:=by
    dsimp [v,d]
    simpa using (Rat.natCast_le_natCast (a:=2*z) (b:=D))
  have hcast2':(d≤2*v) ↔ D≤2*z:=by
    dsimp [v,d]
    simpa using (Rat.natCast_le_natCast (a:=D) (b:=2*z))
  unfold withinUnit Within3Scaled
  rw [hA,hB,hC,hcast2,hcast2']
  by_cases h:2*z≤D
  · simp [h]
  · have hle:D≤2*z:=by omega
    have hsub:((2*z-D:Nat):Rat)=2*v-d:=by
      have hnat:D+(2*z-D)=2*z:=by omega
      have hh:=congrArg (fun n:Nat=>(n:Rat)) hnat
      simp [v,d] at hh ⊢
      grind
    have hcast: (3*(2*v-d)*(2*v-d)≤d*d) ↔ 3*((2*z-D)*(2*z-D))≤D*D:=by
      rw [←hsub]
      dsimp [d]
      simpa [Rat.mul_assoc] using (Rat.natCast_le_natCast (a:=3*((2*z-D)*(2*z-D))) (b:=D*D))
    simp [h,hle,hcast]

/-- Joined conclusion: the rational unit ball realizes the threshold. If
a finite integer set supplies the stated obstruction, the universal
finite comparison at precisely that normalized threshold is false. -/
theorem ball_and_finite_obstruction {N:Nat}
    (points:Fin N→FiniteObstruction688.Point 3)(D:Nat)
    (hD:0<D)(diam:DiameterUpper points D)
    (edge:Fin N→Fin N→Prop)(hnc:Obstructs N 4 edge)
    (hedge:∀ i j,edge i j→Far3 D (dist2 (points i) (points j))) :
    (∃ colour:Ball688.Point→Fin 4,∀ p q,unit p→unit q→colour p=colour q→withinUnit (distance2 p q)) ∧
    ¬UniversalFinite 3 Within3Scaled :=
  ⟨rational_ball_partition,refute_scaled3_of_subgraph points D hD diam edge hnc hedge⟩

/-- Same joined result with exactly the rational unit-ball threshold on
normalized squared distances, rather than the equivalent integer test. -/
theorem ball_and_normalized_obstruction {N:Nat}
    (points:Fin N→FiniteObstruction688.Point 3)(D:Nat)
    (hD:0<D)(diam:DiameterUpper points D)
    (edge:Fin N→Fin N→Prop)(hnc:Obstructs N 4 edge)
    (hedge:∀ i j,edge i j→Far3 D (dist2 (points i) (points j))) :
    (∃ colour:Ball688.Point→Fin 4,∀ p q,unit p→unit q→colour p=colour q→withinUnit (distance2 p q)) ∧
    ¬UniversalFinite 3 (fun D z=>withinUnit (4*(z:Rat)/(D:Rat))) := by
  refine ⟨rational_ball_partition,?_⟩
  apply refute_universal_of_subgraph _ points D hD diam edge hnc
  intro i j he hw
  exact (within3_iff_not_far3 D _).1 ((scaled_iff_within3 D _).1 ((normalization D _ hD).1 hw)) (hedge i j he)

#print axioms ball_and_normalized_obstruction
#print axioms normalization
#print axioms ball_and_finite_obstruction
end Ball688
