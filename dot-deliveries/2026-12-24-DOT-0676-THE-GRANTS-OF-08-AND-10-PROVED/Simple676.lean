import Condensed676
namespace LoomE4.Cost
set_option maxHeartbeats 15000000
set_option linter.unusedSimpArgs false

def onePair (d:Nat):Pair:=let h:=bz d;⟨5*d^3+90*d^2+d*(72*h+188)+76*h+166,12*d^2+23*d+32⟩
def oneCount (x:Value):Nat:=1+(size x).counts.leaves+(size x).counts.internals+(size x).counts.rows
def simple (x:Value):Pair:=times (oneCount x) (onePair (size x).D)
theorem logsBound (d:Nat)(hd:3≤d):az d≤bz d ∧ cz d≤bz d ∧ ez d≤bz d ∧ zz d+4*az d≤4*bz d:=by
 have ha:az d≤bz d:=bits_mono (by omega)
 have hc:cz d≤bz d:=bits_mono (by omega)
 have he:ez d≤bz d:=bits_mono (by omega)
 refine ⟨ha,hc,he,?_⟩
 unfold zz
 have hmax:max (4*d+4+4*az d) (3*d+4+4*bz d)≤4*d+4+4*bz d:=Nat.max_le.mpr ⟨by omega,by omega⟩
 have hmin:4*d+4+4*az d≤max (4*d+4+4*az d) (3*d+4+4*bz d):=Nat.le_max_left _ _
 omega

theorem short_caps (d:Nat)(hd:3≤d):
 check0Short d≤onePair d ∧ check1Short d≤onePair d ∧ check2Short d≤onePair d ∧
 leafShort d≤onePair d ∧ internalShort d≤onePair d ∧ rowShort d≤onePair d:=by
 obtain ⟨ha,hc,he,hz⟩:=logsBound d hd
 have hm:188*d≤d*(72*bz d+188):=by
   rw [Nat.mul_comm 188 d];exact Nat.mul_le_mul_left d (by omega)
 have hi:d*(28*az d+16*bz d+4*cz d+4*ez d+137)≤d*(72*bz d+188):=
   Nat.mul_le_mul_left d (by omega)
 have hsq:d*d=d^2:=by rw [Nat.pow_succ,Nat.pow_one]
 have hr:d*(48*az d+16*bz d+4*cz d+4*ez d+zz d+188)≤d*(72*bz d+188):=
   Nat.mul_le_mul_left d (by omega)
 simp [check0Short,check1Short,check2Short,leafShort,internalShort,rowShort,onePair,Pair.le_def]
 omega

theorem bound_le_simple (x:Value):bound x≤simple x:=by
 rw [short_eq]
 have hd:3≤(size x).D:=by rw [size_D];exact D_min x
 obtain ⟨h0,h1,h2,hl,hi,hr⟩:=short_caps _ hd
 let d:=(size x).D
 let L:=(size x).counts.leaves
 let I:=(size x).counts.internals
 let R:=(size x).counts.rows
 let q:=onePair d
 have hb:(if (size x).route=0 then check0Short d else if (size x).route=1 then check1Short d else check2Short d)≤q:=by split <;> first | exact h0 | skip;split <;> assumption
 have hwL:=Nat.mul_le_mul_left L hl.1
 have hcL:=Nat.mul_le_mul_left L hl.2
 have hwI:=Nat.mul_le_mul_left I hi.1
 have hcI:=Nat.mul_le_mul_left I hi.2
 have hwR:=Nat.mul_le_mul_left R hr.1
 have hcR:=Nat.mul_le_mul_left R hr.2
 change (if (size x).route=0 then check0Short d else if (size x).route=1 then check1Short d else check2Short d)+times L (leafShort d)+times I (internalShort d)+times R (rowShort d)≤times (1+L+I+R) q
 dsimp [d,q] at *
 simp [times,Pair.le_def,Nat.add_mul] at *
 omega
#print axioms short_caps
#print axioms bound_le_simple
end LoomE4.Cost
