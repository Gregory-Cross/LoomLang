import Holds24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def pointEnv (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D m:Nat):List Value:=
 [signedRows A,relList R,.nat n,.nat m,signedList x,.nat D]
def lenCost (l:Nat):Pair:=⟨bits l+1,bits l⟩
def pointShapePrice (l n:Nat):Pair:=⟨3,0⟩+lenCost l+(compareQuote l n).price
def pointZeroPrice (n:Nat):Pair:=⟨5,0⟩+lenCost n+(compareQuote n n).price+(compareQuote 0 0).price
def pointYesPrice (n D:Nat) (p:Pair):Pair:=⟨11,0⟩+lenCost n+(compareQuote n n).price+(compareQuote D 0).price+p

theorem point_badshape (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D m:Nat) (h:x.length≠n):
 Call program 11 (pointEnv A R x n D m) (truthV false) (pointShapePrice x.length n):=by
 refine ⟨pointDef,pointBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 by_cases hlt:x.length<n <;>
  simp [eval,args,pointEnv,pointBody,signedList,lengthEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,hlt,pointShapePrice,lenCost] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega
theorem point_zero (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n m:Nat) (h:x.length=n):
 Call program 11 (pointEnv A R x n 0 m) (truthV false) (pointZeroPrice n):=by
 refine ⟨pointDef,pointBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 simp [eval,args,pointEnv,pointBody,signedList,lengthEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,pointZeroPrice,lenCost]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega
theorem point_pos (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D m:Nat)
 (h:x.length=n) (hD:0<D) (flag:Bool) (p:Pair)
 (hc:Call program 5 (holdsEnv A R x n D m) (truthV flag) p):
 Call program 11 (pointEnv A R x n D m) (truthV flag) (pointYesPrice n D p):=by
 let o:=extendO NoCalls 5 (holdsEnv A R x n D m) (truthV flag) p
 have ho:=extendO_ok noCalls_ok hc
 have hnz:D≠0:=by omega
 refine ⟨pointDef,pointBody,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,pointEnv,pointBody,signedList,lengthEvent,primEvent,analyse,findArm,orderOf,order,truthV,h,hD,hnz,o,holdsEnv,extendO_hit,pointYesPrice,lenCost]
 apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega

theorem point_budget (A:List (List (Bool×Nat))) (R:List Nat) (x:List (Bool×Nat)) (n D m H b:Nat)
 (ha:m≤A.length) (hr:m≤R.length) (hcols:∀ r∈A,n<r.length) (hrtag:∀ r∈R,r<3)
 (hA:∀ r∈A,∀ v∈r,bits v.2≤b) (hX:∀ v∈x,bits v.2≤b)
 (hD:bits D≤b) (hH:3≤H) (hb:1≤b) (hbH:2*b≤H) (hmB:bits m≤H) (hnB:bits n≤H)
 (hxB:bits x.length≤H) (hroom:(n+1)*2^(2*b)<2^H):
 ∃ flag p, Call program 11 (pointEnv A R x n D m) (truthV flag) p ∧ p≤pointCap H b m n:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) hH
 have hlen:=cmp_cap hxB hnB
 have hdB:bits D≤H:=by omega
 have hd0:=cmp_cap hdB h0
 by_cases hshape:x.length=n
 · by_cases hD0:D=0
   · subst D
     refine ⟨false,pointZeroPrice n,point_zero A R x n m hshape,?_⟩
     have hc:=cmp_cap hnB hnB
     have hz:=cmp_cap h0 h0
     simp [pointZeroPrice,lenCost,pointCap,pointBill,bill,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at *;omega
   · obtain ⟨flag,p,hp,hbp⟩:=holds_budget A R x n D m H b ha hr hcols hrtag (by omega) hA hX hD hH hb hbH hmB hnB hroom
     refine ⟨flag,pointYesPrice n D p,point_pos A R x n D m hshape (by omega) flag p hp,?_⟩
     have hc:=cmp_cap hnB hnB
     simp [pointYesPrice,lenCost,pointCap,pointBill,bill,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at *;omega
 · refine ⟨false,pointShapePrice x.length n,point_badshape A R x n D m hshape,?_⟩
   simp [pointShapePrice,lenCost,pointCap,pointBill,bill,Pair.le_def,qGet,qLen,qTuple,qCase,qCmp,qAdd,qSub,qMul,Pair.add_W,Pair.add_C] at *;omega
#print axioms point_budget
end LoomE4.Inequalities
