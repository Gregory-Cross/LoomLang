import ColorScans
namespace LoomE4.Colours
open ExactBody687 Refute
set_option maxRecDepth 50000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
theorem graphStep (G:List Nat)(i a z w:Nat)(s r:Pair)
 (ha:G[i]?=some a)
 (hsym:Call program 4 (symEnv G i i) (.nat z) s)
 (hr:Call program 5 [natList G,.nat i] (.nat w) r):
 Call program 5 [natList G,.nat (i+1)] (.nat (if edgeValue a i=0 then if z=1 then w else z else 3)) (graphPrice i a z s r):=by
 let o1:=extendO eqOracle 2 [natList G,.nat i,.nat i] (.nat (edgeValue a i)) (edgePrice i i a)
 let o2:=extendO o1 4 (symEnv G i i) (.nat z) s
 let o:=extendO o2 5 [natList G,.nat i] (.nat w) r
 have ho:=extendO_ok (extendO_ok (extendO_ok eqOracle_ok (edge_call G i i a ha)) hsym) hr
 have hd:i+1-1=i:=by omega
 have h1:o 2 [natList G,.nat i,.nat i]=some (.nat (edgeValue a i),edgePrice i i a):=by simp [o,o2,o1,extendO_miss,extendO_hit]
 have h2:o 4 [natList G,.nat i,.nat i]=some (.nat z,s):=by simp [o,o2,extendO_miss,extendO_hit,symEnv]
 have hrec:o 5 [natList G,.nat i]=some (.nat w,r):=extendO_hit _ _ _ _ _
 have he0:o 0 [.case order 0 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o2,o1,extendO_miss]
 have he1:o 0 [.case order 1 .empty]=some (.nat 1,⟨1,0⟩):=by simp [o,o2,o1,extendO_miss]
 have he2:o 0 [.case order 2 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o2,o1,extendO_miss]
 simp only [order] at he0 he1 he2
 refine Or.inl ⟨def_graph,body_graph,rfl,rfl,eval_sound (o:=o) ho _ 100 _ _ _ ?_⟩
 by_cases h:edgeValue a i=0 <;> by_cases hz:z=1 <;> by_cases hz':z<1 <;>
  simp [eval,args,body_graph,hd,h1,h2,he0,he1,he2,hrec,primEvent,analyse,findArm,orderOf,order,
  option,eqNat,h,hz,hz',graphPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  try (apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega)

theorem graphStep_cap (B i a z:Nat)(s r:Pair)(hB:3≤B)(hi:bits (i+1)≤B)(ha:bits a≤B)(hz:z≤7):
 graphPrice i a z s r≤colBill B+s+r:=by
 have h0:=lit_width B 0 hB (by decide)
 have h1:=lit_width B 1 hB (by decide)
 have hI:=Nat.le_trans (bits_mono (Nat.le_succ i)) hi
 have hs:=sub_cap hi h1
 have hc:=cmp_cap hi h0
 have e1:=edge_cap B i i a hB hI hI ha
 have c1:=cmp_cap (edge_width B a i hB) h0
 have c2:=cmp_cap (eq_width B (edgeValue a i) 0 hB) h1
 have c3:=cmp_cap (lit_width B z hB hz) h1
 have c4:=cmp_cap (eq_width B z 1 hB) h1
 have pb:=pp_bound B
 by_cases h:edgeValue a i=0 <;> by_cases hz':z=1 <;>
  simp [graphPrice,h,hz',colBill,edgeBill,qCmp,qSub,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega
theorem graph_budget (G:List Nat)(i B:Nat)(hi:i≤G.length)(hB:3≤B)
 (hG:∀ x∈G,bits x≤B)(hLen:bits G.length≤B):
 ∃ z p,Call program 5 [natList G,.nat i] (.nat z) p ∧ 1≤z∧z≤7∧p≤scale ((i+1)^2) (colBill B):=by
 induction i with
 | zero=>exact ⟨1,scanZeroPrice,graphZero G,by omega,by omega,by simpa [scale] using zeroBill B hB⟩
 | succ i ih=>
   have hi':i<G.length:=by omega
   let a:=G[i]'hi'
   have ha:G[i]?=some a:=List.getElem?_eq_getElem hi'
   obtain ⟨z,s,hs,hz0,hz1,hsc⟩:=sym_budget G i i B hi' (by omega) hB hG hLen
   obtain ⟨w,r,hr,hw0,hw1,hrc⟩:=ih (by omega)
   have hc:=graphStep G i a z w s r ha hs hr
   have hp:=graphStep_cap B i a z s r hB (Nat.le_trans (bits_mono hi) hLen) (hG a (List.getElem_mem hi')) hz1
   refine ⟨_,_,hc,by split <;> (try split) <;> omega,by split <;> (try split) <;> omega,?_⟩
   have hbound:1+(i+1)+(i+1)^2≤(i+1+1)^2:=by
     simp [Nat.pow_two,Nat.add_mul,Nat.mul_add];omega
   have hcap:graphPrice i a z s r≤scale (1+(i+1)+(i+1)^2) (colBill B):=by
     rw [scale_add,scale_add]
     simp [scale,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   have hmono:=scale_mono (p:=colBill B) hbound
   rw [Pair.le_def] at hcap hmono ⊢
   omega
#print axioms graph_budget
end LoomE4.Colours
