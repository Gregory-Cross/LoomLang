import PellWhole684
namespace LoomE4.PellClosed684
open PellGrant673 LoomE4.PellWhole684 LoomE4.PellBound681
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000

def closedW (H L:Nat):Nat:=(6+7*L)*H*H+(199+202*L)*H+172*(L+1)*PellGrant673.bits (4*H+4)+275+227*L
def closedC (H L:Nat):Nat:=(19+25*L)*H+61+50*L

private theorem wc0 (H:Nat):W H 0=1:=rfl
private theorem wc1 (H:Nat):W H 1=H*H+10*H+8*PellGrant673.bits (4*H+4):=rfl
private theorem wc2 (H:Nat):W H 2=5*H+4*PellGrant673.bits (4*H+4)+3:=rfl
private theorem wc3 (H:Nat):W H 3=4*H+4*PellGrant673.bits (4*H+4)+4:=rfl
private theorem wc4 (H:Nat):W H 4=H+2:=rfl
private theorem wc5 (H:Nat):W H 5=H+1:=rfl
private theorem wc6 (H:Nat):W H 6=H+2:=rfl
private theorem cc0 (H:Nat):C H 0=0:=rfl
private theorem cc1 (H:Nat):C H 1=2*H:=rfl
private theorem cc2 (H:Nat):C H 2=H+1:=rfl
private theorem cc3 (H:Nat):C H 3=2:=rfl
private theorem cc4 (H:Nat):C H 4=0:=rfl
private theorem cc5 (H:Nat):C H 5=H:=rfl
private theorem cc6 (H:Nat):C H 6=2:=rfl

private theorem work_poly (H L P:Nat):
 1+(97+2*(H*H+10*H+8*P)+2*(5*H+4*P+3)+19*(4*H+4*P+4)+6*(H+2)+2*(H+1)+(H+2))+L*(110+7*(H*H+10*H+8*P)+10*(5*H+4*P+3)+19*(4*H+4*P+4)+4*(H+2)+(H+1)+(H+2))+(40+4*(H*H+10*H+8*P)+3*(5*H+4*P+3)+7*(4*H+4*P+4)+(H+2))=(6+7*L)*H*H+(199+202*L)*H+172*(L+1)*P+275+227*L:=by
 simp only [Nat.mul_add,Nat.add_mul,Nat.one_mul,Nat.mul_assoc,Nat.mul_left_comm L]
 omega
private theorem cons_poly (H L:Nat):
 (2*(2*H)+2*(H+1)+19*2+2*H+2)+L*(7*(2*H)+10*(H+1)+19*2+H+2)+(4*(2*H)+3*(H+1)+7*2+2)=(19+25*L)*H+61+50*L:=by
 simp only [Nat.mul_add,Nat.add_mul,Nat.one_mul,Nat.mul_assoc,Nat.mul_left_comm L]
 omega

theorem work_eq (H L:Nat):workBudget H L=closedW H L:=by
 change 1+(97*W H 0+2*W H 1+2*W H 2+19*W H 3+6*W H 4+2*W H 5+1*W H 6+1*W H 7)+L*(110*W H 0+7*W H 1+10*W H 2+19*W H 3+4*W H 4+1*W H 5+1*W H 6+1*W H 7)+(40*W H 0+4*W H 1+3*W H 2+7*W H 3+0*W H 4+0*W H 5+1*W H 6+0*W H 7)=closedW H L
 have h7:W H 7=0:=rfl
 simp only [wc0,wc1,wc2,wc3,wc4,wc5,wc6,h7,Nat.mul_one,Nat.one_mul,Nat.zero_mul,Nat.mul_zero,Nat.add_zero,closedW]
 exact work_poly H L _
theorem cons_eq (H L:Nat):consBudget H L=closedC H L:=by
 change (97*C H 0+2*C H 1+2*C H 2+19*C H 3+6*C H 4+2*C H 5+1*C H 6+1*C H 7)+L*(110*C H 0+7*C H 1+10*C H 2+19*C H 3+4*C H 4+1*C H 5+1*C H 6+1*C H 7)+(40*C H 0+4*C H 1+3*C H 2+7*C H 3+0*C H 4+0*C H 5+1*C H 6+0*C H 7)=closedC H L
 have h7:C H 7=0:=rfl
 simp only [cc0,cc1,cc2,cc3,cc4,cc5,cc6,h7,Nat.mul_one,Nat.one_mul,Nat.zero_mul,Nat.mul_zero,Nat.add_zero,Nat.zero_add,closedC]
 exact cons_poly H L

theorem uniform_eq (B L:Nat):uniformGrant B L=⟨closedW (wideH B L) L,closedC (wideH B L) L⟩:=by
 unfold uniformGrant;rw [work_eq,cons_eq]
#print axioms uniform_eq
end LoomE4.PellClosed684
