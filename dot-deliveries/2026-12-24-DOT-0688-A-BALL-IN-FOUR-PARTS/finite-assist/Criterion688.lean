import ThresholdJoin688
namespace FiniteObstruction688
set_option linter.unusedVariables false
/-- General finite necessary condition for any chosen normalized
within-distance relation; independent of how the ball's cap was proved. -/
def UniversalFinite (n:Nat)(within:Nat→Nat→Prop):Prop:=
 ∀ (N:Nat)(points:Fin N→Point n)(D:Nat),0<D→DiameterUpper points D→
 Fits N (n+1) (fun i j=>within D (dist2 (points i) (points j)))

/-- It is enough to supply a forbidden-edge subgraph. Each supplied edge
must be certified far under the selected normalized test. There is no
requirement to certify every nonedge or find all possible edges. -/
theorem refute_universal_of_subgraph {n N:Nat}
 (within:Nat→Nat→Prop)(points:Fin N→Point n)(D:Nat)
 (hD:0<D)(diam:DiameterUpper points D)(edge:Fin N→Fin N→Prop)
 (hnc:Obstructs N (n+1) edge)
 (hedge:∀ i j,edge i j→¬within D (dist2 (points i) (points j))):
 ¬UniversalFinite n within:=by
 intro h
 exact obstruction_of_colouring hnc hedge (h N points D hD diam)

/-- The normalized 3D version in the lead's integer-only notation. -/
theorem refute_scaled3_of_subgraph {N:Nat}(points:Fin N→Point 3)(D:Nat)
 (hD:0<D)(diam:DiameterUpper points D)(edge:Fin N→Fin N→Prop)
 (hnc:Obstructs N 4 edge)
 (hedge:∀ i j,edge i j→Far3 D (dist2 (points i) (points j))):
 ¬UniversalFinite 3 Within3Scaled:=by
 apply refute_universal_of_subgraph Within3Scaled points D hD diam edge hnc
 intro i j he hw
 exact (within3_iff_not_far3 D _).1 ((scaled_iff_within3 D _).1 hw) (hedge i j he)

/-- The upper bound from a ball argument may be proved independently.
Pair this premise with the finite obstruction; this theorem is only
a conditional join, not an assertion of the ball-cap proposition. -/
theorem join_ball_premise {n N:Nat}
 (BallUpper:Prop)(hb:BallUpper)(within:Nat→Nat→Prop)
 (points:Fin N→Point n)(D:Nat)(hD:0<D)(diam:DiameterUpper points D)
 (edge:Fin N→Fin N→Prop)(hnc:Obstructs N (n+1) edge)
 (hedge:∀ i j,edge i j→¬within D (dist2 (points i) (points j))):
 BallUpper ∧ ¬UniversalFinite n within :=
 ⟨hb,refute_universal_of_subgraph within points D hD diam edge hnc hedge⟩
#print axioms refute_universal_of_subgraph
#print axioms refute_scaled3_of_subgraph
#print axioms join_ball_premise
end FiniteObstruction688
