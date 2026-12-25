import Shelf4.Cap.Tariff
import LoomE4.Width
namespace LoomE4.SquaresCap
open Caps
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000

def qMul (B:Nat):Pair:=⟨B*B+10*B+8*bits (4*B+4),B⟩
def qShiftW (b0 E:Nat):Nat:=
 3*b0+2*bits E+2*(2^(bits E)-1)+4*bits (2*(b0+(2^(bits E)-1)+2))
def qShl (B b0 E:Nat):Pair:=⟨qShiftW b0 E,B⟩
def qShr (B:Nat):Pair:=⟨5*B+4*bits (4*B+4),B⟩
def qTuple3 (B:Nat):Pair:=⟨3*B+4,4⟩
/-- A product of a number with at most A digits and one with at most B; m bounds the digits of the product. -/
def qMul2 (A B m:Nat):Pair:=⟨A*B+5*(A+B)+8*bits (4*B+4),m⟩

/-- One exponent. -/
def placeBill (b:Nat):Pair:=⟨b*b+29*b+24*bits (4*b+4)+31,3*b+4⟩
def placeEnd (b:Nat):Pair:=⟨4*b+4*bits (4*b+4)+7,2⟩
/-- One term, with the end of its exponents. A term is moved by at most S digits; b is the digits of the small numbers. -/
def polyBill (b S:Nat):Pair:=⟨b*b+44*b+32*bits (4*b+4)+77+2*qShiftW b S+10*(b+S)+8*bits (4*(b+S)+4),6*b+4*(b+S)+6⟩
def polyEnd (b S:Nat):Pair:=⟨3*(b+S)+4*b+4*bits (4*b+4)+13,6⟩
/-- One square: its polynomial has at most b + S digits, the two sums at most b + E. -/
def squareBill (b S E:Nat):Pair:=⟨2*(b*b)+62*b+36*bits (4*b+4)+99+3*((b+S)*(b+S))+30*(b+S)+24*bits (4*(b+S)+4)
 +2*(b*(b+E))+30*(b+E)+32*bits (4*(b+E)+4),6*b+9*(b+E)+6⟩
def squareEnd (b E:Nat):Pair:=⟨4*(b+E)+4*bits (4*(b+E)+4)+13*b+12*bits (4*b+4)+20,b+6⟩
def mainBill (B:Nat):Pair:=⟨30*B+16*bits (4*B+4)+71,5*B+4⟩
/-- u and v are the numbers of terms of P and of all squares, k that of the squares, V that of all exponents. -/
def wholeCap (b S E u v k V:Nat):Pair:=
 scale V (placeBill b)+scale u (polyBill b E)+scale v (polyBill b S)+polyEnd b E+scale k (polyEnd b S)+scale k (squareBill b S E)+squareEnd b E+mainBill b

theorem room {x K N S:Nat}(hx:x≤K*2^S)(hK:bits K≤N):bits x≤N+S:=by
 have hN:=bits_pos K
 have hk:K<2^N:=(lt_two_pow_iff_bits_le (by omega)).2 hK
 refine (lt_two_pow_iff_bits_le (by omega)).1 (Nat.lt_of_le_of_lt hx ?_)
 rw [Nat.pow_add]
 exact Nat.mul_lt_mul_of_pos_right hk (Nat.two_pow_pos S)
theorem mul2_cap {A B m x y:Nat}(hAB:A≤B)(hx:bits x≤A)(hy:bits y≤B)(hz:bits (x*y)≤m):
 (mulQuote x y).price≤qMul2 A B m:=by
 have hp:=pbound (Nat.le_trans hx hAB) hy
 have hxy:=Nat.mul_le_mul hx hy
 simp [mulQuote,Quote.price,qMul2,Pair.le_def];omega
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
end LoomE4.SquaresCap
