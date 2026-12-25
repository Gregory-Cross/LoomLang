import Shelf4.Refute.Cap.Rows
namespace LoomE4.RefuteCap
set_option linter.unusedVariables false
open ExactBody Caps Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def nextBodyYes : Expr:=(rules_next[0]'(by decide)).body
def nextBodyNo : Expr:=(rules_next[1]'(by decide)).body
def beginBodyYes : Expr:=(rules_begin[0]'(by decide)).body
theorem fit_no {v:Value}(h:v≠yesV):(Pattern.con0 ⟨"truth",2⟩ 1).fit v=none:=by
 cases v with
 | nat _=>rfl
 | tuple _=>rfl
 | case c j v=>
   cases v with
   | nat _=>rfl
   | case _ _ _=>rfl
   | tuple vs=>
     cases vs with
     | cons _ _=>rfl
     | nil=>
       simp only [Pattern.fit]
       rw [ite_eq_right]
       rintro ⟨rfl,rfl⟩
       exact h rfl
def nextNoPrice (k:Nat):Pair:=⟨1,0⟩+formPrice k
def nextEndPrice :Pair:=⟨3,0⟩+(compareQuote 0 0).price
def nextMorePrice (k c:Nat)(r:Pair):Pair:=⟨6,0⟩+(compareQuote c 0).price+(addQuote k 1).price+r
theorem next_no (T:List (List Nat))(k:Nat)(said c:Value)(hn:said≠yesV):
 Call program 3 [said,tableV T,.nat k,c] (.tuple [.nat k]) (nextNoPrice k):=by
 refine Or.inr ⟨def_next,rules_next,[said,tableV T,.nat k,c],nextBodyNo,rfl,rfl,?_,?_⟩
 · simp only [rules_next,firstMatch,fitHead,fit_no hn]
   rfl
 · exact eval_sound noCalls_ok _ 100 _ _ _ (by rfl)
theorem next_end (T:List (List Nat))(k:Nat):
 Call program 3 [yesV,tableV T,.nat k,.nat 0] (.nat 1) nextEndPrice:=by
 refine Or.inr ⟨def_next,rules_next,[tableV T,.nat k,.nat 0],nextBodyYes,rfl,rfl,rfl,?_⟩
 exact eval_sound noCalls_ok _ 100 _ _ _ (by rfl)
theorem next_more (T:List (List Nat))(k c:Nat)(v:Value)(r:Pair)(hc:c≠0)
 (hr:Call program 2 [tableV T,.nat (k+1)] v r):
 Call program 3 [yesV,tableV T,.nat k,.nat c] v (nextMorePrice k c r):=by
 let o:=extendO NoCalls 2 [tableV T,.nat (k+1)] v r
 have ho:=extendO_ok noCalls_ok hr
 refine Or.inr ⟨def_next,rules_next,[tableV T,.nat k,.nat c],nextBodyYes,rfl,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [nextBodyYes,rules_next,eval,args,primEvent,analyse,findArm,orderOf,order,hc,o,extendO_hit,nextMorePrice,Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem next_no_cap (B k:Nat)(hk:bits k≤B):nextNoPrice k≤nextBill B:=by
 have h:=form_cap hk
 simp [nextNoPrice,nextBill,qTuple,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem next_end_cap (B:Nat)(hB:2≤B):nextEndPrice≤nextBill B:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤2) hB
 have h:=cmp_cap h0 h0
 simp [nextEndPrice,nextBill,qCmp,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem next_more_cap (B k c:Nat)(r:Pair)(hB:2≤B)(hk:bits k≤B)(hk1:bits (k+1)≤B)(hc:bits c≤B):
 nextMorePrice k c r≤nextBill B+r:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤2) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤2) hB
 have hcmp:=cmp_cap hc h0
 have hadd:=add_cap hk h1 hk1
 simp [nextMorePrice,nextBill,qCmp,qAdd,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

def beginPrice (r:Pair):Pair:=⟨3,0⟩+r
theorem begin_yes (T:List (List Nat))(m:Nat)(v:Value)(r:Pair)
 (hr:Call program 2 [tableV T,.nat m] v r):
 Call program 4 [yesV,tableV T,.nat m] v (beginPrice r):=by
 let o:=extendO NoCalls 2 [tableV T,.nat m] v r
 have ho:=extendO_ok noCalls_ok hr
 refine Or.inr ⟨def_begin,rules_begin,[tableV T,.nat m],beginBodyYes,rfl,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [beginBodyYes,rules_begin,eval,args,o,extendO_hit,beginPrice,localQuote,callQuote,Quote.price,Quote.known] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

def mainPrice (p r:Pair):Pair:=⟨12,0⟩+lenPrice 2+(compareQuote 2 2).price+
 scale 2 (pickPrice 0)+scale 2 (pickPrice 1)+p+r
theorem main_yes (T:List (List Nat))(m:Nat)(v:Value)(p r:Pair)
 (hc:Call program 0 [tableV T,.nat m] yesV p)
 (hb:Call program 4 [yesV,tableV T,.nat m] v r):
 Returns program (inputV T m) v (entryQuote.price+mainPrice p r):=by
 let a:=extendO NoCalls 0 [tableV T,.nat m] yesV p
 let o:=extendO a 4 [yesV,tableV T,.nat m] v r
 have ho:=extendO_ok (extendO_ok noCalls_ok hc) hb
 apply program_returns_whole (d:=def_main) (e:=body_main) rfl rfl
 apply eval_sound ho _ 100 _ _ _
 simp [inputV,eval,args,body_main,primEvent,analyse,findArm,orderOf,order,lengthEvent,getEvent,Value.h,o,a,extendO_hit,extendO_miss,mainPrice,pickPrice,lenPrice,scale] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;> omega

theorem main_cap (B:Nat)(p r:Pair)(hB:2≤B):
 entryQuote.price+mainPrice p (beginPrice r)≤frontBill B+p+r:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤2) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤2) hB
 have h2:bits 2≤B:=Nat.le_trans (by decide:bits 2≤2) hB
 have c:=cmp_cap h2 h2
 have g0:=pick_cap h0
 have g1:=pick_cap h1
 have len:=len_cap h2
 simp [mainPrice,beginPrice,frontBill,scale,entryQuote,Quote.known,Quote.price,qCmp,qGet,qLen,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
end LoomE4.RefuteCap
