import Row24
import Signs24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def holdsEnv (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D i:Nat):List Value:=
 [signedRows A,relList R,signedList x,.nat n,.nat D,.nat i]
def holdsZeroPrice :Pair:=⟨3,0⟩+(compareQuote 0 0).price
def holdsStepPrice (i:Nat) (ok:Bool) (row tail:Pair):Pair:=
  ⟨if ok then 19 else 13,0⟩+(compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+scale 2 (pickCost i)+row+(if ok then tail else ⟨0,0⟩)

theorem holds_zero (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D:Nat):
 Call program 5 (holdsEnv A R x n D 0) (truthV true) holdsZeroPrice:=by
 refine ⟨holdsDef,holdsBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 rfl

theorem holds_step_fail (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D i:Nat)
 (ha:i<A.length) (hr:i<R.length) (p:Pair)
 (hrow:Call program 4 [signedList A[i],rV R[i],signedList x,.nat n,.nat D] (truthV false) p):
 Call program 5 (holdsEnv A R x n D (i+1)) (truthV false) (holdsStepPrice i false p ⟨0,0⟩):=by
 let o:=extendO NoCalls 4 [signedList A[i],rV R[i],signedList x,.nat n,.nat D] (truthV false) p
 have ho:=extendO_ok noCalls_ok hrow
 have hA:(A.map signedList)[i]?=some (signedList A[i]):=by rw [List.getElem?_map,(List.getElem?_eq_some_getElem_iff ha).2 trivial];rfl
 have hR:(R.map rV)[i]?=some (rV R[i]):=by rw [List.getElem?_map,(List.getElem?_eq_some_getElem_iff hr).2 trivial];rfl
 refine ⟨holdsDef,holdsBody,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,holdsEnv,holdsBody,primEvent,analyse,findArm,orderOf,order,getEvent,signedRows,relList,hA,hR,o,extendO_hit,truthV,holdsStepPrice,pickCost,scale]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.known,Quote.price,localQuote,literalQuote,callQuote] <;> omega

theorem holds_step_yes (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D i:Nat)
 (ha:i<A.length) (hr:i<R.length) (p q:Pair) (flag:Bool)
 (hrow:Call program 4 [signedList A[i],rV R[i],signedList x,.nat n,.nat D] (truthV true) p)
 (ht:Call program 5 (holdsEnv A R x n D i) (truthV flag) q):
 Call program 5 (holdsEnv A R x n D (i+1)) (truthV flag) (holdsStepPrice i true p q):=by
 let a:=extendO NoCalls 4 [signedList A[i],rV R[i],signedList x,.nat n,.nat D] (truthV true) p
 let o:=extendO a 5 (holdsEnv A R x n D i) (truthV flag) q
 have ho:=extendO_ok (extendO_ok noCalls_ok hrow) ht
 have hA:(A.map signedList)[i]?=some (signedList A[i]):=by rw [List.getElem?_map,(List.getElem?_eq_some_getElem_iff ha).2 trivial];rfl
 have hR:(R.map rV)[i]?=some (rV R[i]):=by rw [List.getElem?_map,(List.getElem?_eq_some_getElem_iff hr).2 trivial];rfl
 refine ⟨holdsDef,holdsBody,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,holdsEnv,holdsBody,primEvent,analyse,findArm,orderOf,order,getEvent,signedRows,relList,hA,hR,o,a,extendO_hit,extendO_miss,truthV,holdsStepPrice,pickCost,scale]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.known,Quote.price,localQuote,literalQuote,callQuote] <;> omega

theorem holds_zero_cap (H b:Nat) (hH:3≤H):holdsZeroPrice≤holdsBill H b:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have hc:=cmp_cap h0 h0
 simp [holdsZeroPrice,holdsBill,bill,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at *;omega

theorem holds_step_cap {i H b:Nat}{p q:Pair}{ok:Bool}(hH:3≤H) (hi:bits (i+1)≤H):
 holdsStepPrice i ok p q≤holdsBill H b+p+(if ok then q else ⟨0,0⟩):=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) hH
 have hi0:=Nat.le_trans (bits_mono (Nat.le_succ i)) hi
 have hc:=cmp_cap hi h0
 have hs:=sub_cap hi h1
 cases ok <;> simp [holdsStepPrice,holdsBill,bill,Pair.le_def,Pair.add_W,Pair.add_C,pickCost,scale,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul] at * <;> omega

theorem holds_budget (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D i H b:Nat)
 (ha:i≤A.length) (hr:i≤R.length) (hcols:∀ r∈A,n<r.length) (hrtag:∀ r∈R,r<3)
 (hxn:n≤x.length) (hA:∀ r∈A,∀ v∈r,bits v.2≤b) (hX:∀ v∈x,bits v.2≤b)
 (hD:bits D≤b) (hH:3≤H) (hb:1≤b) (hbH:2*b≤H) (hiB:bits i≤H) (hnB:bits n≤H)
 (hroom:(n+1)*2^(2*b)<2^H):
 ∃ flag p, Call program 5 (holdsEnv A R x n D i) (truthV flag) p ∧ p≤holdsCap H b i n:=by
 induction i with
 | zero =>
   refine ⟨true,holdsZeroPrice,holds_zero A R x n D,?_⟩
   simpa [holdsCap,scale] using holds_zero_cap H b hH
 | succ i ih=>
   have hai:i<A.length:=by omega
   have hri:i<R.length:=by omega
   have har:=hA A[i] (List.getElem_mem hai)
   have hrt:=hrtag R[i] (List.getElem_mem hri)
   have hnr:=hcols A[i] (List.getElem_mem hai)
   obtain ⟨flag,p,hrow,hp⟩:=row_budget A[i] x R[i] n D H b hnr hxn hrt hnB hH hb hbH har hX hD hroom
   have hiB0:=Nat.le_trans (bits_mono (Nat.le_succ i)) hiB
   cases flag with
   | false=>
     refine ⟨false,holdsStepPrice i false p ⟨0,0⟩,holds_step_fail A R x n D i hai hri p hrow,?_⟩
     have hs:=holds_step_cap (ok:=false) (p:=p) (q:=⟨0,0⟩) (b:=b) hH hiB
     unfold holdsCap;rw [scale_succ (i+1) (holdsBill H b),scale_succ i (rowCap H b n)];simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   | true=>
     obtain ⟨flag,q,hc,hq⟩:=ih (by omega) (by omega) hiB0
     refine ⟨flag,holdsStepPrice i true p q,holds_step_yes A R x n D i hai hri p q flag hrow hc,?_⟩
     have hs:=holds_step_cap (ok:=true) (p:=p) (q:=q) (b:=b) hH hiB
     unfold holdsCap at hq ⊢;rw [scale_succ (i+1) (holdsBill H b),scale_succ i (rowCap H b n)];simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
#print axioms holds_budget
end LoomE4.Inequalities
