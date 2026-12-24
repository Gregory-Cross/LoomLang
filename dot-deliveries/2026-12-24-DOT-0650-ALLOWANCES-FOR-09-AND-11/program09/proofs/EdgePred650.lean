import WalkLoop650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

def forwardBill (B:Nat):Pair:=bill B 11 0 0 2 2 0 0 0+scale 2 (scalarBill B)
def backwardBill (B:Nat):Pair:=forwardBill B

theorem forward_call (B n u v:Nat)(xs:List Nat)(hl:xs.length=n)(hxs:∀x∈xs,bits x≤B)
 (hu:1≤u)(hun:u≤n)(hv:1≤v)(hvn:v≤n)(hn:bits n≤B)(hB:bits 6≤B):
 ∃ w,boolOut w ∧ BCall program 11 [nv xs,.nat u,.nat v] w (forwardBill B):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 have huB:=hsmall hun hn
 have hvB:=hsmall hvn hn
 have hui:u-1<xs.length:=by omega
 have hvi:v-1<xs.length:=by omega
 have huiB:=hsmall (Nat.sub_le u 1) huB
 have hviB:=hsmall (Nat.sub_le v 1) hvB
 let a:=atN xs (u-1)
 let b:=atN xs (v-1)
 have ha:=hxs a (atN_mem xs (u-1) hui)
 have hb:=hxs b (atN_mem xs (v-1) hvi)
 have hgetA:getEvent (.tuple (xs.map Value.nat)) (.nat (u-1))=(.known .getInside (2+bits (u-1)) 0,.nat a):=getN xs (u-1) hui
 have hgetB:getEvent (.tuple (xs.map Value.nat)) (.nat (v-1))=(.known .getInside (2+bits (v-1)) 0,.nat b):=getN xs (v-1) hvi
 have hEqA:=eq_call ha (show bits 1≤B from hb1)
 have hEqB:=eq_call hb (show bits 1≤B from hb1)
 by_cases h:a=1
 · refine ⟨flag (decide (b=1)),?_,?_⟩
   · by_cases h':b=1 <;> simp [boolOut,flag,h']
   ·
    apply from_call (e:=forwardBody) rfl
    apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=80)
    · simp [forwardBody,eval,args,primEvent,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,nv,hgetA,hgetB,oracleScalar,h] <;> rfl
    · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
      repeat' first | exact leR _ | exact sub_bound huB hb1 | exact sub_bound hvB hb1 | exact get_inside_bound huiB | exact get_inside_bound hviB | (simpa [flag,yes,no,truth,Value.empty,h] using hEqA) | (simpa [flag,yes,no,truth,Value.empty,h] using hEqB) | exact True.intro | apply And.intro
    · simp [flag,yes,no,truth,Value.empty] <;> rfl
    · simp [seq,emit,cons,outArgs,fixed,app,nil,forwardBill,forwardBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
 · refine ⟨yes,Or.inl rfl,?_⟩
   apply from_call (e:=forwardBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=80)
   · simp [forwardBody,eval,args,primEvent,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,nv,hgetA,hgetB,oracleScalar,h] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact sub_bound huB hb1 | exact sub_bound hvB hb1 | exact get_inside_bound huiB | exact get_inside_bound hviB | (simpa [flag,yes,no,truth,Value.empty,h] using hEqA) | exact True.intro | apply And.intro
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,forwardBill,forwardBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega

theorem backward_call (B n u v:Nat)(xs:List Nat)(hl:xs.length=n)(hxs:∀x∈xs,bits x≤B)
 (hu:1≤u)(hun:u≤n)(hv:1≤v)(hvn:v≤n)(hn:bits n≤B)(hB:bits 6≤B):
 ∃ w,boolOut w ∧ BCall program 0 [nv xs,.nat u,.nat v] w (backwardBill B):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 have huB:=hsmall hun hn
 have hvB:=hsmall hvn hn
 have hui:u-1<xs.length:=by omega
 have hvi:v-1<xs.length:=by omega
 have huiB:=hsmall (Nat.sub_le u 1) huB
 have hviB:=hsmall (Nat.sub_le v 1) hvB
 let a:=atN xs (v-1)
 let b:=atN xs (u-1)
 have ha:=hxs a (atN_mem xs (v-1) hvi)
 have hb:=hxs b (atN_mem xs (u-1) hui)
 have hgetA:getEvent (.tuple (xs.map Value.nat)) (.nat (v-1))=(.known .getInside (2+bits (v-1)) 0,.nat a):=getN xs (v-1) hvi
 have hgetB:getEvent (.tuple (xs.map Value.nat)) (.nat (u-1))=(.known .getInside (2+bits (u-1)) 0,.nat b):=getN xs (u-1) hui
 have hEqA:=eq_call ha (show bits 1≤B from hb1)
 have hEqB:=eq_call hb (show bits 1≤B from hb1)
 by_cases h:a=1
 · refine ⟨flag (decide (b=1)),?_,?_⟩
   · by_cases h':b=1 <;> simp [boolOut,flag,h']
   ·
    apply from_call (e:=backwardBody) rfl
    apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=80)
    · simp [backwardBody,eval,args,primEvent,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,nv,hgetA,hgetB,oracleScalar,h] <;> rfl
    · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
      repeat' first | exact leR _ | exact sub_bound huB hb1 | exact sub_bound hvB hb1 | exact get_inside_bound huiB | exact get_inside_bound hviB | (simpa [flag,yes,no,truth,Value.empty,h] using hEqA) | (simpa [flag,yes,no,truth,Value.empty,h] using hEqB) | exact True.intro | apply And.intro
    · simp [flag,yes,no,truth,Value.empty] <;> rfl
    · simp [seq,emit,cons,outArgs,fixed,app,nil,backwardBill,forwardBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
 · refine ⟨yes,Or.inl rfl,?_⟩
   apply from_call (e:=backwardBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=80)
   · simp [backwardBody,eval,args,primEvent,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,sub_tariff,get_tariff,nv,hgetA,hgetB,oracleScalar,h] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact sub_bound huB hb1 | exact sub_bound hvB hb1 | exact get_inside_bound huiB | exact get_inside_bound hviB | (simpa [flag,yes,no,truth,Value.empty,h] using hEqA) | exact True.intro | apply And.intro
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,backwardBill,forwardBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega

def ineqBill (B:Nat):Pair:=bill B 13 0 4 0 6 0 0 0+scalarBill B

theorem ineq_call (B M:Nat)(x y c:Nat×Nat)
 (hx:x.1≤M ∧ x.2≤M)(hy:y.1≤M ∧ y.2≤M)(hc:c.1≤M ∧ c.2≤M)
 (hM:bits (3*M)≤B)(hB:bits 6≤B):
 ∃ w,boolOut w ∧ BCall program 12 [pv x,pv y,pv c] w (ineqBill B):=by
 have hb1:1≤B:=by
  have h:bits 6=3:=by decide
  omega
 obtain ⟨x1,x2⟩:=x; obtain ⟨y1,y2⟩:=y; obtain ⟨c1,c2⟩:=c
 simp only at hx hy hc
 have h1:bits x1≤B:=hsmall (by omega) hM
 have h2:bits x2≤B:=hsmall (by omega) hM
 have h3:bits y1≤B:=hsmall (by omega) hM
 have h4:bits y2≤B:=hsmall (by omega) hM
 have h5:bits c1≤B:=hsmall (by omega) hM
 have h6:bits c2≤B:=hsmall (by omega) hM
 have h7:bits (y1+x2)≤B:=hsmall (by omega) hM
 have h8:bits (x1+c1)≤B:=hsmall (by omega) hM
 have h9:bits (y1+x2+c2)≤B:=hsmall (by omega) hM
 have h10:bits (x1+c1+y2)≤B:=hsmall (by omega) hM
 have hle:=le_call h9 h10
 refine ⟨flag (decide (y1+x2+c2≤x1+c1+y2)),?_,?_⟩
 · by_cases h:y1+x2+c2≤x1+c1+y2 <;> simp [boolOut,flag,h]
 · apply from_call (e:=ineqBody) rfl
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=100)
   · simp [ineqBody,eval,args,primEvent,analyse,findArm,truth,Value.empty,flag,yes,no,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,add_tariff,get_tariff,pv,getEvent,oracleScalar] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | exact get_inside_bound hb1 | exact add_bound h3 h2 h7 | exact add_bound h1 h5 h8 | exact add_bound h7 h6 h9 | exact add_bound h8 h4 h10 | (simpa [flag,yes,no,truth,Value.empty] using hle) | exact True.intro | apply And.intro
   · simp [flag,yes,no,truth,Value.empty] <;> rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,ineqBill,bill,scalarBill,scale,U,Q,A,S,J,L,T3,F,Pair.le_def] <;> omega
#print axioms forward_call
#print axioms backward_call
#print axioms ineq_call
end LoomE3.Walk650
