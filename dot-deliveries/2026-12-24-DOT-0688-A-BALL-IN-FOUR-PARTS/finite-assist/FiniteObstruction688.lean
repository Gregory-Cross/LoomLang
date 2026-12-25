import Std
namespace FiniteObstruction688
set_option maxRecDepth 20000
set_option maxHeartbeats 3000000
set_option linter.unusedVariables false

/-- Integer points with the coordinate count in the type. The natural
squared Euclidean distance avoids real numbers and signed subtraction
overflow: Int subtraction and natAbs are mathematically exact. -/
abbrev Point (n:Nat):Type:=Fin n→Int
def dist2 {n:Nat}(x y:Point n):Nat :=
 ((List.finRange n).map (fun i => (x i-y i).natAbs*(x i-y i).natAbs)).sum

theorem dist2_symm {n:Nat}(x y:Point n):dist2 x y=dist2 y x:=by
 unfold dist2
 congr 1
 apply List.map_congr_left
 intro i _
 have h:x i-y i= -(y i-x i):=by omega
 simp [h,Int.natAbs_neg]

theorem dist2_self {n:Nat}(x:Point n):dist2 x x=0:=by
 unfold dist2
 have hz:∀ l : List (Fin n), (l.map (fun _ => (0:Nat))).sum=0:=by
   intro l
   induction l with
   | nil=>rfl
   | cons a l ih=>simp [ih]
 simpa using hz (List.finRange n)

def DiameterUpper {n N:Nat}(points:Fin N→Point n)(D:Nat):Prop:=
 ∀ i j,dist2 (points i) (points j)≤D

/-- A membership family, not necessarily disjoint, whose union contains
every point and whose parts contain no pair violating the threshold. -/
def Fits (N k:Nat)(within:Fin N→Fin N→Prop):Prop:=
 ∃ part:Fin k→Fin N→Prop,
   (∀ i,∃ c,part c i) ∧
   ∀ c i j,part c i→part c j→within i j

/-- A finite checkable property of a graph, expressed by the
non-existence of a proper k-colouring. It says every candidate colouring
has a monochromatic forbidden pair. There is no graph supplied here. -/
def Obstructs (N k:Nat)(edge:Fin N→Fin N→Prop):Prop:=
 ∀ colour:Fin N→Fin k, ∃ i j,edge i j ∧ colour i=colour j

theorem obstruction_of_colouring {N k:Nat}{edge within:Fin N→Fin N→Prop}
 (h:Obstructs N k edge)(hdisj:∀ i j,edge i j→within i j→False):
 ¬ Fits N k within:=by
 rintro ⟨part,hcover,hwithin⟩
 let colour:Fin N→Fin k:=fun i=>Classical.choose (hcover i)
 have hc:∀ i,part (colour i) i:=fun i=>Classical.choose_spec (hcover i)
 obtain ⟨i,j,hedge,heq⟩:=h colour
 have hp:part (colour i) j:=by rw [heq];exact hc j
 exact hdisj i j hedge (hwithin (colour i) i j (hc i) hp)

theorem obstruction_not_proper {N k:Nat}{edge:Fin N→Fin N→Prop}:
 Obstructs N k edge ↔ ¬ (∃ colour:Fin N→Fin k,∀ i j,edge i j→colour i≠colour j):=by
 constructor
 · intro h hex
   obtain ⟨colour,hp⟩:=hex
   obtain ⟨i,j,he,hc⟩:=h colour
   exact hp i j he hc
 · intro h colour
   classical
   by_cases hh:∃ i j,edge i j∧colour i=colour j
   · exact hh
   · exfalso
     apply h
     refine ⟨colour,?_⟩
     intro i j he hsame
     exact hh ⟨i,j,he,hsame⟩

/-- Conversely a colouring with no monochromatic forbidden pair is
itself a disjoint cover by fibres. Empty fibres are permissible. -/
theorem fits_of_colouring {N k:Nat}{edge within:Fin N→Fin N→Prop}
 (colour:Fin N→Fin k)(hproper:∀ i j,edge i j→colour i≠colour j)
 (hclose:∀ i j,¬edge i j→within i j):Fits N k within:=by
 refine ⟨fun c i=>colour i=c,fun i=>⟨colour i,rfl⟩,?_⟩
 intro c i j hi hj
 apply hclose i j
 intro he
 exact hproper i j he (hi.trans hj.symm)

def Far3 (D z:Nat):Prop:=
 3*D<6*z ∧ 3*D*D<(6*z-3*D)*(6*z-3*D)
def Within3 (D z:Nat):Prop:=
 6*z≤3*D ∨ (6*z-3*D)*(6*z-3*D)≤3*D*D

theorem within3_iff_not_far3 (D z:Nat):Within3 D z ↔ ¬Far3 D z:=by
 unfold Within3 Far3
 omega

theorem far3_monotone (D D' z z':Nat)(hD:D'≤D)(hz:z≤z')
 (h:Far3 D z):Far3 D' z':=by
 obtain ⟨hs,hsq⟩:=h
 have hd:3*D'*D'≤3*D*D:=by
   exact Nat.mul_le_mul (Nat.mul_le_mul_left 3 hD) hD
 have ht:6*z-3*D≤6*z'-3*D':=by omega
 have hsq' := Nat.mul_self_le_mul_self ht
 exact ⟨by omega,by omega⟩

theorem within3_antitone (D D' z z':Nat)(hD:D≤D')(hz:z'≤z)
 (h:Within3 D z):Within3 D' z':=by
 apply (within3_iff_not_far3 D' z').2
 intro hfar
 exact ((within3_iff_not_far3 D z).1 h) (far3_monotone D' D z' z hD hz hfar)

/-- If the positive multiplier is common to both squared quantities, the
strict threshold is unchanged. This also explains denominator clearing. -/
theorem far3_scale (D z c:Nat)(hc:0<c):
 Far3 (c*D) (c*z) ↔ Far3 D z:=by
 have ha:6*(c*z)-3*(c*D)=c*(6*z-3*D):=by
   calc
     6*(c*z)-3*(c*D)=c*(6*z)-c*(3*D):=by
       have h1:6*(c*z)=c*(6*z):=by grind only
       have h2:3*(c*D)=c*(3*D):=by grind only
       rw [h1,h2]
     _=c*(6*z-3*D):=by rw [Nat.mul_sub_left_distrib]
 have h3:3*(c*D)=c*(3*D):=by grind only
 have h6:6*(c*z)=c*(6*z):=by grind only
 have hD:3*(c*D)*(c*D)=(c*c)*(3*D*D):=by grind only
 have hz:(c*(6*z-3*D))*(c*(6*z-3*D))=
       (c*c)*((6*z-3*D)*(6*z-3*D)):=by grind only
 have hc2:0<c*c:=Nat.mul_pos hc hc
 unfold Far3
 rw [ha,hD,hz,h3,h6]
 constructor
 · rintro ⟨h1,h2⟩
   exact ⟨(Nat.mul_lt_mul_left hc).1 h1,(Nat.mul_lt_mul_left hc2).1 h2⟩
 · rintro ⟨h1,h2⟩
   exact ⟨(Nat.mul_lt_mul_left hc).2 h1,(Nat.mul_lt_mul_left hc2).2 h2⟩

/-- Integer-only specialization to 3 space. D is any upper bound on
squared distances; it need not be attained. No colourability proof is
assumed from a particular geometric point configuration. -/
theorem finite_obstruction3 {N:Nat}(points:Fin N→Point 3)(D:Nat)
 (hD:0<D)(diam:DiameterUpper points D)
 (hnc:Obstructs N 4 (fun i j=>Far3 D (dist2 (points i) (points j)))) :
 ¬ Fits N 4 (fun i j=>Within3 D (dist2 (points i) (points j))):=by
 apply obstruction_of_colouring hnc
 intro i j he hw
 exact ((within3_iff_not_far3 D _).1 hw) he

/-- Arbitrary dimension and rational squared ratio a/b. The theorem
uses only multiplication and integer squared distances. -/
theorem rational_obstruction {n N:Nat}(points:Fin N→Point n)(D a b:Nat)
 (hD:0<D)(hb:0<b)(diam:DiameterUpper points D)
 (hnc:Obstructs N (n+1) (fun i j=>a*D<b*dist2 (points i) (points j))):
 ¬Fits N (n+1) (fun i j=>b*dist2 (points i) (points j)≤a*D):=by
 exact obstruction_of_colouring hnc (by intro i j he hw;omega)

/-- An integer-only necessary consequence of a ball comparison theorem:
every finite integer point cloud fits the same normalized threshold.
The actual ball partition premise is external to this finite reduction. -/
def UniversalFinite3:Prop:=
 ∀ (N:Nat)(points:Fin N→Point 3)(D:Nat),0<D→DiameterUpper points D→
 Fits N 4 (fun i j=>Within3 D (dist2 (points i) (points j)))

theorem refute_universal3 {N:Nat}(points:Fin N→Point 3)(D:Nat)
 (hD:0<D)(diam:DiameterUpper points D)
 (hnc:Obstructs N 4 (fun i j=>Far3 D (dist2 (points i) (points j)))):
 ¬ UniversalFinite3:=by
 intro h
 exact finite_obstruction3 points D hD diam hnc (h N points D hD diam)

#print axioms dist2_symm
#print axioms obstruction_not_proper
#print axioms obstruction_of_colouring
#print axioms fits_of_colouring
#print axioms within3_iff_not_far3
#print axioms far3_monotone
#print axioms far3_scale
#print axioms finite_obstruction3
#print axioms rational_obstruction
#print axioms refute_universal3
end FiniteObstruction688
