import Shelf4.Colours.Price.Graph
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
theorem pairs_zero (n I:Nat)(g q:Value):Bound program (.transfer 10 [g,q,.nat I,.nat 0]) (.nat 1) (pairsBill n 0) := by
 have he:∃ a,rawEval n (oracle n) [g,q,.nat I,.nat 0] body_cliquePairs=some a ∧ a.v=.nat 1 ∧ a.p≤pairsBill n 0 ∧ Checks program a.asks := by
   simp [body_cliquePairs,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,pairsBill,base,unit,U,X,sc,Checks,Ask.ok,quotePrice_ext,Pair.le_def,Quote.price,nKTariffs]
   have h:=zeroCmp n
   simp [X,nKTariffs,Pair.le_def,Quote.price] at h
   simp [h,localQuote,literalQuote,Quote.known] <;> omega
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
theorem clique_idx (rs qs:List Nat)(hq:qs.Pairwise (fun i j=>i<j∧bit rs i j=true))(I J:Nat)(hi:I<qs.length)(hj:J<I):
 qs.getD J 0<qs.getD I 0 ∧ bit rs (qs.getD J 0) (qs.getD I 0)=true := by
 have h:=(List.pairwise_iff_getElem.1 hq) J I (by omega) hi hj
 simpa [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem (by omega: J<qs.length),List.getElem?_eq_getElem hi] using h
theorem pairs_code_good (rs qs:List Nat)(n k:Nat)(hL:rs.length=n)(hQ:qs.length=k)
 (hm:∀ q∈qs,q<n)(hc:qs.Pairwise (fun i j=>i<j∧bit rs i j=true))
 (I J:Nat)(hi:I<k)(hj:J≤I):pairsCode (graphVal rs) (graphVal qs) I J=1 := by
 apply (pairs_success _ _ _ _).2
 intro j hj'
 have h:=clique_idx rs qs hc I j (by omega) (by omega)
 have hrow:qs.getD j 0<n:=hm _ ((mem_iff_getD qs _).2 ⟨j,by omega,rfl⟩)
 rw [Colour631.get_nat qs I (by omega),Colour631.get_nat qs j (by omega),rawEd_nat rs _ _ (by omega),h.2]
 simpa [lt_nat,eq_nat,List.getD_eq_getElem?_getD] using h.1
theorem pairs_bound (n k:Nat)(rs qs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)(hQ:qs.length=k)(hkn:k≤n)
 (hm:∀ q∈qs,q<n)(hp:qs.Pairwise (fun i j=>i<j∧bit rs i j=true))
 (I J:Nat)(hi:I<k)(hj:J≤I):
 Bound program (.transfer 10 [graphVal rs,graphVal qs,.nat I,.nat J]) (.nat 1) (pairsBill n J) := by
 induction J with
 | zero=>exact pairs_zero n I _ _
 | succ j ih=>
   have hj':j<I:=by omega
   have hq:=pairs_code_good rs qs n k hL hQ hm hp I j hi (by omega)
   have hidx:=clique_idx rs qs hp I j (by omega) hj'
   have hqI:qs.getD I 0<n:=hm _ ((mem_iff_getD qs _).2 ⟨I,by omega,rfl⟩)
   have hqj:qs.getD j 0<n:=hm _ ((mem_iff_getD qs _).2 ⟨j,by omega,rfl⟩)
   have he1:rawEd (graphVal rs) (.nat (qs.getD j 0)) (.nat (qs.getD I 0))=.nat 1:=by rw [rawEd_nat rs _ _ (by omega),hidx.2];rfl
   have hgI:(getEvent (graphVal qs) (.nat I)).2=.nat (qs.getD I 0):=row_get qs I (by omega)
   have hgj:(getEvent (graphVal qs) (.nat j)).2=.nat (qs.getD j 0):=row_get qs j (by omega)
   have hlt:qs[j]?.getD 0<qs[I]?.getD 0:=by simpa [List.getD_eq_getElem?_getD] using hidx.1
   have he2:rawEd (graphVal rs) (.nat (qs[j]?.getD 0)) (.nat (qs[I]?.getD 0))=.nat 1:=by simpa [List.getD_eq_getElem?_getD] using he1
   have he:∃ a,rawEval n (oracle n) [graphVal rs,graphVal qs,.nat I,.nat (j+1)] body_cliquePairs=some a ∧ a.v=.nat 1 ∧ a.p≤pairsBill n (j+1) ∧ Checks program a.asks := by
     simp [body_cliquePairs,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,he1,he2,hgI,hgj,hq,eqOut,ltOut,flag626,hidx.1,hlt]
     constructor
     · simp [pairsBill,pairSeg,base,edgeBill,unit,U,G,X,S,H,D,sc,Pair.le_def,Nat.succ_mul];omega
     · simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
       have h1:=edge_bound n rs hL hR (qs.getD j 0) (qs.getD I 0) hqj hqI
       have hb':bit rs (qs[j]?.getD 0) (qs[I]?.getD 0)=true:=by simpa [List.getD_eq_getElem?_getD] using hidx.2
       simp [List.getD_eq_getElem?_getD,hb'] at h1
       have hwI:bits (qs[I]?.getD 0)≤bits (max 5 n):=small_bits n _ (by simp [List.getD_eq_getElem?_getD] at hqI;omega)
       have hwj:bits (qs[j]?.getD 0)≤bits (max 5 n):=small_bits n _ (by simp [List.getD_eq_getElem?_getD] at hqj;omega)
       have hget (i:Nat)(hi:i<k):(getEvent (graphVal qs) (.nat i)).1.price ≤ nKTariffs n .get := by
         have hidx:i<(qs.map Value.nat).length:=by simp;omega
         have hb:=get_inside_bound (xs:=qs.map Value.nat) (i:=i) (l:=bits (max 5 n)) (small_bits n i (by omega)) hidx
         exact ⟨hb.1,by simp [graphVal,Quote.price,nKTariffs,hb.2]⟩
       repeat' first
         | exact ih (by omega)
         | exact h1
         | exact eqOut_ok (.case order 1 .empty)
         | exact ltOut_ok (.case order 0 .empty)
         | exact ple_refl _
         | exact True.intro
         | (apply cmp_bound <;> first | exact hwI | exact hwj | (apply small_bits;omega))
         | (apply sub_bound <;> apply small_bits <;> omega)
         | exact hget I hi
         | exact hget j (by omega)
         | apply And.intro
   obtain ⟨a,ha,hv,hp,hc⟩:=he
   have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
end LoomE4.ColourBound639
