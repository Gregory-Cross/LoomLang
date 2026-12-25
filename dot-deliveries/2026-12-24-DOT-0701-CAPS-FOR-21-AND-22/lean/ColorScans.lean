import ColorCore
namespace LoomE4.Colours
open ExactBody687 Refute
set_option maxRecDepth 50000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false

def symEnv (G:List Nat)(I j:Nat):List Value:=[natList G,.nat I,.nat j]
def edgesEnv (G C:List Nat)(I j:Nat):List Value:=[natList G,natList C,.nat I,.nat j]

def scanZeroPrice:Pair:=⟨3,0⟩+(compareQuote 0 0).price
theorem zeroBill (B:Nat)(hB:3≤B):scanZeroPrice≤colBill B:=by
 have h0:bits 0≤B:=Nat.le_trans (by decide:bits 0≤3) hB
 have hc:=cmp_cap h0 h0
 have pb:=pp_bound B
 simp [scanZeroPrice,colBill,qCmp,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega

theorem symZero (G:List Nat)(I:Nat):Call program 4 (symEnv G I 0) (.nat 1) scanZeroPrice:=by
 exact Or.inl ⟨def_sym,body_sym,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ (by rfl)⟩
theorem graphZero (G:List Nat):Call program 5 [natList G,.nat 0] (.nat 1) scanZeroPrice:=by
 exact Or.inl ⟨def_graph,body_graph,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ (by rfl)⟩
theorem edgesZero (G C:List Nat)(I:Nat):Call program 7 (edgesEnv G C I 0) (.nat 1) scanZeroPrice:=by
 exact Or.inl ⟨def_edges,body_edges,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ (by rfl)⟩
theorem colourGraphZero (G C:List Nat):Call program 8 [natList G,natList C,.nat 0] (.nat 1) scanZeroPrice:=by
 exact Or.inl ⟨def_colourGraph,body_colourGraph,rfl,rfl,eval_sound noCalls_ok _ 100 _ _ _ (by rfl)⟩

-- Exact local prices include nested helper bodies + call events but exclude
-- the subordinated recurrence price carried in r.
def symPrice (I j a b:Nat)(r:Pair):Pair:=
 let u:=edgeValue a j
 let v:=edgeValue b I
 ⟨if u=v then 20 else 17,0⟩+(compareQuote (j+1) 0).price+
 (subQuote (j+1) 1).price+edgePrice I j a+edgePrice j I b+
 (compareQuote u v).price+(compareQuote (eqNat u v) 1).price+(if u=v then r else ⟨0,0⟩)

def graphPrice (i a z:Nat)(symP r:Pair):Pair:=
 let u:=edgeValue a i
 ⟨if u=0 then if z=1 then 25 else 23 else 14,0⟩+(compareQuote (i+1) 0).price+
 (subQuote (i+1) 1).price+edgePrice i i a+(compareQuote u 0).price+(compareQuote (eqNat u 0) 1).price+
 (if u=0 then symP+(compareQuote z 1).price+(compareQuote (eqNat z 1) 1).price+(if z=1 then r else ⟨0,0⟩) else ⟨0,0⟩)
def edgesPrice (I j a c d:Nat)(r:Pair):Pair:=
 let u:=edgeValue a j
 ⟨if u=0 then 18 else if c=d then 24 else 28,0⟩+(compareQuote (j+1) 0).price+
 (subQuote (j+1) 1).price+edgePrice I j a+(compareQuote u 0).price+(compareQuote (eqNat u 0) 1).price+
 (if u=0 then r else pickPrice I+pickPrice j+(compareQuote c d).price+(compareQuote (eqNat c d) 0).price+
   (compareQuote (eqNat (eqNat c d) 0) 1).price+(if c=d then ⟨0,0⟩ else r))
def colourGraphPrice (i z:Nat)(edgeP r:Pair):Pair:=
 ⟨if z=1 then 19 else 16,0⟩+(compareQuote (i+1) 0).price+
 (subQuote (i+1) 1).price+edgeP+(compareQuote z 1).price+(compareQuote (eqNat z 1) 1).price+
 (if z=1 then r else ⟨0,0⟩)

theorem edge_width (B a j:Nat)(hB:3≤B):bits (edgeValue a j)≤B:=
 lit_width B _ hB (by have hh:edgeValue a j≤1:=Nat.and_le_right;omega)
theorem eq_width (B a b:Nat)(hB:3≤B):bits (eqNat a b)≤B:=
 lit_width B _ hB (by unfold eqNat;split <;> omega)

theorem symStep (G:List Nat)(I j a b z:Nat)(r:Pair)
 (ha:G[I]?=some a)(hb:G[j]?=some b)(hne:j≠I)
 (hr:Call program 4 (symEnv G I j) (.nat z) r):
 Call program 4 (symEnv G I (j+1)) (.nat (if edgeValue a j=edgeValue b I then z else 3)) (symPrice I j a b r):=by
 let u:=edgeValue a j
 let v:=edgeValue b I
 let o1:=extendO eqOracle 2 [natList G,.nat I,.nat j] (.nat u) (edgePrice I j a)
 let o2:=extendO o1 2 [natList G,.nat j,.nat I] (.nat v) (edgePrice j I b)
 let o:=extendO o2 4 (symEnv G I j) (.nat z) r
 have ho:=extendO_ok (extendO_ok (extendO_ok eqOracle_ok (edge_call G I j a ha)) (edge_call G j I b hb)) hr
 have hs:j+1-1=j:=by omega
 have hne':I≠j:=Ne.symm hne
 have h1:o 2 [natList G,.nat I,.nat j]=some (.nat (edgeValue a j),edgePrice I j a):=by
   simp [o,o2,o1,extendO,hs,hne',hne,u,v]
 have h2:o 2 [natList G,.nat j,.nat I]=some (.nat (edgeValue b I),edgePrice j I b):=by
   simp [o,o2,o1,extendO,hs,hne',hne,u,v]
 have heq (x y:Nat):o 0 [orderOf x y]=some (.nat (eqNat x y),⟨1,0⟩):=by
   simp [o,o2,o1,extendO_miss]
 have he0:o 0 [.case order 0 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o2,o1,extendO_miss]
 have he1:o 0 [.case order 1 .empty]=some (.nat 1,⟨1,0⟩):=by simp [o,o2,o1,extendO_miss]
 have he2:o 0 [.case order 2 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o2,o1,extendO_miss]
 simp only [order] at he0 he1 he2
 have hrec:o 4 [natList G,.nat I,.nat j]=some (.nat z,r):=extendO_hit _ _ _ _ _
 refine Or.inl ⟨def_sym,body_sym,rfl,rfl,eval_sound (o:=o) ho _ 100 _ _ _ ?_⟩
 by_cases h:edgeValue a j=edgeValue b I <;> by_cases hh:edgeValue a j<edgeValue b I <;>
  simp [eval,args,body_sym,symEnv,hs,h1,h2,heq,he0,he1,he2,hrec,primEvent,analyse,findArm,
    orderOf,order,option,eqNat,h,hh,symPrice,
    Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  try (apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega)

theorem symStep_cap (B I j a b:Nat)(r:Pair)(hB:3≤B)(hI:bits I≤B)(hj:bits (j+1)≤B)(ha:bits a≤B)(hb:bits b≤B):
 symPrice I j a b r≤colBill B+r:=by
 have h0:=lit_width B 0 hB (by decide)
 have h1:=lit_width B 1 hB (by decide)
 have hs:=sub_cap hj h1
 have hc:=cmp_cap hj h0
 have hJ:=Nat.le_trans (bits_mono (Nat.le_succ j)) hj
 have e1:=edge_cap B I j a hB hI hJ ha
 have e2:=edge_cap B j I b hB hJ hI hb
 have c1:=cmp_cap (edge_width B a j hB) (edge_width B b I hB)
 have c2:=cmp_cap (eq_width B (edgeValue a j) (edgeValue b I) hB) h1
 have pb:=pp_bound B
 by_cases h:edgeValue a j=edgeValue b I <;> simp [symPrice,h] at *
 all_goals simp [colBill,edgeBill,qCmp,qSub,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega

theorem sym_budget (G:List Nat)(I j B:Nat)(hI:I<G.length)(hj:j≤I)(hB:3≤B)
 (hG:∀ x∈G,bits x≤B)(hLen:bits G.length≤B):
 ∃ z p, Call program 4 (symEnv G I j) (.nat z) p ∧ 1≤z ∧ z≤7 ∧ p≤scale (j+1) (colBill B):=by
 induction j with
 | zero=>exact ⟨1,scanZeroPrice,symZero G I,by omega,by omega,by simpa [scale] using zeroBill B hB⟩
 | succ j ih=>
   have hj':j<G.length:=by omega
   let a:=G[I]'hI
   let b:=G[j]'hj'
   have ha:G[I]?=some a:=List.getElem?_eq_getElem hI
   have hb:G[j]?=some b:=List.getElem?_eq_getElem hj'
   obtain ⟨z,r,hrec,hz0,hz1,hp⟩:=ih (by omega)
   have hcall:=symStep G I j a b z r ha hb (by omega) hrec
   have hcap:=symStep_cap B I j a b r hB (Nat.le_trans (bits_mono (by omega)) hLen)
     (Nat.le_trans (bits_mono (by omega)) hLen) (hG a (List.getElem_mem hI)) (hG b (List.getElem_mem hj'))
   refine ⟨_,_,hcall,by split <;> omega,by split <;> omega,?_⟩
   rw [scale_succ]
   simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
#print axioms sym_budget
end LoomE4.Colours
