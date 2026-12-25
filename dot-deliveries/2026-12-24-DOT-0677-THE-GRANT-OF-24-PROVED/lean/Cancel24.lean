import Column24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000

def cancelEnv24 (A:List (List (Bool×Nat)))(Y:List (Bool×Nat))(g:Value)(k:Nat):List Value:=
 [signedRows A,signedList Y,g,.nat A.length,.nat k]
def cancelZeroPrice24 :Pair:=⟨3,0⟩+(compareQuote 0 0).price
def cancelStepPrice24 (i u v:Nat)(ok:Bool)(ps pd pr:Pair):Pair:=
 ⟨if ok then 26 else 21,0⟩+(compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+
 scale 2 (pickCost 0)+scale 2 (pickCost 1)+(compareQuote u v).price+ps+pd+
 (if ok then pr else ⟨0,0⟩)
theorem cancel_zero24 (A:List (List (Bool×Nat)))(Y:List (Bool×Nat))(g:Value):
 Call program 8 (cancelEnv24 A Y g 0) (truthV true) cancelZeroPrice24:=by
 refine ⟨cancelDef,cancelBody,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ ?_⟩
 rfl
theorem cancel_step24 (A:List (List (Bool×Nat)))(Y:List (Bool×Nat))(g:Value)
 (i a d u v:Nat)(ps pd pr:Pair)(flag:Bool)
 (hs:Call program 7 [g,.nat i] (pairV a d) ps)
 (hd:Call program 2 [signedRows A,signedList Y,.nat i,.nat A.length,.nat a,.nat d] (pairV u v) pd)
 (hr:Call program 8 (cancelEnv24 A Y g i) (truthV flag) pr):
 Call program 8 (cancelEnv24 A Y g (i+1)) (truthV (if u=v then flag else false))
 (cancelStepPrice24 i u v (decide (u=v)) ps pd pr):=by
 let os:=extendO NoCalls 7 [g,.nat i] (pairV a d) ps
 let od:=extendO os 2 [signedRows A,signedList Y,.nat i,.nat A.length,.nat a,.nat d] (pairV u v) pd
 let o:=extendO od 8 (cancelEnv24 A Y g i) (truthV flag) pr
 have ho:=extendO_ok (extendO_ok (extendO_ok noCalls_ok hs) hd) hr
 refine ⟨cancelDef,cancelBody,rfl,rfl,eval_sound ho _ 100 _ _ _ ?_⟩
 by_cases he:u=v
 · simp [eval,args,cancelEnv24,cancelBody,primEvent,analyse,findArm,orderOf,order,getEvent,pairV,o,od,os,extendO_hit,extendO_miss,truthV,cancelStepPrice24,pickCost,scale,he]
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.known,Quote.price,localQuote,literalQuote,callQuote] <;> omega
 · by_cases hl:u<v
   · simp [eval,args,cancelEnv24,cancelBody,primEvent,analyse,findArm,orderOf,order,getEvent,pairV,o,od,os,extendO_hit,extendO_miss,truthV,cancelStepPrice24,pickCost,scale,he,hl]
     apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.known,Quote.price,localQuote,literalQuote,callQuote] <;> omega
   · simp [eval,args,cancelEnv24,cancelBody,primEvent,analyse,findArm,orderOf,order,getEvent,pairV,o,od,os,extendO_hit,extendO_miss,truthV,cancelStepPrice24,pickCost,scale,he,hl]
     apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C,Quote.known,Quote.price,localQuote,literalQuote,callQuote] <;> omega
theorem cancel_zero_cap24 (H b:Nat)(hH:3≤H):cancelZeroPrice24≤cancelBill H b:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have hc:=cmp_cap h0 h0
 simp [cancelZeroPrice24,cancelBill,bill,Pair.le_def] at *
 omega
theorem cancel_step_cap24 (i u v H b:Nat)(ok:Bool)(ps pd pr:Pair)
 (hH:3≤H)(hi:bits (i+1)≤H)(hu:bits u≤H)(hv:bits v≤H):
 cancelStepPrice24 i u v ok ps pd pr≤cancelBill H b+ps+pd+pr:=by
 have h0:bits 0≤H:=Nat.le_trans (by decide:bits 0≤3) hH
 have h1:bits 1≤H:=Nat.le_trans (by decide:bits 1≤3) hH
 have hc:=cmp_cap hi h0
 have hs:=sub_cap hi h1
 have hc2:=cmp_cap hu hv
 cases ok <;> simp [cancelStepPrice24,cancelBill,bill,Pair.le_def,Pair.add_W,Pair.add_C,pickCost,scale,qGet] at * <;> omega
theorem cancel_budget24 (A:List (List (Bool×Nat)))(Y:List (Bool×Nat))(g:Value)
 (n k H b:Nat)(goal:Bool)(hk:k≤n)(hH:3≤H)(hkb:bits k≤H)
 (hcol:ColumnCallback24 A Y g n H b goal):
 ∃ flag p,Call program 8 [signedRows A,signedList Y,g,.nat A.length,.nat k] (truthV flag) p ∧ p≤cancelCap H b A.length k goal:=by
 induction k with
 | zero=>
   refine ⟨true,cancelZeroPrice24,cancel_zero24 A Y g,?_⟩
   simpa [cancelCap,scale] using cancel_zero_cap24 H b hH
 | succ i ih=>
   obtain ⟨a,d,u,v,ps,pd,hs,hd,hu,hv,hbudget⟩:=hcol i (by omega)
   have hi:bits i≤H:=Nat.le_trans (bits_mono (Nat.le_succ i)) hkb
   obtain ⟨flag,pr,hr,hpr⟩:=ih (by omega) hi
   let p:=cancelStepPrice24 i u v (decide (u=v)) ps pd pr
   have hactual:=cancel_step24 A Y g i a d u v ps pd pr flag hs hd hr
   refine ⟨if u=v then flag else false,p,by simpa [p,cancelEnv24] using hactual,?_⟩
   have hloc:=cancel_step_cap24 i u v H b (decide (u=v)) ps pd pr hH hkb hu hv
   simp only [p,cancelCap,scale_succ,Pair.le_def,Pair.add_W,Pair.add_C] at *
   omega
#print axioms cancel_budget24
end LoomE4.Inequalities
