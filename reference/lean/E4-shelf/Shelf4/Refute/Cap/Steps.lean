import Shelf4.Refute.Cap.Outer
import Shelf4.Refute.Cap.FollowsBudget
namespace LoomE4.RefuteCap
set_option linter.unusedVariables false
open ExactBody Caps Refute
set_option maxRecDepth 30000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def stepPrice (k p q:Nat)(r t:Pair):Pair:=
 ⟨18,0⟩+pickPrice k+pickPrice 0+pickPrice 1+(orQuote p q).price+r+t
def absentStepPrice (k:Nat)(r t:Pair):Pair:=
 ⟨18,0⟩+pickPrice k+pickPrice 0+pickPrice 1+⟨3,0⟩+r+t
theorem step_actual (T:List (List Nat))(k p q:Nat)(hints:List Nat)(said v:Value)(r t:Pair)
 (h:T[k]?=some (p::q::hints))
 (hf:Call program 1 (fEnv T k (rowV (p::q::hints)) 2 (.nat p) (.nat q)) said r)
 (hn:Call program 3 [said,tableV T,.nat k,.nat (p|||q)] v t):
 Call program 2 [tableV T,.nat k] v (stepPrice k p q r t):=by
 let a:=extendO NoCalls 1 (fEnv T k (rowV (p::q::hints)) 2 (.nat p) (.nat q)) said r
 let o:=extendO a 3 [said,tableV T,.nat k,.nat (p|||q)] v t
 have ho:=extendO_ok (extendO_ok noCalls_ok hf) hn
 have h0:=table_get_hit T k (p::q::hints) h
 have h1:=row_get_hit (p::q::hints) 0 p (by rfl)
 have h2:=row_get_hit (p::q::hints) 1 q (by rfl)
 refine Or.inl ⟨def_steps,body_steps,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,body_steps,fEnv,h0,h1,h2,primEvent,o,a,extendO_hit,extendO_miss,stepPrice,pickQuote,pickPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem step_absent (T:List (List Nat))(k:Nat)(said v:Value)(r t:Pair)
 (h:T[k]?=none)
 (hf:Call program 1 (fEnv T k Value.none 2 Value.none Value.none) said r)
 (hn:Call program 3 [said,tableV T,.nat k,Value.none] v t):
 Call program 2 [tableV T,.nat k] v (absentStepPrice k r t):=by
 let a:=extendO NoCalls 1 (fEnv T k Value.none 2 Value.none Value.none) said r
 let o:=extendO a 3 [said,tableV T,.nat k,Value.none] v t
 have ho:=extendO_ok (extendO_ok noCalls_ok hf) hn
 have h0:=table_get_miss T k h
 have h1:=absent_get 0
 have h2:=absent_get 1
 have hbor:primEvent .bor Value.none Value.none=(.known .orWrongKind 3 0,Value.none):=rfl
 refine Or.inl ⟨def_steps,body_steps,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 simp [eval,args,body_steps,fEnv,h0,h1,h2,hbor,o,a,extendO_hit,extendO_miss,absentStepPrice,pickQuote,outsideQuote,wrongPickQuote,pickPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem step_cap (B k p q:Nat)(r t:Pair)(hB:2≤B)(hk:bits k≤B)(hp:bits p≤B)(hq:bits q≤B):
 stepPrice k p q r t≤stepsBill B+r+t:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤2) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤2) hB
 have c:=or_cap hp hq
 have gk:=pick_cap hk
 have g0:=pick_cap h0
 have g1:=pick_cap h1
 simp [stepPrice,stepsBill,qBit,qGet,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
theorem absent_step_cap (B k:Nat)(r t:Pair)(hB:2≤B)(hk:bits k≤B):
 absentStepPrice k r t≤stepsBill B+r+t:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤2) hB
 have h1:bits 1≤B:=Nat.le_trans (by decide:bits 1≤2) hB
 have gk:=pick_cap hk
 have g0:=pick_cap h0
 have g1:=pick_cap h1
 simp [absentStepPrice,stepsBill,qGet,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

def tailHints (T:List (List Nat))(k:Nat):Nat:=((T.drop k).map (fun r=>r.length-2)).sum
def stepUnit (B:Nat):Pair:=stepsBill B+nextBill B
def tailCap (T:List (List Nat))(B k n:Nat):Pair:=
 scale (n+1) (stepUnit B)+scale (tailHints T k+n+1) (followBill B)
theorem tail_hints_cons (T:List (List Nat))(k a b:Nat)(hs:List Nat)(h:T[k]?=some (a::b::hs))(hk:k<T.length):
 tailHints T k=hs.length+tailHints T (k+1):=by
 have he:T[k]=a::b::hs:=by rw [List.getElem?_eq_getElem hk] at h;exact Option.some.inj h
 unfold tailHints
 rw [List.drop_eq_getElem_cons hk,he]
 simp
theorem tail_hints_end (T:List (List Nat))(k:Nat)(hk:T.length≤k):tailHints T k=0:=by
 simp [tailHints,List.drop_eq_nil_of_le hk]
def followCallback (T:List (List Nat))(B:Nat):Prop:=
 ∀ k a b hs, T[k]?=some (a::b::hs) → k<T.length→
 ∃ v r,Call program 1 (fEnv T k (rowV (a::b::hs)) 2 (.nat a) (.nat b)) v r ∧ r≤scale (hs.length+1) (followBill B)

theorem steps_budget_join (T:List (List Nat))(B k n:Nat)(hB:2≤B)(hkn:k+n=T.length)
 (hN:bits T.length≤B)(hrows:rowsOK T B)(hf:followCallback T B):
 ∃ v r,Call program 2 [tableV T,.nat k] v r ∧ r≤tailCap T B k n:=by
 have hk:bits k≤B:=Nat.le_trans (bits_mono (by omega:k≤T.length)) hN
 induction n generalizing k with
 | zero=>
   have hm:T[k]?=none:=List.getElem?_eq_none (by omega)
   let r:=missingPrice 2 k
   let t:=nextNoPrice k
   have hfc:=follows_absent T k 2 Value.none Value.none
   have hnc:=next_no T k Value.none Value.none (by simp [Value.none,yesV,option])
   have h2:bits 2≤B:=Nat.le_trans (by decide:bits 2≤2) hB
   have hrc:=missing_cap hB h2 hk
   have htc:=next_no_cap B k hk
   have hlocal:=absent_step_cap B k r t hB hk
   refine ⟨.tuple [.nat k],absentStepPrice k r t,step_absent T k _ _ r t hm hfc hnc,?_⟩
   simp [tailCap,tail_hints_end T k (by omega),scale,stepUnit,r,t,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
 | succ n ih=>
   have hkt:k<T.length:=by omega
   have hk1:bits (k+1)≤B:=Nat.le_trans (bits_mono (by omega:k+1≤T.length)) hN
   obtain ⟨a,b,hs,hrow,ha,hb⟩:=hrows k hkt
   obtain ⟨said,p,hcall,hprice⟩:=hf k a b hs hrow hkt
   have he:=tail_hints_cons T k a b hs hrow hkt
   have hshort:
       ∀ t, t≤nextBill B → stepPrice k a b p t≤tailCap T B k (n+1):=by
     intro t ht
     have hloc:=step_cap B k a b p t hB hk ha hb
     have hsmon:scale 1 (stepUnit B)≤scale (n+1+1) (stepUnit B):=scale_mono (by omega)
     have hfmon:scale (hs.length+1) (followBill B)≤scale (tailHints T k+(n+1)+1) (followBill B):=scale_mono (by omega)
     simp [tailCap,stepUnit,scale,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   by_cases hyes:said=yesV
   · subst said
     by_cases hz:a|||b=0
     · have hn:=next_end T k
       rw [←hz] at hn
       exact ⟨.nat 1,stepPrice k a b p nextEndPrice,step_actual T k a b hs yesV (.nat 1) p nextEndPrice hrow hcall hn,hshort _ (next_end_cap B hB)⟩
     · obtain ⟨v,r,hr,hbr⟩:=ih (k+1) (by omega) hk1
       let t:=nextMorePrice k (a|||b) r
       have hnc:=next_more T k (a|||b) v r hz hr
       have htc:=next_more_cap B k (a|||b) r hB hk hk1 (or_width_cap ha hb)
       have hloc:=step_cap B k a b p t hB hk ha hb
       refine ⟨v,stepPrice k a b p t,step_actual T k a b hs yesV v p t hrow hcall hnc,?_⟩
       have hEq:tailHints T k+(n+1)+1=(hs.length+1)+(tailHints T (k+1)+n+1):=by omega
       have hcapEq:tailCap T B k (n+1)=stepUnit B+scale (hs.length+1) (followBill B)+tailCap T B (k+1) n:=by
         unfold tailCap
         rw [scale_succ (n+1),hEq,scale_add (hs.length+1) (tailHints T (k+1)+n+1)]
         apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
       rw [hcapEq]
       simp [stepUnit,t,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   · let t:=nextNoPrice k
     have hnc:=next_no T k said (.nat (a|||b)) hyes
     exact ⟨.tuple [.nat k],stepPrice k a b p t,step_actual T k a b hs said (.tuple [.nat k]) p t hrow hcall hnc,hshort t (next_no_cap B k hk)⟩
end LoomE4.RefuteCap
