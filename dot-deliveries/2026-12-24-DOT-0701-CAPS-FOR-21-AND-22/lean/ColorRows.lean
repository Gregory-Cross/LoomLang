import ColorCore
namespace LoomE4.Colours
open Refute ExactBody687
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

def baseScanPrice :Pair:=⟨3,0⟩+(compareQuote 0 0).price
theorem baseScan_cap (B:Nat)(hB:3≤B):baseScanPrice≤colBill B:=by
 have c:=cmp_cap (lit_width B 0 hB (by omega)) (lit_width B 0 hB (by omega))
 have hp:=pp_bound B
 simp [baseScanPrice,colBill,qCmp,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

def rowStepPrice (i N a:Nat)(r:Pair):Pair:=
 let f:=if a>>>N=0 then 1 else 3
 ⟨if a>>>N=0 then 29 else 26,0⟩+
 (compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+
 scale 3 (pickPrice i)+(compareQuote a a).price+(compareQuote 1 1).price+
 (shrQuote a N).price+(compareQuote (a>>>N) 0).price+
 (compareQuote (eqNat (a>>>N) 0) 1).price+
 (compareQuote f 1).price+(compareQuote (eqNat f 1) 1).price+r

theorem rows_zero (G:List Nat)(N:Nat):
 Call program 3 [natList G,.nat N,.nat 0] (.nat 1) baseScanPrice:=by
 exact Or.inl ⟨def_rows,body_rows,rfl,rfl,eval_sound eqOracle_ok _ 100 _ _ _ (by rfl)⟩

theorem rows_step (G:List Nat)(N i a z:Nat)(r:Pair)(hg:G[i]?=some a)
 (h:a>>>N=0)(hr:Call program 3 [natList G,.nat N,.nat i] (.nat z) r):
 Call program 3 [natList G,.nat N,.nat (i+1)] (.nat z) (rowStepPrice i N a r):=by
 let o:=extendO eqOracle 3 [natList G,.nat N,.nat i] (.nat z) r
 have ho:=extendO_ok eqOracle_ok hr
 have hs:i+1-1=i:=by omega
 have hh:=natList_get G i a hg
 have e0:=eqOrder0
 have e1:=eqOrder1
 have e2:=eqOrder2
 have l0:=ltOrder0
 have l1:=ltOrder1
 have l2:=ltOrder2
 simp only [order,Value.empty] at e0 e1 e2 l0 l1 l2
 refine Or.inl ⟨def_rows,body_rows,rfl,rfl,eval_sound (o:=o) ho _ 120 _ _ _ ?_⟩
 simp [eval,args,body_rows,hs,hh,primEvent,analyse,findArm,e0,e1,e2,l0,l1,l2,o,extendO_hit,extendO_miss,orderOf,order,option,Value.empty,h,eqNat,rowStepPrice,pickPrice,pickQ,scale,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem rows_bad (G:List Nat)(N i a:Nat)(hg:G[i]?=some a)(h:a>>>N≠0):
 Call program 3 [natList G,.nat N,.nat (i+1)] (.nat 3) (rowStepPrice i N a ⟨0,0⟩):=by
 have hs:i+1-1=i:=by omega
 have hh:=natList_get G i a hg
 have e0:=eqOrder0
 have e1:=eqOrder1
 have e2:=eqOrder2
 have l0:=ltOrder0
 have l1:=ltOrder1
 have l2:=ltOrder2
 simp only [order,Value.empty] at e0 e1 e2 l0 l1 l2
 refine Or.inl ⟨def_rows,body_rows,rfl,rfl,eval_sound eqOracle_ok _ 120 _ _ _ ?_⟩
 simp [eval,args,body_rows,hs,hh,primEvent,analyse,findArm,e0,e1,e2,l0,l1,l2,orderOf,order,option,Value.empty,h,eqNat,rowStepPrice,pickPrice,pickQ,scale,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem rowStep_cap (B i N a:Nat)(r:Pair)(hB:3≤B)(hi:bits (i+1)≤B)(hn:bits N≤B)(ha:bits a≤B):
 rowStepPrice i N a r≤colBill B+r:=by
 have w0:=lit_width B 0 hB (by omega)
 have w1:=lit_width B 1 hB (by omega)
 have w3:=lit_width B 3 hB (by omega)
 have ws:bits (a>>>N)≤B:=Nat.le_trans (bits_mono (Nat.shiftRight_le a N)) ha
 have ci:=cmp_cap hi w0
 have su:=sub_cap hi w1
 have gg:=pick_cap (Nat.le_trans (bits_mono (Nat.le_succ i)) hi)
 have ca:=cmp_cap ha ha
 have c1:=cmp_cap w1 w1
 have c0:=cmp_cap ws w0
 have sh:=shr_cap21 (by omega) ha hn
 have c01:=cmp_cap w0 w1
 have c31:=cmp_cap w3 w1
 have pp:=pp_bound B
 by_cases hz:a>>>N=0 <;>
 simp [rowStepPrice,colBill,qCmp,qSub,qShr21,qGet,scale,eqNat,hz,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega

theorem rows_budget (G:List Nat)(N i B:Nat)(hi:i≤G.length)(hB:3≤B)
 (hG:∀ x∈G,bits x≤B)(hLen:bits G.length≤B)(hN:bits N≤B):
 ∃ z p,Call program 3 [natList G,.nat N,.nat i] (.nat z) p ∧
 1≤z∧z≤7∧p≤scale (i+1) (colBill B):=by
 induction i with
 | zero=>exact ⟨1,baseScanPrice,rows_zero G N,by omega,by omega,by simpa [scale] using baseScan_cap B hB⟩
 | succ i ih=>
   have hlt:i<G.length:=by omega
   let a:=G[i]'hlt
   have hg:G[i]?=some a:=by rw[List.getElem?_eq_getElem hlt]
   have ha:=hG a (List.getElem_mem hlt)
   have hiw:=Nat.le_trans (bits_mono hi) hLen
   by_cases h:a>>>N=0
   · obtain ⟨z,r,hr,hz,hz7,hpc⟩:=ih (by omega)
     have hc:=rowStep_cap B i N a r hB hiw hN ha
     refine ⟨z,rowStepPrice i N a r,rows_step G N i a z r hg h hr,hz,hz7,?_⟩
     rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   · refine ⟨3,rowStepPrice i N a ⟨0,0⟩,rows_bad G N i a hg h,by omega,by omega,?_⟩
     have hc:=rowStep_cap B i N a ⟨0,0⟩ hB hiw hN ha
     rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

def memberStepPrice (i K a:Nat)(r:Pair):Pair:=
 ⟨if a<K then 20 else 17,0⟩+
 (compareQuote (i+1) 0).price+(subQuote (i+1) 1).price+pickPrice i+
 (compareQuote a a).price+(compareQuote 1 1).price+
 (compareQuote a K).price+(compareQuote (ltNat a K) 1).price+r
theorem memberStep_cap (B i K a:Nat)(r:Pair)(hB:3≤B)(hi:bits (i+1)≤B)(hk:bits K≤B)(ha:bits a≤B):
 memberStepPrice i K a r≤colBill B+r:=by
 have w0:=lit_width B 0 hB (by omega)
 have w1:=lit_width B 1 hB (by omega)
 have ci:=cmp_cap hi w0
 have su:=sub_cap hi w1
 have gg:=pick_cap (Nat.le_trans (bits_mono (Nat.le_succ i)) hi)
 have ca:=cmp_cap ha ha
 have c1:=cmp_cap w1 w1
 have ck:=cmp_cap ha hk
 have c01:=cmp_cap w0 w1
 have pp:=pp_bound B
 by_cases hz:a<K <;>
 simp [memberStepPrice,colBill,qCmp,qSub,qGet,ltNat,hz,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega

theorem colours_zero (G:List Nat)(K:Nat):
 Call program 6 [natList G,.nat K,.nat 0] (.nat 1) baseScanPrice:=by
 exact Or.inl ⟨def_colours,body_colours,rfl,rfl,eval_sound eqOracle_ok _ 100 _ _ _ (by rfl)⟩

theorem colours_step (G:List Nat)(K i a z:Nat)(r:Pair)(hg:G[i]?=some a)
 (h:a<K)(hr:Call program 6 [natList G,.nat K,.nat i] (.nat z) r):
 Call program 6 [natList G,.nat K,.nat (i+1)] (.nat z) (memberStepPrice i K a r):=by
 let o:=extendO eqOracle 6 [natList G,.nat K,.nat i] (.nat z) r
 have ho:=extendO_ok eqOracle_ok hr
 have hs:i+1-1=i:=by omega
 have hh:=natList_get G i a hg
 have e0:=eqOrder0
 have e1:=eqOrder1
 have e2:=eqOrder2
 have l0:=ltOrder0
 have l1:=ltOrder1
 have l2:=ltOrder2
 simp only [order,Value.empty] at e0 e1 e2 l0 l1 l2
 refine Or.inl ⟨def_colours,body_colours,rfl,rfl,eval_sound (o:=o) ho _ 120 _ _ _ ?_⟩
 simp [eval,args,body_colours,hs,hh,primEvent,analyse,findArm,e0,e1,e2,l0,l1,l2,o,extendO_hit,extendO_miss,orderOf,order,option,Value.empty,h,Nat.ne_of_lt h,ltNat,memberStepPrice,pickPrice,pickQ,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem colours_bad (G:List Nat)(K i a:Nat)(hg:G[i]?=some a)(h:¬a<K):
 Call program 6 [natList G,.nat K,.nat (i+1)] (.nat 4) (memberStepPrice i K a ⟨0,0⟩):=by
 have hs:i+1-1=i:=by omega
 have hh:=natList_get G i a hg
 have e0:=eqOrder0
 have e1:=eqOrder1
 have e2:=eqOrder2
 have l0:=ltOrder0
 have l1:=ltOrder1
 have l2:=ltOrder2
 simp only [order,Value.empty] at e0 e1 e2 l0 l1 l2
 refine Or.inl ⟨def_colours,body_colours,rfl,rfl,eval_sound eqOracle_ok _ 120 _ _ _ ?_⟩
 by_cases he:a=K <;>
 simp [eval,args,body_colours,hs,hh,primEvent,analyse,findArm,e0,e1,e2,l0,l1,l2,orderOf,order,option,Value.empty,h,he,ltNat,memberStepPrice,pickPrice,pickQ,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem colours_budget (G:List Nat)(K i B:Nat)(hi:i≤G.length)(hB:3≤B)
 (hG:∀ x∈G,bits x≤B)(hLen:bits G.length≤B)(hK:bits K≤B):
 ∃ z p,Call program 6 [natList G,.nat K,.nat i] (.nat z) p ∧
 1≤z∧z≤7∧p≤scale (i+1) (colBill B):=by
 induction i with
 | zero=>exact ⟨1,baseScanPrice,colours_zero G K,by omega,by omega,by simpa [scale] using baseScan_cap B hB⟩
 | succ i ih=>
   have hlt:i<G.length:=by omega
   let a:=G[i]'hlt
   have hg:G[i]?=some a:=by rw[List.getElem?_eq_getElem hlt]
   have ha:=hG a (List.getElem_mem hlt)
   have hiw:=Nat.le_trans (bits_mono hi) hLen
   by_cases h:a<K
   · obtain ⟨z,r,hr,hz,hz7,hpc⟩:=ih (by omega)
     have hc:=memberStep_cap B i K a r hB hiw hK ha
     refine ⟨z,memberStepPrice i K a r,colours_step G K i a z r hg h hr,hz,hz7,?_⟩
     rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   · refine ⟨4,memberStepPrice i K a ⟨0,0⟩,colours_bad G K i a hg h,by omega,by omega,?_⟩
     have hc:=memberStep_cap B i K a ⟨0,0⟩ hB hiw hK ha
     rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

theorem cliqueMembers_zero (G:List Nat)(K:Nat):
 Call program 9 [natList G,.nat K,.nat 0] (.nat 1) baseScanPrice:=by
 exact Or.inl ⟨def_cliqueMembers,body_cliqueMembers,rfl,rfl,eval_sound eqOracle_ok _ 100 _ _ _ (by rfl)⟩

theorem cliqueMembers_step (G:List Nat)(K i a z:Nat)(r:Pair)(hg:G[i]?=some a)
 (h:a<K)(hr:Call program 9 [natList G,.nat K,.nat i] (.nat z) r):
 Call program 9 [natList G,.nat K,.nat (i+1)] (.nat z) (memberStepPrice i K a r):=by
 let o:=extendO eqOracle 9 [natList G,.nat K,.nat i] (.nat z) r
 have ho:=extendO_ok eqOracle_ok hr
 have hs:i+1-1=i:=by omega
 have hh:=natList_get G i a hg
 have e0:=eqOrder0
 have e1:=eqOrder1
 have e2:=eqOrder2
 have l0:=ltOrder0
 have l1:=ltOrder1
 have l2:=ltOrder2
 simp only [order,Value.empty] at e0 e1 e2 l0 l1 l2
 refine Or.inl ⟨def_cliqueMembers,body_cliqueMembers,rfl,rfl,eval_sound (o:=o) ho _ 120 _ _ _ ?_⟩
 simp [eval,args,body_cliqueMembers,hs,hh,primEvent,analyse,findArm,e0,e1,e2,l0,l1,l2,o,extendO_hit,extendO_miss,orderOf,order,option,Value.empty,h,Nat.ne_of_lt h,ltNat,memberStepPrice,pickPrice,pickQ,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem cliqueMembers_bad (G:List Nat)(K i a:Nat)(hg:G[i]?=some a)(h:¬a<K):
 Call program 9 [natList G,.nat K,.nat (i+1)] (.nat 5) (memberStepPrice i K a ⟨0,0⟩):=by
 have hs:i+1-1=i:=by omega
 have hh:=natList_get G i a hg
 have e0:=eqOrder0
 have e1:=eqOrder1
 have e2:=eqOrder2
 have l0:=ltOrder0
 have l1:=ltOrder1
 have l2:=ltOrder2
 simp only [order,Value.empty] at e0 e1 e2 l0 l1 l2
 refine Or.inl ⟨def_cliqueMembers,body_cliqueMembers,rfl,rfl,eval_sound eqOracle_ok _ 120 _ _ _ ?_⟩
 by_cases he:a=K <;>
 simp [eval,args,body_cliqueMembers,hs,hh,primEvent,analyse,findArm,e0,e1,e2,l0,l1,l2,orderOf,order,option,Value.empty,h,he,ltNat,memberStepPrice,pickPrice,pickQ,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
   apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega

theorem cliqueMembers_budget (G:List Nat)(K i B:Nat)(hi:i≤G.length)(hB:3≤B)
 (hG:∀ x∈G,bits x≤B)(hLen:bits G.length≤B)(hK:bits K≤B):
 ∃ z p,Call program 9 [natList G,.nat K,.nat i] (.nat z) p ∧
 1≤z∧z≤7∧p≤scale (i+1) (colBill B):=by
 induction i with
 | zero=>exact ⟨1,baseScanPrice,cliqueMembers_zero G K,by omega,by omega,by simpa [scale] using baseScan_cap B hB⟩
 | succ i ih=>
   have hlt:i<G.length:=by omega
   let a:=G[i]'hlt
   have hg:G[i]?=some a:=by rw[List.getElem?_eq_getElem hlt]
   have ha:=hG a (List.getElem_mem hlt)
   have hiw:=Nat.le_trans (bits_mono hi) hLen
   by_cases h:a<K
   · obtain ⟨z,r,hr,hz,hz7,hpc⟩:=ih (by omega)
     have hc:=memberStep_cap B i K a r hB hiw hK ha
     refine ⟨z,memberStepPrice i K a r,cliqueMembers_step G K i a z r hg h hr,hz,hz7,?_⟩
     rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   · refine ⟨5,memberStepPrice i K a ⟨0,0⟩,cliqueMembers_bad G K i a hg h,by omega,by omega,?_⟩
     have hc:=memberStep_cap B i K a ⟨0,0⟩ hB hiw hK ha
     rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

#print axioms rows_budget
#print axioms colours_budget
#print axioms cliqueMembers_budget
end LoomE4.Colours
