import LoomE4.Rules
import LoomE4.Width
namespace LoomE4.Tariff668
def qAB (B:Nat):Pair:=⟨5*B+4*bits (4*B+4)+3,B+1⟩
def qCmp (B:Nat):Pair:=⟨4*B+4*bits (4*B+4)+4,2⟩
def qBit (B:Nat):Pair:=⟨4*B+4*bits (4*B+4)+1,B⟩
def qShl (n:Nat):Pair:=
 let D:=bits n
 let R:=2^D
 ⟨1+2*D+2*R+4*bits (2*(R+2)),n+1⟩
def qShr (B n:Nat):Pair:=⟨3*B+2*bits n+4*bits (2*(B+2)),B⟩
def qGet (B:Nat):Pair:=⟨2*B+1,0⟩
def qLen (B:Nat):Pair:=⟨B+1,B⟩
def qCase (B:Nat):Pair:=⟨B+2,2⟩
theorem pbound {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):pw (bits x) (bits y)≤bits (4*B+4) := bits_mono (by omega)
theorem add_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B)(hz:bits (x+y)≤B+1):
 (addQuote x y).price≤qAB B:=by
 have hp:=pbound hx hy
 have hm:max (bits x) (bits y)≤B:=by omega
 simp [addQuote,Quote.price,qAB,Pair.le_def];omega
theorem sub_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (subQuote x y).price≤qAB B:=by
 have hp:=pbound hx hy
 have hm:max (bits x) (bits y)≤B:=by omega
 have hr:bits (x-y)≤B:=Nat.le_trans (bits_mono (Nat.sub_le x y)) hx
 simp [subQuote,Quote.price,qAB,Pair.le_def];omega
theorem compare_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (compareQuote x y).price≤qCmp B:=by
 have hp:=pbound hx hy
 have hm:max (bits x) (bits y)≤B:=by omega
 unfold compareQuote;dsimp only
 split <;> simp [Quote.price,Quote.known,qCmp,Pair.le_def] <;> omega
theorem and_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (andQuote x y).price≤qBit B:=by
 have hp:=pbound hx hy
 have hr:bits (x&&&y)≤min (bits x) (bits y):=(and_range x y).2
 simp [andQuote,bitSteps,Quote.price,qBit,Pair.le_def];omega
theorem or_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (orQuote x y).price≤qBit B:=by
 have hp:=pbound hx hy
 have hr:=or_width x y
 simp [orQuote,bitSteps,Quote.price,qBit,Pair.le_def];omega
theorem xor_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (xorQuote x y).price≤qBit B:=by
 have hp:=pbound hx hy
 have hr:bits (x^^^y)≤xorHi (bits x) (bits y):=(xor_range x y).2
 have hB:1≤B:=Nat.le_trans (bits_pos x) hx
 have hr2:xorHi (bits x) (bits y)≤B:=by unfold xorHi;split <;> omega
 simp [xorQuote,bitSteps,Quote.price,qBit,Pair.le_def];omega
theorem shift1_cap {n y:Nat}(hy:y≤n):
 (shlQuote 1 y).price≤qShl n:=by
 have hd:=bits_mono hy
 have hpow:=Nat.pow_le_pow_right (by decide : 0<2) hd
 have hpos:=Nat.two_pow_pos (bits y)
 have hR:1+mostOf (bits y)≤2^bits n:=by unfold mostOf;omega
 have hp:bits (2*(1+mostOf (bits y)+2))≤bits (2*(2^bits n+2)):=bits_mono (by omega)
 simp [shlQuote,Quote.price,qShl,Pair.le_def,show bits 1=1 by decide]
 omega
theorem shr_cap {B n x y:Nat}(hx:bits x≤B)(hy:y≤n):
 (shrQuote x y).price≤qShr B n:=by
 have hd:=bits_mono hy
 have hB:1≤B:=Nat.le_trans (bits_pos x) hx
 have hp:bits (2*(bits x+2))≤bits (2*(B+2)):=bits_mono (by omega)
 simp only [shrQuote,Quote.price,qShr,Pair.le_def]
 split <;> omega
theorem get_cap {B:Nat}{t i:Value}(ht:t.h≤B)(hi:i.h≤B):
 (getEvent t i).1.price≤qGet B:=by
 cases t <;> cases i <;> simp [getEvent,Quote.price,Quote.known,Pair.le_def,qGet,Value.h] at * <;> try omega
 split <;> simp [Quote.price,Quote.known,Pair.le_def,qGet,Value.h] at * <;> omega
theorem len_cap {B:Nat}{vs:List Value}(h:bits vs.length≤B):
 (lengthEvent (.tuple vs)).1.price≤qLen B:=by simp [lengthEvent,Quote.price,Quote.known,qLen,Pair.le_def];omega
theorem case_cap {B:Nat}{v:Value}(h:v.h≤B):
 (caseQuote v).price≤qCase B:=by simp [caseQuote,Quote.price,Quote.known,qCase,Pair.le_def];omega
#print axioms add_cap
#print axioms sub_cap
#print axioms compare_cap
#print axioms and_cap
#print axioms or_cap
#print axioms xor_cap
#print axioms shift1_cap
#print axioms shr_cap
#print axioms get_cap
#print axioms len_cap
#print axioms case_cap
end LoomE4.Tariff668
