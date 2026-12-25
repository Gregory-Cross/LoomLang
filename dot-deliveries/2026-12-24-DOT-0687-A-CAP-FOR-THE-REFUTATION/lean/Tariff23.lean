import LoomE4.Rules
import LoomE4.Width
namespace LoomE4.Refute
def scale (n:Nat)(p:Pair):Pair:=⟨n*p.W,n*p.C⟩
def qAdd (B:Nat):Pair:=⟨5*B+4*bits (4*B+4)+3,B⟩
def qSub (B:Nat):Pair:=⟨5*B+4*bits (4*B+4)+2,B⟩
def qCmp (B:Nat):Pair:=⟨4*B+4*bits (4*B+4)+4,2⟩
def qBit (B:Nat):Pair:=⟨4*B+4*bits (4*B+4)+1,B⟩
def qGet (B:Nat):Pair:=⟨B+2,0⟩
def qLen (B:Nat):Pair:=⟨B+1,B⟩
def qTuple (B:Nat):Pair:=⟨B+2,2⟩
def clauseBill (B:Nat):Pair:=⟨38+25*B+20*bits (4*B+4),3*B+6⟩
def followBill (B:Nat):Pair:=⟨68+54*B+48*bits (4*B+4),8*B+8⟩
def stepsBill (B:Nat):Pair:=⟨25+7*B+4*bits (4*B+4),B⟩
def nextBill (B:Nat):Pair:=⟨15+10*B+8*bits (4*B+4),B+4⟩
def frontBill (B:Nat):Pair:=⟨29+9*B+4*bits (4*B+4),B+2⟩
def wholeCap (B m s h:Nat):Pair:=
 scale (m+1) (clauseBill B)+scale (h+s+1) (followBill B)+scale (s+1) (stepsBill B+nextBill B)+frontBill B

theorem pbound {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by omega)
theorem add_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B)(hz:bits (x+y)≤B):
 (addQuote x y).price≤qAdd B:=by
 have hp:=pbound hx hy
 have hm:max (bits x) (bits y)≤B:=by omega
 simp [addQuote,Quote.price,qAdd,Pair.le_def];omega
theorem sub_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (subQuote x y).price≤qSub B:=by
 have hp:=pbound hx hy
 have hm:max (bits x) (bits y)≤B:=by omega
 have hz:=bits_mono (Nat.sub_le x y)
 simp [subQuote,Quote.price,qSub,Pair.le_def];omega
theorem cmp_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (compareQuote x y).price≤qCmp B:=by
 have hp:=pbound hx hy
 have hm:max (bits x) (bits y)≤B:=by omega
 simp only [compareQuote]
 split <;> simp [Quote.known,Quote.price,qCmp,Pair.le_def] <;> omega
theorem and_width {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):bits (x&&&y)≤B:=by
 have hh:bits (x&&&y)≤min (bits x) (bits y):=(and_range x y).2
 omega
theorem or_width_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):bits (x|||y)≤B:=by rw [or_width];omega
theorem xor_width_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):bits (x^^^y)≤B:=by
 have ht:bits (x^^^y)≤xorHi (bits x) (bits y):=(xor_range x y).2
 have hpos:=bits_pos x
 unfold xorHi at ht
 split at ht <;> omega
theorem and_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (andQuote x y).price≤qBit B:=by
 have hp:=pbound hx hy
 have hw:=and_width hx hy
 simp [andQuote,Quote.price,qBit,Pair.le_def,bitSteps];omega
theorem or_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (orQuote x y).price≤qBit B:=by
 have hp:=pbound hx hy
 have hw:=or_width_cap hx hy
 simp [orQuote,Quote.price,qBit,Pair.le_def,bitSteps];omega
theorem xor_cap {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (xorQuote x y).price≤qBit B:=by
 have hp:=pbound hx hy
 have hw:=xor_width_cap hx hy
 simp [xorQuote,Quote.price,qBit,Pair.le_def,bitSteps];omega
def pickPrice (i:Nat):Pair:=⟨2+bits i,0⟩
def lenPrice (n:Nat):Pair:=⟨1+bits n,bits n⟩
def formPrice (i:Nat):Pair:=⟨bits i+2,2⟩
theorem pick_cap {B i:Nat}(hi:bits i≤B):pickPrice i≤qGet B:=by simp [pickPrice,qGet,Pair.le_def];omega
theorem len_cap {B i:Nat}(hi:bits i≤B):lenPrice i≤qLen B:=by simp [lenPrice,qLen,Pair.le_def];omega
theorem form_cap {B i:Nat}(hi:bits i≤B):formPrice i≤qTuple B:=by simp [formPrice,qTuple,Pair.le_def];omega
theorem scale_succ (n:Nat)(p:Pair):scale (n+1) p=scale n p+p:=by
 apply Pair.ext' <;> simp [scale,Nat.add_mul,Pair.add_W,Pair.add_C]
theorem scale_add (n m:Nat)(p:Pair):scale (n+m) p=scale n p+scale m p:=by
 apply Pair.ext' <;> simp [scale,Nat.add_mul,Pair.add_W,Pair.add_C]
theorem scale_mono {n m:Nat}{p:Pair}(h:n≤m):scale n p≤scale m p:=by
 simp [scale,Pair.le_def];exact ⟨Nat.mul_le_mul_right p.W h,Nat.mul_le_mul_right p.C h⟩
#print axioms and_cap
#print axioms xor_cap
#print axioms add_cap
end LoomE4.Refute
