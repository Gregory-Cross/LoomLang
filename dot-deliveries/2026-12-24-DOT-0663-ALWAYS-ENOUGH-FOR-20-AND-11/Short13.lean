import Allowance13_646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
def short13 (n m d : Nat) : Pair :=
  let B := widthN n m d
  let c := bits (4*B+4)
  let k := (n+3)*(2^m+3*m+4)
  ⟨k*(25*B+20*c+62),k*(2*B+6)⟩
theorem refined_le_short (n m d : Nat) : grant13 n m d ≤ short13 n m d := by
  have hB : 3≤widthN n m d := Nat.le_trans (by decide : 3≤bits 6) (bits_mono (Nat.le_max_left _ _))
  have hc : 5≤bits (4*widthN n m d+4) := Nat.le_trans (by decide : 5≤bits 16) (bits_mono (by omega))
  unfold grant13 short13
  dsimp only
  generalize widthN n m d = B at *
  simp only [mainBill,matrixBill,matrixScanBill,matrixScanOwn,vecBill,vecScanBill,vecScanOwn,wordProofBill,wordBill,wordOwn,colBill,colOwn,plainBill,phasePow,phaseWeight,phaseWord,plainWordBill,blocksBill,blocksUnit,blocksEnd,loopSeg,pairBill,term13,Common650.splitBill,Common650.scale,eqBill,cmpBill,xorBill,sumB,u,qB,aB,gB,lB,entryQuote,Quote.price,Quote.known,Pair.le_def,Pair.add_W,Pair.add_C,Nat.sub_zero,Nat.pow_zero]
  generalize bits (4*B+4) = c at *
  obtain ⟨r,hr⟩ : ∃ r,2^m=m+1+r := ⟨2^m-(m+1),by have := @Nat.lt_two_pow_self m; omega⟩
  obtain ⟨b,rfl⟩ : ∃ b,B=b+3 := ⟨B-3,by omega⟩
  obtain ⟨e,rfl⟩ : ∃ e,c=e+5 := ⟨c-5,by omega⟩
  rw [hr,show m+1+r-1=m+r by omega]
  constructor
  · exact Nat.le.intro (k:=41*b*m*n+186*b*m+59*b*n+38*b*r+180*b+32*e*m*n+144*e*m+44*e*n+28*e*r+140*e+380*m*n+1745*m+565*n+335*r+1566) (by grind)
  · exact Nat.le.intro (k:=4*b*m*n+12*b*m+4*b*n+3*b*r+10*b+20*m*n+78*m+26*n+15*r+50) (by grind)
/-- Entire right-form allowance using the concise page formula, including false evidence. -/
theorem every_covering_short13 (n m d:Nat)(G W:List (List Nat))(coef wd:List Nat)
 (h:Right13 n m G W coef wd)(k:Pair)(hk:short13 n m d≤k):
 ∃ o v p,Runs program none (mainInput n d G coef wd W) k o ∧
 (∀ o',Runs program none (mainInput n d G coef wd W) k o'→o'=o) ∧
 o.result=.returned v ∧ total o.trace=p ∧ p≤short13 n m d := by
 obtain ⟨o,v,p,ho,hu,hr,ht,hb⟩:=every_covering_grant13 n m d G W coef wd h k (leT (refined_le_short n m d) hk)
 exact ⟨o,v,p,ho,hu,hr,ht,leT hb (refined_le_short n m d)⟩
#print axioms refined_le_short
#print axioms every_covering_short13
end LoomE3.Code646
