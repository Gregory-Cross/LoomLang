import ColorScans
namespace LoomE4.Colours
open ExactBody687 Refute
set_option maxRecDepth 50000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

theorem edgesStep (G C:List Nat)(I j a c d z:Nat)(r:Pair)
 (ha:G[I]?=some a)(hc:C[I]?=some c)(hd:C[j]?=some d)
 (hr:Call program 7 (edgesEnv G C I j) (.nat z) r):
 Call program 7 (edgesEnv G C I (j+1)) (.nat (if edgeValue a j=0 then z else if c=d then 4 else z)) (edgesPrice I j a c d r):=by
 let o1:=extendO eqOracle 2 [natList G,.nat I,.nat j] (.nat (edgeValue a j)) (edgePrice I j a)
 let o:=extendO o1 7 (edgesEnv G C I j) (.nat z) r
 have ho:=extendO_ok (extendO_ok eqOracle_ok (edge_call G I j a ha)) hr
 have hs:j+1-1=j:=by omega
 have h1:o 2 [natList G,.nat I,.nat j]=some (.nat (edgeValue a j),edgePrice I j a):=by simp [o,o1,extendO_miss,extendO_hit]
 have hrec:o 7 [natList G,natList C,.nat I,.nat j]=some (.nat z,r):=extendO_hit _ _ _ _ _
 have he0:o 0 [.case order 0 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have he1:o 0 [.case order 1 .empty]=some (.nat 1,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have he2:o 0 [.case order 2 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 simp only [order] at he0 he1 he2
 have hg1:=natList_get C I c hc
 have hg2:=natList_get C j d hd
 refine Or.inl ⟨def_edges,body_edges,rfl,rfl,eval_sound (o:=o) ho _ 100 _ _ _ ?_⟩
 by_cases h:edgeValue a j=0 <;> by_cases hv:c=d <;> by_cases hl:c<d <;>
  simp [eval,args,body_edges,edgesEnv,hs,h1,hrec,he0,he1,he2,hg1,hg2,primEvent,analyse,findArm,
  orderOf,order,option,eqNat,h,hv,hl,edgesPrice,pickQ,pickPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  try (apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega)

theorem edgesStep_cap (B I j a c d:Nat)(r:Pair)(hB:3≤B)(hI:bits I≤B)(hj:bits (j+1)≤B)
 (ha:bits a≤B)(hc:bits c≤B)(hd:bits d≤B):
 edgesPrice I j a c d r≤colBill B+r:=by
 have h0:=lit_width B 0 hB (by decide)
 have h1:=lit_width B 1 hB (by decide)
 have hJ:=Nat.le_trans (bits_mono (Nat.le_succ j)) hj
 have hs:=sub_cap hj h1
 have cmp1:=cmp_cap hj h0
 have e1:=edge_cap B I j a hB hI hJ ha
 have c1:=cmp_cap (edge_width B a j hB) h0
 have c2:=cmp_cap (eq_width B (edgeValue a j) 0 hB) h1
 have c3:=cmp_cap hc hd
 have c4:=cmp_cap (eq_width B c d hB) h0
 have c5:=cmp_cap (eq_width B (eqNat c d) 0 hB) h1
 have g1:=pick_cap hI
 have g2:=pick_cap hJ
 have pb:=pp_bound B
 by_cases h:edgeValue a j=0 <;> by_cases he:c=d <;>
  simp [edgesPrice,h,he,colBill,edgeBill,qCmp,qSub,qGet,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega

theorem edges_budget (G C:List Nat)(I j B:Nat)(hI:I<G.length)(hj:j≤I)(hB:3≤B)
 (hG:∀ x∈G,bits x≤B)(hC:∀ x∈C,bits x≤B)(hLen:bits G.length≤B)(hLc:C.length=G.length):
 ∃ z p,Call program 7 (edgesEnv G C I j) (.nat z) p ∧ 1≤z∧z≤7∧p≤scale (j+1) (colBill B):=by
 induction j with
 | zero=>exact ⟨1,scanZeroPrice,edgesZero G C I,by omega,by omega,by simpa [scale] using zeroBill B hB⟩
 | succ j ih=>
   have hj':j<G.length:=by omega
   have hIc:I<C.length:=by omega
   have hjc:j<C.length:=by omega
   let a:=G[I]'hI
   let c:=C[I]'hIc
   let d:=C[j]'hjc
   have ha:G[I]?=some a:=List.getElem?_eq_getElem hI
   have hc:C[I]?=some c:=List.getElem?_eq_getElem hIc
   have hd:C[j]?=some d:=List.getElem?_eq_getElem hjc
   obtain ⟨z,r,hr,hz0,hz1,hrc⟩:=ih (by omega)
   have hcall:=edgesStep G C I j a c d z r ha hc hd hr
   have hp:=edgesStep_cap B I j a c d r hB (Nat.le_trans (bits_mono (by omega)) hLen)
    (Nat.le_trans (bits_mono (by omega)) hLen) (hG a (List.getElem_mem hI))
    (hC c (List.getElem_mem hIc)) (hC d (List.getElem_mem hjc))
   refine ⟨_,_,hcall,by split <;> (try split) <;> omega,by split <;> (try split) <;> omega,?_⟩
   rw [scale_succ]
   simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

theorem colourGraphStep (G C:List Nat)(i z w:Nat)(s r:Pair)
 (he:Call program 7 (edgesEnv G C i i) (.nat z) s)
 (hr:Call program 8 [natList G,natList C,.nat i] (.nat w) r):
 Call program 8 [natList G,natList C,.nat (i+1)] (.nat (if z=1 then w else z)) (colourGraphPrice i z s r):=by
 let o1:=extendO eqOracle 7 (edgesEnv G C i i) (.nat z) s
 let o:=extendO o1 8 [natList G,natList C,.nat i] (.nat w) r
 have ho:=extendO_ok (extendO_ok eqOracle_ok he) hr
 have hd:i+1-1=i:=by omega
 have h1:o 7 [natList G,natList C,.nat i,.nat i]=some (.nat z,s):=by simp [o,o1,extendO_miss,extendO_hit,edgesEnv]
 have hrec:o 8 [natList G,natList C,.nat i]=some (.nat w,r):=extendO_hit _ _ _ _ _
 have he0:o 0 [.case order 0 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have he1:o 0 [.case order 1 .empty]=some (.nat 1,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have he2:o 0 [.case order 2 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 simp only [order] at he0 he1 he2
 refine Or.inl ⟨def_colourGraph,body_colourGraph,rfl,rfl,eval_sound (o:=o) ho _ 100 _ _ _ ?_⟩
 by_cases hz:z=1 <;> by_cases hl:z<1 <;>
  simp [eval,args,body_colourGraph,hd,h1,hrec,he0,he1,he2,primEvent,analyse,findArm,orderOf,order,
    option,eqNat,hz,hl,colourGraphPrice,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  try (apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega)
theorem colourGraphStep_cap (B i z:Nat)(s r:Pair)(hB:3≤B)(hi:bits (i+1)≤B)(hz:z≤7):
 colourGraphPrice i z s r≤colBill B+s+r:=by
 have h0:=lit_width B 0 hB (by decide)
 have h1:=lit_width B 1 hB (by decide)
 have hs:=sub_cap hi h1
 have hc:=cmp_cap hi h0
 have c1:=cmp_cap (lit_width B z hB hz) h1
 have c2:=cmp_cap (eq_width B z 1 hB) h1
 have pb:=pp_bound B
 by_cases h:z=1 <;> simp [colourGraphPrice,h,colBill,qCmp,qSub,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega

theorem colourGraph_budget (G C:List Nat)(i B:Nat)(hi:i≤G.length)(hB:3≤B)
 (hG:∀ x∈G,bits x≤B)(hC:∀ x∈C,bits x≤B)(hLen:bits G.length≤B)(hLc:C.length=G.length):
 ∃ z p,Call program 8 [natList G,natList C,.nat i] (.nat z) p ∧ 1≤z∧z≤7∧p≤scale ((i+1)^2) (colBill B):=by
 induction i with
 | zero=>exact ⟨1,scanZeroPrice,colourGraphZero G C,by omega,by omega,by simpa [scale] using zeroBill B hB⟩
 | succ i ih=>
   have hi':i<G.length:=by omega
   obtain ⟨z,s,he,hz0,hz1,hsc⟩:=edges_budget G C i i B hi' (by omega) hB hG hC hLen hLc
   obtain ⟨w,r,hr,hw0,hw1,hrc⟩:=ih (by omega)
   have hc:=colourGraphStep G C i z w s r he hr
   have hp:=colourGraphStep_cap B i z s r hB (Nat.le_trans (bits_mono hi) hLen) hz1
   refine ⟨_,_,hc,by split <;> omega,by split <;> omega,?_⟩
   have hbound:1+(i+1)+(i+1)^2≤(i+1+1)^2:=by
     simp [Nat.pow_two,Nat.add_mul,Nat.mul_add];omega
   have hcap:colourGraphPrice i z s r≤scale (1+(i+1)+(i+1)^2) (colBill B):=by
     rw [scale_add,scale_add]
     simp [scale,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
   have hmono:=scale_mono (p:=colBill B) hbound
   rw [Pair.le_def] at hcap hmono ⊢
   omega
#print axioms edges_budget
#print axioms colourGraph_budget
end LoomE4.Colours
