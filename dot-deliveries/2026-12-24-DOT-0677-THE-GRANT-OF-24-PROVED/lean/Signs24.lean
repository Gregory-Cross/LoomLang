import Start24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def relList (rs:List Nat):Value:=.tuple (rs.map rV)
def signsZeroPrice :Pair:=⟨3,0⟩+(compareQuote 0 0).price
def signsHead (i:Nat):Pair:=(compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+scale 2 (pickCost i)
def signsStop (i:Nat):Pair:=⟨10,0⟩+signsHead i
def signsNext (r T y:Nat):Nat:=if r=1 then T+y else T
def signsStep (i r T y:Nat) (tail:Pair):Pair:=
 ⟨if r=0 then 14 else if r=1 then 15 else 13,0⟩+signsHead i+
 (if r=1 then (addQuote T y).price else ⟨0,0⟩)+tail

theorem signs_zero (rs:List Nat) (ys:List (Bool×Nat)) (T:Nat):
 Call program 6 [relList rs,signedList ys,.nat 0,.nat T] (.nat T) signsZeroPrice:=by
 refine ⟨signsDef,signsBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 rfl

theorem signs_step_ok (rs:List Nat) (ys:List (Bool×Nat)) (i T:Nat) (hr:i<rs.length) (hy:i<ys.length)
 (hrtag:rs[i]<3) (hgood:rs[i]=2 ∨ ys[i].1=false)
 (z:Nat) (tail:Pair)
 (hc:Call program 6 [relList rs,signedList ys,.nat i,.nat (signsNext rs[i] T ys[i].2)] (.nat z) tail):
 Call program 6 [relList rs,signedList ys,.nat (i+1),.nat T] (.nat z) (signsStep i rs[i] T ys[i].2 tail):=by
 let o:=extendO NoCalls 6 [relList rs,signedList ys,.nat i,.nat (signsNext rs[i] T ys[i].2)] (.nat z) tail
 have ho:=extendO_ok noCalls_ok hc
 have hrg0:rs[i]?=some rs[i]:=(List.getElem?_eq_some_getElem_iff hr).2 trivial
 have hyg0:ys[i]?=some ys[i]:=(List.getElem?_eq_some_getElem_iff hy).2 trivial
 have hrg:getEvent (relList rs) (.nat i)=(.known .getInside (2+bits i) 0,rV rs[i]):=by simp [relList,getEvent,hrg0]
 have hyg:getEvent (signedList ys) (.nat i)=(.known .getInside (2+bits i) 0,sV ys[i].1 ys[i].2):=by simp [signedList,getEvent,hyg0]
 have htag:rs[i]=0∨rs[i]=1∨rs[i]=2:=by omega
 refine ⟨signsDef,signsBody,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 rcases htag with h0|h1|h2
 · have hsign:ys[i].1=false:=by rcases hgood with h|h <;> omega
   simp [eval,args,signsBody,primEvent,analyse,findArm,orderOf,order,hrg,hyg,rV,sV,h0,hsign,o,extendO_hit,signsNext,signsStep,signsHead,pickCost,scale]
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.known,Quote.price] <;> omega
 · have hsign:ys[i].1=false:=by rcases hgood with h|h <;> omega
   simp [eval,args,signsBody,primEvent,analyse,findArm,orderOf,order,hrg,hyg,rV,sV,h1,hsign,o,extendO_hit,signsNext,signsStep,signsHead,pickCost,scale]
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.known,Quote.price] <;> omega
 · simp [eval,args,signsBody,primEvent,analyse,findArm,orderOf,order,hrg,hyg,rV,sV,h2,o,extendO_hit,signsNext,signsStep,signsHead,pickCost,scale]
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.known,Quote.price] <;> omega

theorem signs_step_bad (rs:List Nat) (ys:List (Bool×Nat)) (i T:Nat) (hr:i<rs.length) (hy:i<ys.length)
 (hrtag:rs[i]<3) (hbad:rs[i]≠2) (hsgn:ys[i].1=true):
 Call program 6 [relList rs,signedList ys,.nat (i+1),.nat T] (.nat 0) (signsStop i):=by
 have hrg0:rs[i]?=some rs[i]:=(List.getElem?_eq_some_getElem_iff hr).2 trivial
 have hyg0:ys[i]?=some ys[i]:=(List.getElem?_eq_some_getElem_iff hy).2 trivial
 have hrg:getEvent (relList rs) (.nat i)=(.known .getInside (2+bits i) 0,rV rs[i]):=by simp [relList,getEvent,hrg0]
 have hyg:getEvent (signedList ys) (.nat i)=(.known .getInside (2+bits i) 0,sV ys[i].1 ys[i].2):=by simp [signedList,getEvent,hyg0]
 have htag:rs[i]=0∨rs[i]=1:=by omega
 refine ⟨signsDef,signsBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 rcases htag with h0|h1
 · simp [eval,args,signsBody,primEvent,analyse,findArm,orderOf,order,hrg,hyg,rV,sV,h0,hsgn,signsStop,signsHead,pickCost,scale]
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.known,Quote.price] <;> omega
 · simp [eval,args,signsBody,primEvent,analyse,findArm,orderOf,order,hrg,hyg,rV,sV,h1,hsgn,signsStop,signsHead,pickCost,scale]
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,localQuote,literalQuote,callQuote,Quote.known,Quote.price] <;> omega

theorem signs_zero_cap (H b:Nat) (hH:3≤H):signsZeroPrice≤signsBill H b:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have hc:=cmp_cap h0 h0
 simp [signsZeroPrice,signsBill,bill,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *;omega

theorem signs_step_cap {i r T y H b:Nat} {p:Pair} (hr:r<3) (hH:3≤H) (hi:bits (i+1)≤H)
 (hT:bits T≤H) (hy:bits y≤H) (hadd:bits (T+y)≤H):
 signsStep i r T y p≤signsBill H b+p:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) hH
 have hi0:=Nat.le_trans (bits_mono (Nat.le_succ i)) hi
 have hc:=cmp_cap hi h0
 have hs:=sub_cap hi h1
 have ha:=add_cap hT hy hadd
 have htag:r=0∨r=1∨r=2:=by omega
 rcases htag with h|h|h <;> subst r <;>
  simp [signsStep,signsHead,pickCost,scale,signsBill,bill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at * <;> omega

theorem signs_stop_cap {i H b:Nat} (hH:3≤H) (hi:bits (i+1)≤H):
 signsStop i≤signsBill H b:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) hH
 have hi0:=Nat.le_trans (bits_mono (Nat.le_succ i)) hi
 have hc:=cmp_cap hi h0
 have hs:=sub_cap hi h1
 simp [signsStop,signsHead,pickCost,scale,signsBill,bill,Pair.le_def,Pair.add_W,Pair.add_C,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *;omega

theorem signs_budget (rs:List Nat) (ys:List (Bool×Nat)) (i T H b:Nat)
 (hir:i≤rs.length) (hiy:i≤ys.length) (hR:∀ r∈rs,r<3) (hY:∀ v∈ys,bits v.2≤b)
 (hH:3≤H) (hb:1≤b) (hbH:b≤H) (hiB:bits i≤H) (hroom:T+i*2^b<2^H):
 ∃ z p, Call program 6 [relList rs,signedList ys,.nat i,.nat T] (.nat z) p ∧
 z≤T+i*2^b ∧ p≤scale (i+1) (signsBill H b):=by
 induction i generalizing T with
 | zero=>
   refine ⟨T,signsZeroPrice,signs_zero rs ys T,by simp,?_⟩
   simpa [scale] using signs_zero_cap H b hH
 | succ i ih=>
   have hiR:i<rs.length:=by omega
   have hiY:i<ys.length:=by omega
   have hrt:=hR rs[i] (List.getElem_mem hiR)
   have hyb:=hY ys[i] (List.getElem_mem hiY)
   have hiB0:=Nat.le_trans (bits_mono (Nat.le_succ i)) hiB
   have hylt:= (lt_two_pow_iff_bits_le hb).2 hyb
   have hroom0:T+i*2^b+2^b<2^H:=by rw [Nat.add_mul] at hroom;omega
   by_cases good:rs[i]=2∨ys[i].1=false
   · let next:=signsNext rs[i] T ys[i].2
     have hnext:next≤T+ys[i].2:=by simp [next,signsNext];split <;> omega
     have hrnext:next+i*2^b<2^H:=by omega
     have hri:i≤rs.length:=by omega
     have hyi:i≤ys.length:=by omega
     obtain ⟨z,p,hc,hz,hpc⟩:=ih next hri hyi hiB0 hrnext
     have hct:=signs_step_ok rs ys i T hiR hiY hrt good z p hc
     have hT:bits T≤H:=(lt_two_pow_iff_bits_le (by omega)).1 (by omega)
     have hadd:bits (T+ys[i].2)≤H:=(lt_two_pow_iff_bits_le (by omega)).1 (by omega)
     have hprec:=signs_step_cap (p:=p) (b:=b) hrt hH hiB hT (Nat.le_trans hyb hbH) hadd
     refine ⟨z,signsStep i rs[i] T ys[i].2 p,hct,?_,?_⟩
     · rw [Nat.add_mul];omega
     · rw [scale_succ];simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   · have hb0:rs[i]≠2:=fun h=>good (.inl h)
     have hb1:ys[i].1=true:=by cases hs:ys[i].1 <;> simp_all
     refine ⟨0,signsStop i,signs_step_bad rs ys i T hiR hiY hrt hb0 hb1,by omega,?_⟩
     have hp:=signs_stop_cap (b:=b) hH hiB
     rw [scale_succ];simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
#print axioms signs_budget
end LoomE4.Inequalities
