import Tariff23
import LoomE4.Width
namespace LoomE4.Squares
open Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

def qMul (B:Nat):Pair:=⟨B*B+10*B+8*bits (4*B+4),B⟩
def qShiftW (b0 E:Nat):Nat:=
 3*b0+2*bits E+2*(2^(bits E)-1)+4*bits (2*(b0+(2^(bits E)-1)+2))
def qShl (B b0 E:Nat):Pair:=⟨qShiftW b0 E,B⟩
def qShr (B:Nat):Pair:=⟨5*B+4*bits (4*B+4),B⟩
def qTuple3 (B:Nat):Pair:=⟨3*B+4,4⟩
def placeBill (B:Nat):Pair:=⟨B*B+29*B+24*bits (4*B+4)+31,3*B+4⟩
def polyBill (B b0 E:Nat):Pair:=⟨B*B+53*B+36*bits (4*B+4)+74+2*qShiftW b0 E,10*B+8⟩
def squareBill (B:Nat):Pair:=⟨7*B*B+127*B+96*bits (4*B+4)+99,16*B+6⟩
def mainBill (B:Nat):Pair:=⟨30*B+16*bits (4*B+4)+71,5*B+4⟩
def wholeCap (B b0 E m k V:Nat):Pair:=
 scale (V+m) (placeBill B)+scale (m+k+1) (polyBill B b0 E)+scale (k+1) (squareBill B)+mainBill B

theorem mul_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B)(hz:bits (x*y)≤B):
 (mulQuote x y).price≤qMul B:=by
 have hp:=pbound hx hy
 have hxy:=Nat.mul_le_mul hx hy
 simp [mulQuote,Quote.price,qMul,Pair.le_def];omega

theorem shl_cap {B b0 E x y:Nat}(h0:3≤b0)(hB:b0+E≤B)(hx:bits x≤b0)(hy:y≤E):
 (shlQuote x y).price≤qShl B b0 E:=by
 have hyb:=bits_mono hy
 have hpow:2^(bits y)≤2^(bits E):=Nat.pow_le_pow_right (by decide:0<2) hyb
 have hU:mostOf (bits y)≤2^(bits E)-1:=by unfold mostOf;omega
 have hR:bits x+mostOf (bits y)≤b0+(2^(bits E)-1):=by omega
 have hpb:bits (2*(bits x+mostOf (bits y)+2))≤bits (2*(b0+(2^(bits E)-1)+2)):=bits_mono (by omega)
 by_cases hz:x=0
 · subst x
   have hU0:1≤2^(bits E)-1:=by
     have hp:=bits_pos E
     have hh:=Nat.pow_le_pow_right (by decide:0<2) (show 1≤bits E by omega)
     omega
   have ht:bits (2*(b0+(2^(bits E)-1)+2))≥3:=bits_mono (by omega:4≤2*(b0+(2^(bits E)-1)+2))
   have hzero:bits 0=1:=by decide
   have hsix:bits (2*(1+2))=3:=by decide
   simp [shlQuote,Quote.price,Quote.known,qShl,qShiftW,Pair.le_def,hzero,hsix] <;> omega
 · simp [shlQuote,hz,Quote.price,qShl,qShiftW,Pair.le_def]
   omega

theorem shr_cap {B x y:Nat}(hB:1≤B)(hx:bits x≤B)(hy:bits y≤B):
 (shrQuote x y).price≤qShr B:=by
 have hp:bits (2*(bits x+2))≤bits (4*B+4):=bits_mono (by omega)
 have hr:max 1 (bits x-leastOf (bits y))≤B:=by omega
 have hc:max 1 (bits x-y)≤B:=by omega
 by_cases h:bits y≤bits (bits x)
 · simp [shrQuote,h,Quote.price,qShr,Pair.le_def];omega
 · simp [shrQuote,h,Quote.price,qShr,Pair.le_def];omega

theorem form3_cap {B a b c:Nat}(ha:bits a≤B)(hb:bits b≤B)(hc:bits c≤B):
 (tupleQuote [.nat a,.nat b,.nat c]).price≤qTuple3 B:=by
 simp [tupleQuote,Quote.price,Quote.known,Value.h,qTuple3,Pair.le_def];omega

theorem small_room {K b0 E x:Nat}(hb:1≤b0)(hK:bits K≤b0)
 (hx:x≤K*2^(2*E)):bits x≤b0+2*E:=by
 have h1:K<2^b0:=(lt_two_pow_iff_bits_le hb).2 hK
 have h2:=Nat.mul_lt_mul_of_pos_right h1 (Nat.two_pow_pos (2*E))
 rw [←Nat.pow_add] at h2
 exact (lt_two_pow_iff_bits_le (by omega)).1 (Nat.lt_of_le_of_lt hx h2)
theorem one_room {K E:Nat}:K*2^E≤K*2^(2*E):=
 Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by decide:0<2) (by omega))
#print axioms mul_cap
#print axioms shl_cap
#print axioms shr_cap
#print axioms small_room
end LoomE4.Squares
