import Data25
import WidthMath
namespace LoomE4.Squares
open Refute ExactBody687 SOSWidth
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def squareStepPrice (i L w a b c A B C:Nat)(p r:Pair):Pair:=
 ⟨52,0⟩+(compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+
 pickPrice i+lenPrice 3+(compareQuote 3 3).price+pickPrice 1+(compareQuote 0 0).price+
 pickPrice 0+pickPrice 2+pickPrice 2+lenPrice L+pickPrice 0+pickPrice 1+pickPrice 2+
 (mulQuote a b).price+(addQuote (a*b) (a*b)).price+(mulQuote w (a*b+a*b)).price+
 (addQuote A (w*(a*b+a*b))).price+
 (mulQuote a a).price+(mulQuote b b).price+(addQuote (a*a) (b*b)).price+
 (mulQuote w (a*a+b*b)).price+(addQuote B (w*(a*a+b*b))).price+
 (mulQuote c c).price+(mulQuote w (c*c)).price+(addQuote C (w*(c*c))).price+p+r

def squareNegPrice (i v:Nat):Pair:=
 ⟨12,0⟩+(compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+pickPrice i+lenPrice 3+
 (compareQuote 3 3).price+pickPrice 1+(compareQuote v 0).price

def squareEndPrice (sig A B C:Nat):Pair:=
 if C >>> sig = 0 then
 ⟨8,0⟩+(compareQuote 0 0).price+(shrQuote C sig).price+
 (compareQuote (C >>> sig) 0).price+(compareQuote A B).price
 else ⟨6,0⟩+(compareQuote 0 0).price+(shrQuote C sig).price+(compareQuote (C >>> sig) 0).price

theorem square_step (W:List Weight25)(i h t sig A B C w a b c z:Nat)(P:Poly25)(p r:Pair)
 (hw:W[i]?=some (w,0,P))
 (hp:Call program 1 (envPoly P P.length h t sig 0 0 0) (tripleV a b c) p)
 (hr:Call program 2 (envSquares W i h t sig (A+w*(a*b+a*b)) (B+w*(a*a+b*b)) (C+w*(c*c))) (.nat z) r):
 Call program 2 (envSquares W (i+1) h t sig A B C) (.nat z)
  (squareStepPrice i P.length w a b c A B C p r):=by
 let o1:=extendO NoCalls 1 (envPoly P P.length h t sig 0 0 0) (tripleV a b c) p
 let o:=extendO o1 2 (envSquares W i h t sig (A+w*(a*b+a*b)) (B+w*(a*a+b*b)) (C+w*(c*c))) (.nat z) r
 have ho:=extendO_ok (extendO_ok noCalls_ok hp) hr
 have hs:i+1-1=i:=by omega
 have hg:=weight_get W i (w,0,P) hw
 have hl:lengthEvent (weightV (w,0,P))=(.known .lengthTuple (1+bits 3) (bits 3),.nat 3):=rfl
 have h0:getEvent (weightV (w,0,P)) (.nat 0)=(pickQ 0,.nat w):=rfl
 have h1:getEvent (weightV (w,0,P)) (.nat 1)=(pickQ 1,.nat 0):=rfl
 have h2:getEvent (weightV (w,0,P)) (.nat 2)=(pickQ 2,polyV P):=rfl
 have hL:lengthEvent (polyV P)=(.known .lengthTuple (1+bits P.length) (bits P.length),.nat P.length):=by simp [polyV,lengthEvent]
 have t0:=triple_get0 a b c
 have t1:=triple_get1 a b c
 have t2:=triple_get2 a b c
 refine Or.inl ⟨def_squares,body_squares,rfl,rfl,eval_sound ho _ 200 _ _ _ ?_⟩
 simp [eval,args,body_squares,envSquares,envPoly,hs,hg,hl,h0,h1,h2,hL,t0,t1,t2,primEvent,
   analyse,findArm,orderOf,order,option,o,o1,extendO_hit,extendO_miss,
   squareStepPrice,pickQ,pickPrice,lenPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
theorem square_neg (W:List Weight25)(i h t sig A B C w v:Nat)(P:Poly25)
 (hw:W[i]?=some (w,v,P))(hv:v≠0):
 Call program 2 (envSquares W (i+1) h t sig A B C) (.nat 2) (squareNegPrice i v):=by
 have hs:i+1-1=i:=by omega
 have hg:=weight_get W i (w,v,P) hw
 have hl:lengthEvent (weightV (w,v,P))=(.known .lengthTuple (1+bits 3) (bits 3),.nat 3):=rfl
 have h1:getEvent (weightV (w,v,P)) (.nat 1)=(pickQ 1,.nat v):=rfl
 refine Or.inl ⟨def_squares,body_squares,rfl,rfl,eval_sound noCalls_ok _ 200 _ _ _ ?_⟩
 simp [eval,args,body_squares,envSquares,hs,hg,hl,h1,primEvent,
   analyse,findArm,orderOf,order,option,hv,squareNegPrice,pickQ,pickPrice,lenPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem square_end (W:List Weight25)(h t sig A B C:Nat):
 Call program 2 (envSquares W 0 h t sig A B C)
 (.nat (if C >>> sig = 0 then if A=B then 1 else 0 else 3)) (squareEndPrice sig A B C):=by
 by_cases hs:C >>> sig = 0
 · by_cases he:A=B
   · subst B
     refine Or.inl ⟨def_squares,body_squares,rfl,rfl,eval_sound noCalls_ok _ 200 _ _ _ ?_⟩
     simp [eval,args,body_squares,envSquares,hs,primEvent,analyse,findArm,orderOf,order,option,squareEndPrice,
       Quote.price,Quote.known,localQuote,literalQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
   · by_cases hlt:A<B <;> refine Or.inl ⟨def_squares,body_squares,rfl,rfl,eval_sound noCalls_ok _ 200 _ _ _ ?_⟩ <;>
     simp [eval,args,body_squares,envSquares,hs,he,hlt,primEvent,analyse,findArm,orderOf,order,option,squareEndPrice,
       Quote.price,Quote.known,localQuote,literalQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
 · refine Or.inl ⟨def_squares,body_squares,rfl,rfl,eval_sound noCalls_ok _ 200 _ _ _ ?_⟩
   simp [eval,args,body_squares,envSquares,hs,primEvent,analyse,findArm,orderOf,order,option,squareEndPrice,
     Quote.price,Quote.known,localQuote,literalQuote] <;> apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem square_step_cap (X i L w a b c A B C:Nat)(p r:Pair)
 (hX:3≤X)
 (h:∀ x∈[i+1,L,w,a,b,c,A,B,C,a*b,a*b+a*b,w*(a*b+a*b),A+w*(a*b+a*b),
 a*a,b*b,a*a+b*b,w*(a*a+b*b),B+w*(a*a+b*b),c*c,w*(c*c),C+w*(c*c)],bits x≤X):
 squareStepPrice i L w a b c A B C p r ≤ squareBill X+p+r := by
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
 have m1:=mul_cap (h a (by simp)) (h b (by simp)) (h (a*b) (by simp))
 have m2:=mul_cap (h w (by simp)) (h (a*b+a*b) (by simp)) (h (w*(a*b+a*b)) (by simp))
 have m3:=mul_cap (h a (by simp)) (h a (by simp)) (h (a*a) (by simp))
 have m4:=mul_cap (h b (by simp)) (h b (by simp)) (h (b*b) (by simp))
 have m5:=mul_cap (h w (by simp)) (h (a*a+b*b) (by simp)) (h (w*(a*a+b*b)) (by simp))
 have m6:=mul_cap (h c (by simp)) (h c (by simp)) (h (c*c) (by simp))
 have m7:=mul_cap (h w (by simp)) (h (c*c) (by simp)) (h (w*(c*c)) (by simp))
 have a1:=add_cap (h (a*b) (by simp)) (h (a*b) (by simp)) (h (a*b+a*b) (by simp))
 have a2:=add_cap (h A (by simp)) (h (w*(a*b+a*b)) (by simp)) (h (A+w*(a*b+a*b)) (by simp))
 have a3:=add_cap (h (a*a) (by simp)) (h (b*b) (by simp)) (h (a*a+b*b) (by simp))
 have a4:=add_cap (h B (by simp)) (h (w*(a*a+b*b)) (by simp)) (h (B+w*(a*a+b*b)) (by simp))
 have a5:=add_cap (h C (by simp)) (h (w*(c*c)) (by simp)) (h (C+w*(c*c)) (by simp))
 clear h
 have hxmul:7*X*X=7*(X*X):=Nat.mul_assoc ..

 simp [squareStepPrice,squareBill,qCmp,qSub,qAdd,qMul,qGet,qLen,Pair.le_def,Pair.add_W,Pair.add_C,hxmul] at *
 omega

theorem square_neg_cap (X i v:Nat)(hX:3≤X)(hi:bits (i+1)≤X)(hv:bits v≤X):
 squareNegPrice i v≤squareBill X:=by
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
 simp [squareNegPrice,squareBill,qCmp,qSub,qGet,qLen,Pair.le_def,Pair.add_W,Pair.add_C] at *
 omega

theorem square_end_cap (X sig A B C:Nat)(hX:3≤X)(hs:bits sig≤X)(ha:bits A≤X)(hb:bits B≤X)(hc:bits C≤X)
 (hz:bits (C >>> sig)≤X):
 squareEndPrice sig A B C≤squareBill X:=by
 have h0:bits 0≤X:=Nat.le_trans (by decide:bits 0≤3) hX
 have ce:=cmp_cap h0 h0
 have ca:=cmp_cap ha hb
 have cz:=cmp_cap hz h0
 have sh:=shr_cap (by omega:1≤X) hc hs
 unfold squareEndPrice
 split <;> simp [squareBill,qCmp,qShr,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega


theorem square_widths (X b0 E K H G i L w a b c A B C:Nat)
 (hb:3≤b0)(hX:X=b0+2*E)(hK:bits K≤b0)
 (hi:bits (i+1)≤X)(hL:bits L≤X)
 (hG:G*G≤K)(hw:w≤K)(hc:c≤G)(hab:a+b≤G*2^E)
 (hM:w*(G*G)≤H)
 (hr:A+B+H*2^(2*E)≤K*2^(2*E))(hCr:C+H≤K):
 (∀ x∈[i+1,L,w,a,b,c,A,B,C,a*b,a*b+a*b,w*(a*b+a*b),A+w*(a*b+a*b),
 a*a,b*b,a*a+b*b,w*(a*a+b*b),B+w*(a*a+b*b),c*c,w*(c*c),C+w*(c*c)],bits x≤X) ∧
 (A+w*(a*b+a*b))+(B+w*(a*a+b*b))+(H-w*(G*G))*2^(2*E)≤K*2^(2*E) ∧
 C+w*(c*c)+(H-w*(G*G))≤K:=by
 have wide:∀ x,x≤K*2^(2*E)→bits x≤X:=by
   intro x hx; rw [hX]; exact small_room (by omega) hK hx
 have hKbig:K≤K*2^(2*E):=by
   have hm:=Nat.mul_le_mul_left K (show 1≤2^(2*E) by have:=Nat.two_pow_pos (2*E);omega)
   simpa using hm
 have hG0:G≤G*G:=Nat.le_mul_self G
 have hGp:=Nat.mul_le_mul_right (2^(2*E)) hG
 have hGp1:=Nat.mul_le_mul_right (2^E) (show G≤K by omega)
 have hGp2:K*2^E≤K*2^(2*E):=one_room
 have hp:=weighted_products hab
 have hnext:=square_budget_step hr hM hab
 have hcc:=Nat.mul_le_mul hc hc
 have hwcc:=Nat.mul_le_mul_left w hcc
 have hCn:C+w*(c*c)+(H-w*(G*G))≤K:=by omega
 refine ⟨?_,hnext,hCn⟩
 intro x hx
 simp only [List.mem_cons] at hx
 rcases hx with rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|rfl|hNil
 · exact hi
 · exact hL
 all_goals try (cases hNil)
 all_goals apply wide
 all_goals omega

#print axioms square_step
#print axioms square_neg
#print axioms square_end
#print axioms square_step_cap
#print axioms square_widths
#print axioms square_neg_cap
#print axioms square_end_cap
end LoomE4.Squares
