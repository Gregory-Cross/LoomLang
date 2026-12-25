import TightWhole
namespace LoomE4.Squares
open Refute ExactBody687 SOSWidth
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

def mulUneven (P Q X:Nat):Pair:=⟨P*Q+5*(P+Q)+8*bits (4*X+4),X⟩
theorem mul_uneven {P Q X x y:Nat}(hx:bits x≤P)(hy:bits y≤Q)
 (hP:P≤X)(hQ:Q≤X)(hz:bits (x*y)≤X):
 (mulQuote x y).price≤mulUneven P Q X:=by
 have hp:=pbound (Nat.le_trans hx hP) (Nat.le_trans hy hQ)
 have hxy:=Nat.mul_le_mul hx hy
 simp [mulQuote,Quote.price,mulUneven,Pair.le_def];omega

def squareBillFine (X L E:Nat):Pair:=
 let M:=L+E
 ⟨3*(M*M)+2*(L*X)+2*(L*L)+67*X+30*M+30*L+96*bits (4*X+4)+99,16*X+6⟩
theorem square_step_fine (X b0 E i L w a b c A B C:Nat)(p r:Pair)
 (hX:3≤X)(hXE:X=b0+2*E)(ha:bits a≤b0+E)(hb:bits b≤b0+E)
 (hc:bits c≤b0)(hw:bits w≤b0)(hcc:bits (c*c)≤b0)
 (h:∀ x∈[i+1,L,w,a,b,c,A,B,C,a*b,a*b+a*b,w*(a*b+a*b),A+w*(a*b+a*b),
 a*a,b*b,a*a+b*b,w*(a*a+b*b),B+w*(a*a+b*b),c*c,w*(c*c),C+w*(c*c)],bits x≤X):
 squareStepPrice i L w a b c A B C p r ≤ squareBillFine X b0 E+p+r := by
 have h0:bits 0≤X:=Nat.le_trans (by decide:bits 0≤3) hX
 have h1:bits 1≤X:=Nat.le_trans (by decide:bits 1≤3) hX
 have h2:bits 2≤X:=Nat.le_trans (by decide:bits 2≤3) hX
 have h3:bits 3≤X:=Nat.le_trans (by decide:bits 3≤3) hX
 have hi:bits i≤X:=Nat.le_trans (bits_mono (Nat.le_succ i)) (h _ (by simp))
 have c1:=cmp_cap (h (i+1) (by simp)) h0
 have c2:=cmp_cap h3 h3
 have c3:=cmp_cap h0 h0
 have su:=sub_cap (h (i+1) (by simp)) h1
 have g0:=pick_cap h0
 have g1:=pick_cap h1
 have g2:=pick_cap h2
 have gi:=pick_cap hi
 have l3:=len_cap h3
 have lL:=len_cap (h L (by simp))
 have m1:=mul_uneven ha hb (by omega: b0+E≤X) (by omega:b0+E≤X) (h (a*b) (by simp))
 have m2:=mul_uneven hw (h (a*b+a*b) (by simp)) (by omega:b0≤X) (by omega:X≤X) (h (w*(a*b+a*b)) (by simp))
 have m3:=mul_uneven ha ha (by omega:b0+E≤X) (by omega:b0+E≤X) (h (a*a) (by simp))
 have m4:=mul_uneven hb hb (by omega:b0+E≤X) (by omega:b0+E≤X) (h (b*b) (by simp))
 have m5:=mul_uneven hw (h (a*a+b*b) (by simp)) (by omega:b0≤X) (by omega:X≤X) (h (w*(a*a+b*b)) (by simp))
 have m6:=mul_uneven hc hc (by omega:b0≤X) (by omega:b0≤X) (h (c*c) (by simp))
 have m7:=mul_uneven hw hcc (by omega:b0≤X) (by omega:b0≤X) (h (w*(c*c)) (by simp))
 have a1:=add_cap (h (a*b) (by simp)) (h (a*b) (by simp)) (h (a*b+a*b) (by simp))
 have a2:=add_cap (h A (by simp)) (h (w*(a*b+a*b)) (by simp)) (h (A+w*(a*b+a*b)) (by simp))
 have a3:=add_cap (h (a*a) (by simp)) (h (b*b) (by simp)) (h (a*a+b*b) (by simp))
 have a4:=add_cap (h B (by simp)) (h (w*(a*a+b*b)) (by simp)) (h (B+w*(a*a+b*b)) (by simp))
 have a5:=add_cap (h C (by simp)) (h (w*(c*c)) (by simp)) (h (C+w*(c*c)) (by simp))
 clear h

 simp [squareStepPrice,squareBillFine,qCmp,qSub,qAdd,mulUneven,qGet,qLen,Pair.le_def,Pair.add_W,Pair.add_C] at *
 omega

theorem square_neg_fine (X b0 E i v:Nat)(hX:3≤X)(hi:bits (i+1)≤X)(hv:bits v≤X):
 squareNegPrice i v≤squareBillFine X b0 E:=by
 have h0:bits 0≤X:=Nat.le_trans (by decide:bits 0≤3) hX
 have h1:bits 1≤X:=Nat.le_trans (by decide:bits 1≤3) hX
 have h3:bits 3≤X:=Nat.le_trans (by decide:bits 3≤3) hX
 have hj:=Nat.le_trans (bits_mono (Nat.le_succ i)) hi
 have c1:=cmp_cap hi h0
 have c2:=cmp_cap h3 h3
 have c3:=cmp_cap hv h0
 have su:=sub_cap hi h1
 have g0:=pick_cap hj
 have g1:=pick_cap h1
 have l3:=len_cap h3
 simp [squareNegPrice,squareBillFine,qCmp,qSub,qGet,qLen,Pair.le_def,Pair.add_W,Pair.add_C] at *
 omega

theorem square_end_fine (X b0 E sig A B C:Nat)(hX:3≤X)(hs:bits sig≤X)(ha:bits A≤X)(hb:bits B≤X)(hc:bits C≤X)
 (hz:bits (C >>> sig)≤X):
 squareEndPrice sig A B C≤squareBillFine X b0 E:=by
 have h0:bits 0≤X:=Nat.le_trans (by decide:bits 0≤3) hX
 have ce:=cmp_cap h0 h0
 have ca:=cmp_cap ha hb
 have cz:=cmp_cap hz h0
 have sh:=shr_cap (by omega:1≤X) hc hs
 unfold squareEndPrice
 split <;> simp [squareBillFine,qCmp,qShr,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega



#print axioms square_step_fine
#print axioms square_neg_fine
#print axioms square_end_fine
end LoomE4.Squares
