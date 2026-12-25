import Shelf4.Cost.Size
import LoomE4.Width
namespace LoomE4.Cost
set_option maxHeartbeats 15000000
set_option linter.unusedSimpArgs false
def az (d:Nat):Nat:=bits (4*d+4)
def bz (d:Nat):Nat:=bits (6*d+4)
def cz (d:Nat):Nat:=bits (2*d+4)
def ez (d:Nat):Nat:=bits (2*d+6)
def zz (d:Nat):Nat:=max (4*d+4+4*az d) (3*d+4+4*bz d)-(4*d+4+4*az d)

def check0Short (d:Nat):Pair:=⟨8*az d+11*d+29,d+4⟩
def check1Short (d:Nat):Pair:=⟨d*d+60*d+52*az d+zz d+102,4*d+22⟩
def check2Short (d:Nat):Pair:=⟨16*d+12*az d+34,2*d+6⟩
def leafShort (d:Nat):Pair:=⟨16*az d+17*d+30,d+8⟩
def internalShort (d:Nat):Pair:=⟨4*d^3+66*d^2+d*(28*az d+16*bz d+4*cz d+4*ez d+137)+56*az d+123,9*d^2+18*d+26⟩
def rowShort (d:Nat):Pair:=⟨5*d^3+90*d^2+d*(48*az d+16*bz d+4*cz d+4*ez d+zz d+188)+76*az d+zz d+166,12*d^2+23*d+32⟩
@[simp] theorem eq_az (d:Nat):bits (2*(2*d+2))=az d:=by unfold az;congr 1 <;> omega
@[simp] theorem eq_bz (d:Nat):bits (2*(3*d+2))=bz d:=by unfold bz;congr 1 <;> omega
@[simp] theorem eq_cz (d:Nat):bits (2*(d+2))=cz d:=by unfold cz;congr 1 <;> omega
@[simp] theorem eq_ez (d:Nat):bits (2*(d+3))=ez d:=by unfold ez;congr 1 <;> omega

@[simp] theorem cz_next (d:Nat):cz (d+1)=ez d:=by unfold cz ez;congr 1 <;> omega

theorem check0_eq (d:Nat):(components d).check0=check0Short d:=by
 apply Pair.ext' <;> simp [components,tariffs,times,check0Short,zz] <;> grind
theorem check1_eq (d:Nat):(components d).check1=check1Short d:=by
 apply Pair.ext' <;> simp [components,tariffs,times,check1Short,zz] <;> grind
theorem check2_eq (d:Nat):(components d).check2=check2Short d:=by
 apply Pair.ext' <;> simp [components,tariffs,times,check2Short,zz] <;> grind
theorem leaf_eq (d:Nat):(components d).leaf=leafShort d:=by
 apply Pair.ext' <;> simp [components,tariffs,times,leafShort,zz] <;> grind
theorem internal_eq (d:Nat):(components d).internal=internalShort d:=by
 apply Pair.ext' <;> simp [components,tariffs,times,internalShort,zz] <;> grind
theorem row_eq (d:Nat):(components d).row=rowShort d:=by
 apply Pair.ext' <;> simp [components,tariffs,times,rowShort,zz] <;> grind
def shortSum (d route L I R:Nat):Pair:=
 (if route=0 then check0Short d else if route=1 then check1Short d else check2Short d)+times L (leafShort d)+times I (internalShort d)+times R (rowShort d)
theorem short_eq (x:Value):bound x=shortSum (size x).D (size x).route (size x).counts.leaves (size x).counts.internals (size x).counts.rows:=by
 simp [bound,shortSum,check0_eq,check1_eq,check2_eq,leaf_eq,internal_eq,row_eq]
#print axioms short_eq
end LoomE4.Cost
