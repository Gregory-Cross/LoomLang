import FiniteObstruction688
namespace FiniteObstruction688
set_option maxHeartbeats 3000000

/-- Equivalent normalized integer test used for the ball result. -/
def Within3Scaled (D z:Nat):Prop:=
 2*z≤D ∨ 3*((2*z-D)*(2*z-D))≤D*D

theorem scaled_iff_within3 (D z:Nat):Within3Scaled D z ↔ Within3 D z:=by
 have he:6*z-3*D=3*(2*z-D):=by omega
 have hs:(3*(2*z-D))*(3*(2*z-D))=9*((2*z-D)*(2*z-D)):=by grind only
 have hd:3*D*D=3*(D*D):=by grind only
 unfold Within3Scaled Within3
 rw [he,hs,hd]
 omega

/-- If the comparison ball has squared radius R2 (hence squared diameter
4R2), the scaled integer test is precisely the unit-ball expression
after homogeneous scaling. No real numbers are used. -/
def WithinRadius3 (R2 z:Nat):Prop:=
 z≤2*R2 ∨ (2*R2≤z ∧ 3*((z-2*R2)*(z-2*R2))≤4*(R2*R2))

theorem scaled_radius_iff (R2 z:Nat):
 Within3Scaled (4*R2) z ↔ WithinRadius3 R2 z:=by
 have he:2*z-4*R2=2*(z-2*R2):=by omega
 have hs:(2*(z-2*R2))*(2*(z-2*R2))=4*((z-2*R2)*(z-2*R2)):=by grind only
 have hd:(4*R2)*(4*R2)=16*(R2*R2):=by grind only
 unfold Within3Scaled WithinRadius3
 rw [he,hs,hd]
 omega

theorem unit_iff (z:Nat):
 Within3 4 z ↔ (z≤2 ∨ (2≤z ∧ 3*((z-2)*(z-2))≤4)):=by
 rw [←scaled_iff_within3]
 have h:=scaled_radius_iff 1 z
 simpa [WithinRadius3] using h

theorem no_scaled_partition {N:Nat}(points:Fin N→Point 3)(D:Nat)
 (hD:0<D)(diam:DiameterUpper points D)
 (hnc:Obstructs N 4 (fun i j=>Far3 D (dist2 (points i) (points j)))):
 ¬Fits N 4 (fun i j=>Within3Scaled D (dist2 (points i) (points j))) :=by
 intro h
 obtain ⟨part,hcover,hwithin⟩:=h
 exact finite_obstruction3 points D hD diam hnc
   ⟨part,hcover,by intro c i j hi hj;exact (scaled_iff_within3 D _).1 (hwithin c i j hi hj)⟩

theorem far3_no_loop {n:Nat}(D:Nat)(x:Point n):¬Far3 D (dist2 x x):=by
 rw [dist2_self]
 simp [Far3]

#print axioms scaled_iff_within3
#print axioms scaled_radius_iff
#print axioms unit_iff
#print axioms no_scaled_partition
#print axioms far3_no_loop
end FiniteObstruction688
