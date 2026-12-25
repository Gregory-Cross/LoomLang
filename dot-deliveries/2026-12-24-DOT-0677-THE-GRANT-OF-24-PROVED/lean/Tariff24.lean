import LoomE4.Rules
import LoomE4.Width
namespace LoomE4.Inequalities

def qAdd (H:Nat):Pair:=⟨5*H+4*bits (4*H+4)+3,H⟩
def qSub (H:Nat):Pair:=⟨5*H+4*bits (4*H+4)+2,H⟩
def qCmp (H:Nat):Pair:=⟨4*H+4*bits (4*H+4)+4,2⟩
def qMul (b:Nat):Pair:=⟨b*b+10*b+8*bits (4*b+4),2*b⟩
def qGet (H:Nat):Pair:=⟨H+2,0⟩
def qLen (H:Nat):Pair:=⟨H+1,H⟩
def qTuple (H:Nat):Pair:=⟨2*H+3,3⟩
def qCase :Pair:=⟨3,2⟩
def scale (k:Nat)(p:Pair):Pair:=⟨k*p.W,k*p.C⟩
def bill (H b rd cl gt ln tu ca ad su co mu:Nat):Pair:=
 ⟨rd+cl+gt*(qGet H).W+ln*(qLen H).W+tu*(qTuple H).W+ca*qCase.W+ad*(qAdd H).W+su*(qSub H).W+co*(qCmp H).W+mu*(qMul b).W,
        gt*(qGet H).C+ln*(qLen H).C+tu*(qTuple H).C+ca*qCase.C+ad*(qAdd H).C+su*(qSub H).C+co*(qCmp H).C+mu*(qMul b).C⟩
def minusBill (H b:Nat):Pair:=bill H b 4 0 0 0 1 0 0 0 0 1
def alongBill (H b:Nat):Pair:=bill H b 15 1 2 0 1 0 1 1 1 1
def downBill (H b:Nat):Pair:=bill H b 17 1 3 0 1 0 1 1 1 1
def fitsBill (H b:Nat):Pair:=bill H b 4 0 0 0 0 0 0 0 1 0
def rowBill (H b:Nat):Pair:=bill H b 15 3 5 0 0 0 0 0 0 0
def holdsBill (H b:Nat):Pair:=bill H b 17 2 2 0 0 0 0 1 1 0
def signsBill (H b:Nat):Pair:=bill H b 14 1 2 0 0 0 1 1 1 0
def startBill (H b:Nat)(goal:Bool):Pair:=if goal then bill H b 6 1 3 0 0 0 0 0 0 0 else bill H b 3 0 0 0 1 0 0 0 0 0
def cancelBill (H b:Nat):Pair:=bill H b 23 3 4 0 0 0 0 1 2 0
def refutesBill (H b:Nat):Pair:=bill H b 27 4 4 0 0 0 0 0 3 0
def wideBill (H b:Nat):Pair:=bill H b 10 1 1 1 0 0 0 1 2 0
def pointBill (H b:Nat):Pair:=bill H b 10 1 0 1 0 0 0 0 2 0
def mainBill (H b mode:Nat):Pair:=
 if mode=0 then bill H b 29 2 6 4 0 0 1 0 3 0 else if mode=1 then bill H b 28 2 4 4 0 0 1 0 3 0 else bill H b 56 4 10 6 1 1 3 0 5 0
def rowCap (H b n:Nat):Pair:=rowBill H b + minusBill H b + scale (n+1) (alongBill H b) + fitsBill H b
def holdsCap (H b m n:Nat):Pair:=scale (m+1) (holdsBill H b)+scale m (rowCap H b n)
def startCap (H b:Nat)(goal:Bool):Pair:=startBill H b goal + if goal then minusBill H b else ⟨0,0⟩
def columnCap (H b m:Nat)(goal:Bool):Pair:=startCap H b goal + scale (m+1) (downBill H b)
def cancelCap (H b m n:Nat)(goal:Bool):Pair:=scale (n+1) (cancelBill H b)+scale n (columnCap H b m goal)
def refutesCap (H b m n:Nat)(goal:Bool):Pair:=refutesBill H b + scale (m+1) (signsBill H b)+columnCap H b m goal+cancelCap H b m n goal
def pointCap (H b m n:Nat):Pair:=pointBill H b+holdsCap H b m n
def wholeCap (H b m n mode:Nat):Pair:=
 entryQuote.price + mainBill H b mode + scale (m+1) (wideBill H b) +
 if mode = 0 then pointCap H b m n else if mode=1 then refutesCap H b m n false else pointCap H b m n + rowCap H b n+refutesCap H b m n true

theorem pw_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):pw (bits x) (bits y)≤bits (4*H+4):=bits_mono (by omega)
theorem add_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H)(hz:bits (x+y)≤H):
 (addQuote x y).price≤qAdd H:=by
 have hp:=pw_cap hx hy
 have hm:max (bits x) (bits y)≤H:=by omega
 simp [addQuote,Quote.price,qAdd,Pair.le_def];omega
theorem sub_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):
 (subQuote x y).price≤qSub H:=by
 have hp:=pw_cap hx hy
 have hm:max (bits x) (bits y)≤H:=by omega
 have hr:bits (x-y)≤H:=Nat.le_trans (bits_mono (Nat.sub_le x y)) hx
 simp [subQuote,Quote.price,qSub,Pair.le_def];omega
theorem cmp_cap {H x y:Nat}(hx:bits x≤H)(hy:bits y≤H):
 (compareQuote x y).price≤qCmp H:=by
 have hp:=pw_cap hx hy
 have hm:max (bits x) (bits y)≤H:=by omega
 unfold compareQuote;dsimp only
 split <;> simp [Quote.price,Quote.known,qCmp,Pair.le_def] <;> omega
theorem mul_cap {b x y:Nat}(hx:bits x≤b)(hy:bits y≤b):
 (mulQuote x y).price≤qMul b:=by
 have hp:=pw_cap hx hy
 have hprod:=Nat.mul_le_mul hx hy
 have hxy:(bits (x*y))≤bits x+bits y:=by
  apply (lt_two_pow_iff_bits_le (by have:=bits_pos x;omega)).1
  exact lt_two_pow_mul
 simp [mulQuote,Quote.price,qMul,Pair.le_def];omega
theorem get_cap {H i:Nat}{vs:List Value}(hi:bits i≤H):
 (getEvent (.tuple vs) (.nat i)).1.price≤qGet H:=by
 simp [getEvent,Quote.price,Quote.known,Pair.le_def,qGet,Value.h]
 split <;> simp [Quote.price,Quote.known,Pair.le_def] <;> omega
theorem len_cap {H:Nat}{vs:List Value}(h:bits vs.length≤H):
 (lengthEvent (.tuple vs)).1.price≤qLen H:=by simp [lengthEvent,Quote.price,Quote.known,Pair.le_def,qLen];omega
theorem tuple2_cap {H:Nat}{x y:Value}(hx:x.h≤H)(hy:y.h≤H):
 (tupleQuote [x,y]).price≤qTuple H:=by simp [tupleQuote,Quote.price,Quote.known,Pair.le_def,qTuple];omega
theorem scale_succ (n:Nat)(p:Pair):scale (n+1) p=scale n p+p:=by
 apply Pair.ext' <;> simp [scale,Pair.add_W,Pair.add_C,Nat.add_mul]
theorem scale_add (n:Nat)(p q:Pair):scale n (p+q)=scale n p+scale n q:=by
 apply Pair.ext' <;> simp [scale,Pair.add_W,Pair.add_C,Nat.mul_add]
theorem scale_zero (p:Pair):scale 0 p=⟨0,0⟩:=by
 apply Pair.ext' <;> simp [scale]
theorem scale_mono (n:Nat){p q:Pair}(h:p≤q):scale n p≤scale n q:=by
 exact ⟨Nat.mul_le_mul_left n h.1,Nat.mul_le_mul_left n h.2⟩
#print axioms add_cap
#print axioms mul_cap
end LoomE4.Inequalities
