import ColorCore
namespace LoomE4.Colours
open Refute ExactBody687
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false

def pairEnv (G Q:List Nat)(I j:Nat):List Value:=[natList G,natList Q,.nat I,.nat j]
def pairZeroPrice :Pair:=⟨3,0⟩+(compareQuote 0 0).price
def pairStepPrice (I j u v a:Nat)(r:Pair):Pair:=
 let e:=edgeValue a v
 ⟨if u<v then if e=1 then 27 else 23 else 15,0⟩+
 (compareQuote (j+1) 0).price+(subQuote (j+1) 1).price+
 pickPrice j+pickPrice I+(compareQuote u v).price+(compareQuote (ltNat u v) 1).price+
 (if u<v then edgePrice u v a+(compareQuote e 1).price+
  (compareQuote (eqNat e 1) 1).price+(if e=1 then r else ⟨0,0⟩) else ⟨0,0⟩)

theorem pair_zero (G Q:List Nat)(I:Nat):
 Call program 10 (pairEnv G Q I 0) (.nat 1) pairZeroPrice:=by
 exact Or.inl ⟨def_cliquePairs,body_cliquePairs,rfl,rfl,eval_sound eqOracle_ok _ 100 _ _ _ (by rfl)⟩

theorem pair_step (G Q:List Nat)(I j u v a z:Nat)(r:Pair)
 (hu:Q[j]?=some u)(hv:Q[I]?=some v)(ha:G[u]?=some a)
 (hr:Call program 10 (pairEnv G Q I j) (.nat z) r):
 Call program 10 (pairEnv G Q I (j+1))
  (.nat (if u<v then if edgeValue a v=1 then z else 5 else 5)) (pairStepPrice I j u v a r):=by
 let o1:=extendO eqOracle 2 [natList G,.nat u,.nat v] (.nat (edgeValue a v)) (edgePrice u v a)
 let o:=extendO o1 10 (pairEnv G Q I j) (.nat z) r
 have ho:=extendO_ok (extendO_ok eqOracle_ok (edge_call G u v a ha)) hr
 have hh1:=natList_get Q j u hu
 have hh2:=natList_get Q I v hv
 have hs:j+1-1=j:=by omega
 have he:o 2 [natList G,.nat u,.nat v]=some (.nat (edgeValue a v),edgePrice u v a):=by simp [o,o1,extendO]
 have hrec:o 10 (pairEnv G Q I j)=some (.nat z,r):=extendO_hit _ _ _ _ _
 simp only [pairEnv] at hrec
 have e0:o 0 [.case order 0 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have e1:o 0 [.case order 1 .empty]=some (.nat 1,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have e2:o 0 [.case order 2 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have l0:o 1 [.case order 0 .empty]=some (.nat 1,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have l1:o 1 [.case order 1 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 have l2:o 1 [.case order 2 .empty]=some (.nat 0,⟨1,0⟩):=by simp [o,o1,extendO_miss]
 simp only [order,Value.empty] at e0 e1 e2 l0 l1 l2
 refine Or.inl ⟨def_cliquePairs,body_cliquePairs,rfl,rfl,eval_sound (o:=o) ho _ 120 _ _ _ ?_⟩
 by_cases huv:u<v <;> by_cases hab:u=v <;> by_cases h1:edgeValue a v=1 <;> by_cases h2:edgeValue a v<1 <;>
  simp [eval,args,body_cliquePairs,pairEnv,hs,hh1,hh2,he,hrec,e0,e1,e2,l0,l1,l2,
    primEvent,analyse,findArm,orderOf,order,option,Value.empty,eqNat,ltNat,huv,hab,h1,h2,pairStepPrice,
    pickPrice,pickQ,Quote.price,Quote.known,localQuote,literalQuote,callQuote] <;>
  try (apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega)

theorem pairStep_cap (B I j u v a:Nat)(r:Pair)(hB:3≤B)(hI:bits I≤B)(hj:bits (j+1)≤B)
 (hu:bits u≤B)(hv:bits v≤B)(ha:bits a≤B):
 pairStepPrice I j u v a r≤colBill B+r:=by
 have w0:=lit_width B 0 hB (by omega)
 have w1:=lit_width B 1 hB (by omega)
 have ci:=cmp_cap hj w0
 have su:=sub_cap hj w1
 have g1:=pick_cap (Nat.le_trans (bits_mono (Nat.le_succ j)) hj)
 have g2:=pick_cap hI
 have c1:=cmp_cap hu hv
 have c01:=cmp_cap w0 w1
 have c11:=cmp_cap w1 w1
 have ew:bits (edgeValue a v)≤B:=lit_width B _ hB (by have hh:edgeValue a v≤1:=Nat.and_le_right;omega)
 have ce:=cmp_cap ew w1
 have ep:=edge_cap B u v a hB hu hv ha
 have pp:=pp_bound B
 by_cases h:u<v <;> by_cases he:edgeValue a v=1 <;>
 simp [pairStepPrice,colBill,edgeBill,qCmp,qSub,qGet,eqNat,ltNat,h,he,Pair.le_def,Pair.add_W,Pair.add_C] at * <;> omega

theorem cliquePairs_budget (G Q:List Nat)(I j B:Nat)(hI:I<Q.length)(hj:j≤I)(hB:3≤B)
 (hG:∀ x∈G,bits x≤B)(hQ:∀ x∈Q,bits x≤B)(hLg:bits G.length≤B)(hLq:bits Q.length≤B)
 (hq:∀ x∈Q,x<G.length):
 ∃ z p,Call program 10 [natList G,natList Q,.nat I,.nat j] (.nat z) p ∧
 1≤z∧z≤7∧p≤scale (j+1) (colBill B):=by
 induction j with
 | zero=>
   have h0:=lit_width B 0 hB (by omega)
   have hc:=cmp_cap h0 h0
   have pp:=pp_bound B
   refine ⟨1,pairZeroPrice,pair_zero G Q I,by omega,by omega,?_⟩
   simp [pairZeroPrice,colBill,qCmp,scale,Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
 | succ j ih=>
   have hjl:j<Q.length:=by omega
   let u:=Q[j]'hjl
   let v:=Q[I]'hI
   have hu:Q[j]?=some u:=by rw[List.getElem?_eq_getElem hjl]
   have hv:Q[I]?=some v:=by rw[List.getElem?_eq_getElem hI]
   have hum:u∈Q:=List.getElem_mem hjl
   have hvm:v∈Q:=List.getElem_mem hI
   have hul:=hq u hum
   let a:=G[u]'hul
   have ha:G[u]?=some a:=by rw[List.getElem?_eq_getElem hul]
   obtain ⟨z,r,hr,hz,hz7,hpc⟩:=ih (by omega)
   have hiw:=Nat.le_trans (bits_mono (show I≤Q.length by omega)) hLq
   have hjw:=Nat.le_trans (bits_mono (show j+1≤Q.length by omega)) hLq
   have hc:=pairStep_cap B I j u v a r hB hiw hjw (hQ u hum) (hQ v hvm) (hG a (List.getElem_mem hul))
   refine ⟨_,pairStepPrice I j u v a r,pair_step G Q I j u v a z r hu hv ha hr,?_,?_,?_⟩
   · split <;> try omega
     split <;> omega
   · split <;> try omega
     split <;> omega
   · rw [scale_succ]
     simp [Pair.le_def,Pair.add_W,Pair.add_C] at *;omega
#print axioms cliquePairs_budget
end LoomE4.Colours
