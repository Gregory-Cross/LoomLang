import BoundedWalk650
namespace LoomE3.Walk650
open Common646 Common650 ShortestShelf
set_option maxRecDepth 50000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
def endTest (p:Nat→Site)(r t:Nat):Expr:=
 .caseOf (p 0) (.call (p 1) 8 [.len (p 2) (.loc (p 3) r),.lit (p 4) (.nat 3)]) truth
 [(0,.lit (p 5) no),(1,.caseOf (p 6) (.call (p 7) 8 [.get (p 8) (.loc (p 9) (r+1)) (.lit (p 10) (.nat 0)),.loc (p 11) (t+1)]) truth [(0,.lit (p 12) no),(1,.lit (p 13) yes)] none)] none
def endTestBill (B:Nat):Pair:=bill B 10 0 0 0 1 1 0 0+scale 2 (scalarBill B)
def endTestValue (w:Value)(v:Nat):Value:=match w with
 | .tuple [.nat c,.nat _,.nat _]=>flag (decide (c=v))
 | _=>Value.none
theorem endpoint_call (B n a b v r t:Nat)(env:List Value)(p:Nat→Site)(w:Value)
 (hw:WalkOut n a b w)(hwenv:env[r]?=some w)(htenv:env[t]?=some (.nat v))
 (hn:bits n≤B)(hv:bits v≤B)(h6:bits 6≤B):
 BExpr program env (endTest p r t) (endTestValue w v) (endTestBill B):=by
 have hB:1≤B:=by
   have h:bits 6=3:=by decide
   omega
 have h0:bits 0≤B:=hB
 have h3:bits 3≤B:=Nat.le_trans (bits_mono (by decide :3≤6)) h6
 rcases hw with he|⟨c,x,y,hc,hx,hy,he⟩
 · subst w
   have heq:=eq_none_left h3 hB
   apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=70)
   · simp [endTest,endTestValue,eval,args,oracleScalar,flag,yes,no,analyse,findArm,truth,Value.empty,Value.none,option,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,lengthEvent,tariff,Quote.known,Value.h,hwenv,U,L] <;> rfl
   · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
     repeat' first | exact leR _ | (simpa [flag,yes,no,truth,Value.empty,Value.none,option] using heq) | exact True.intro | apply And.intro
     all_goals simp [Quote.price,Quote.known,L,U,Value.h,Pair.le_def,Value.none,option] <;> omega
   · rfl
   · simp [seq,emit,cons,outArgs,fixed,app,nil,endTestBill,bill,U,Q,A,S,J,L,T3,F,scalarBill,scale,Pair.le_def,localQuote,literalQuote,callQuote,Quote.known] <;> omega
 · subst w
   have hcB:bits c≤B:=Nat.le_trans (bits_mono hc) hn
   have heq:=eq_call hcB hv
   have hlen:=eq_call h3 h3
   by_cases heqv:c=v
   all_goals
     apply from_eval (t:=tariff B) (o:=oracleScalar B) (fuel:=70)
     · simp [endTest,endTestValue,eval,args,oracleScalar,flag,yes,no,analyse,findArm,truth,Value.empty,Value.none,option,fixed,emit,cons,outArgs,app,nil,seq,loc_tariff,lit_tariff,call_tariff,lengthEvent,len_tariff,getEvent,get_tariff,hwenv,htenv,heqv] <;> rfl
     · simp only [seq,emit,cons,outArgs,fixed,app,nil,checks_append,checks_cons,checks_nil,Ask.ok]
       repeat' first | exact leR _ | exact len_bound h3 | (simpa [flag,yes,no,truth,Value.empty,heqv] using heq) | (simpa [flag,yes,no,truth,Value.empty] using hlen) | exact True.intro | apply And.intro
       all_goals simp [Quote.price,Quote.known,J,L,Pair.le_def] <;> omega
     · simp [endTestValue,flag,yes,no,truth,Value.empty,heqv] <;> rfl
     · simp [seq,emit,cons,outArgs,fixed,app,nil,endTestBill,bill,U,Q,A,S,J,L,T3,F,scalarBill,scale,Pair.le_def,localQuote,literalQuote,callQuote,Quote.known] <;> omega
#print axioms endpoint_call
end LoomE3.Walk650
