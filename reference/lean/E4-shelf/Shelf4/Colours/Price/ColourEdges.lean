import Shelf4.Colours.Price.Graph
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
theorem edges_zero (n I:Nat)(g c:Value):Bound program (.transfer 7 [g,c,.nat I,.nat 0]) (.nat 1) (edgesBill n 0) := by
 have he:∃ a,rawEval n (oracle n) [g,c,.nat I,.nat 0] body_edges=some a ∧ a.v=.nat 1 ∧ a.p≤edgesBill n 0 ∧ Checks program a.asks := by
   simp [body_edges,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,edgesBill,base,unit,U,X,sc,Checks,Ask.ok,quotePrice_ext,Pair.le_def,Quote.price,nKTariffs]
   have h:=zeroCmp n
   simp [X,nKTariffs,Pair.le_def,Quote.price] at h
   simp [h,localQuote,literalQuote,Quote.known] <;> omega
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
theorem edge_code_good (rs cs:List Nat)(n:Nat)(hL:rs.length=n)(hC:cs.length=n)
 (hp:∀ i j,i<n→j<n→bit rs i j=true→cs.getD i 0≠cs.getD j 0)
 (I J:Nat)(hi:I<n)(hj:J≤n):edgesCode (graphVal rs) (graphVal cs) I J=1 := by
 apply (edges_success _ _ _ _).2
 intro j hj'
 rw [ed_nat rs I j (by omega),Colour631.get_nat cs I (by omega),Colour631.get_nat cs j (by omega)]
 cases he:bit rs I j
 · left;rfl
 · right;have hh:=hp I j hi (by omega) he; simpa [eq_nat,List.getD_eq_getElem?_getD] using hh
theorem edges_bound (n:Nat)(rs cs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)(hC:cs.length=n)
 (hW:∀ c∈cs,c≤max 5 n)
 (hp:∀ i j,i<n→j<n→bit rs i j=true→cs.getD i 0≠cs.getD j 0)
 (I J:Nat)(hi:I<n)(hj:J≤n):
 Bound program (.transfer 7 [graphVal rs,graphVal cs,.nat I,.nat J]) (.nat 1) (edgesBill n J) := by
 induction J with
 | zero=>exact edges_zero n I _ _
 | succ j ih=>
   have hj':j<n:=by omega
   have he1:rawEd (graphVal rs) (.nat I) (.nat j)=.nat (if bit rs I j then 1 else 0):=rawEd_nat rs I j (by omega)
   have hgI:(getEvent (graphVal cs) (.nat I)).2=.nat (cs.getD I 0):=row_get cs I (by omega)
   have hgj:(getEvent (graphVal cs) (.nat j)).2=.nat (cs.getD j 0):=row_get cs j (by omega)
   have hq:=edge_code_good rs cs n hL hC hp I j hi (by omega)
   have hwI:bits (cs[I]?.getD 0)≤bits (max 5 n):=small_bits n _ (by simpa [List.getD_eq_getElem?_getD] using hW _ ((mem_iff_getD cs _).2 ⟨I,by omega,rfl⟩))
   have hwj:bits (cs[j]?.getD 0)≤bits (max 5 n):=small_bits n _ (by simpa [List.getD_eq_getElem?_getD] using hW _ ((mem_iff_getD cs _).2 ⟨j,by omega,rfl⟩))
   have hget (i:Nat)(hi:i<n):(getEvent (graphVal cs) (.nat i)).1.price ≤ nKTariffs n .get := by
     have hidx:i<(cs.map Value.nat).length:=by simp;omega
     have hb:=get_inside_bound (xs:=cs.map Value.nat) (i:=i) (l:=bits (max 5 n)) (small_bits n i (by omega)) hidx
     exact ⟨hb.1,by simp [graphVal,Quote.price,nKTariffs,hb.2]⟩
   have he:∃ a,rawEval n (oracle n) [graphVal rs,graphVal cs,.nat I,.nat (j+1)] body_edges=some a ∧ a.v=.nat 1 ∧ a.p≤edgesBill n (j+1) ∧ Checks program a.asks := by
     simp [body_edges,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,he1,hgI,hgj,hq,eqOut,flag626]
     cases he:bit rs I j <;> simp [he,eqOut,primEvent,orderOf,order,Value.empty,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,hq,hgI,hgj]
     all_goals try (have hne:cs.getD I 0≠cs.getD j 0:=hp I j hi hj' he;by_cases hlt:cs[I]?.getD 0<cs[j]?.getD 0 <;> simp [List.getD_eq_getElem?_getD] at hne <;> simp [hlt,hne,eqOut,primEvent,orderOf,order,Value.empty,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,hq])
     all_goals constructor
     all_goals try (simp [edgesBill,edgeSeg,base,edgeBill,unit,U,G,X,S,H,D,sc,Pair.le_def,Nat.succ_mul];omega)
     all_goals simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
     all_goals have h1:=edge_bound n rs hL hR I j hi hj'
     all_goals simp [he] at h1
     all_goals repeat' first
       | exact ih (by omega)
       | exact h1
       | exact eqOut_ok (.case order 1 .empty)
       | exact eqOut_ok (.case order 0 .empty)
       | exact eqOut_ok (.case order 2 .empty)
       | exact ple_refl _
       | exact True.intro
       | (apply cmp_bound <;> first | exact hwI | exact hwj | (apply small_bits;omega))
       | (apply sub_bound <;> apply small_bits <;> omega)
       | exact hget I hi
       | exact hget j hj'
       | apply And.intro
   obtain ⟨a,ha,hv,hp,hc⟩:=he
   have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
end LoomE4.ColourBound639
