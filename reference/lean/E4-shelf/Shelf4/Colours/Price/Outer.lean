import Shelf4.Colours.Price.Graph
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false

theorem outer_colour_zero (n:Nat)(g c:Value):Bound program (.transfer 8 [g,c,.nat 0]) (.nat 1) (colourGraphBill n 0) := by
 have he:∃ a,rawEval n (oracle n) [g,c,.nat 0] body_colourGraph=some a ∧ a.v=.nat 1 ∧ a.p≤colourGraphBill n 0 ∧ Checks program a.asks := by
   simp [body_colourGraph,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,colourGraphBill,tri,outerSeg,edgeSeg,base,unit,U,X,sc,Checks,Ask.ok,quotePrice_ext,Pair.le_def,Quote.price,nKTariffs]
   have h:=zeroCmp n
   simp [X,nKTariffs,Pair.le_def,Quote.price] at h
   simp [h,localQuote,literalQuote,Quote.known] <;> omega
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
theorem outer_clique_zero (n:Nat)(g q:Value):Bound program (.transfer 11 [g,q,.nat 0]) (.nat 1) (cliqueGraphBill n 0) := by
 have he:∃ a,rawEval n (oracle n) [g,q,.nat 0] body_cliqueGraph=some a ∧ a.v=.nat 1 ∧ a.p≤cliqueGraphBill n 0 ∧ Checks program a.asks := by
   simp [body_cliqueGraph,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,cliqueGraphBill,tri,outerSeg,pairSeg,base,unit,U,X,sc,Checks,Ask.ok,quotePrice_ext,Pair.le_def,Quote.price,nKTariffs]
   have h:=zeroCmp n
   simp [X,nKTariffs,Pair.le_def,Quote.price] at h
   simp [h,localQuote,literalQuote,Quote.known] <;> omega
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)

theorem outer_colour_bound (n I:Nat)(g c:Value)(hi:I≤n)
 (hcode:∀ i,i<I→edgesCode g c i i=1)
 (hinner:∀ i,i<I→Bound program (.transfer 7 [g,c,.nat i,.nat i]) (.nat 1) (edgesBill n i)):
 Bound program (.transfer 8 [g,c,.nat I]) (.nat 1) (colourGraphBill n I) := by
 induction I with
 | zero=>exact outer_colour_zero n g c
 | succ i ih=>
   have hec:=hcode i (by omega)
   have ihcode:∀ j,j<i→edgesCode g c j j=1:=fun j hj=>hcode j (by omega)
   have ihinner:∀ j,j<i→Bound program (.transfer 7 [g,c,.nat j,.nat j]) (.nat 1) (edgesBill n j):=fun j hj=>hinner j (by omega)
   have hq:colourGraphCode g c i=1:=by
     apply (colourGraph_success _ _ _).2
     intro j hj a ha
     exact (edges_success _ _ _ _).1 (ihcode j hj) a ha
   have he:∃ a,rawEval n (oracle n) [g,c,.nat (i+1)] body_colourGraph=some a ∧ a.v=.nat 1 ∧ a.p≤colourGraphBill n (i+1) ∧ Checks program a.asks := by
     simp [body_colourGraph,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,hec,hq,eqOut,flag626]
     constructor
     · simp [colourGraphBill,outerSeg,edgesBill,edgeSeg,tri,base,unit,U,G,X,S,H,D,sc,Pair.le_def,Nat.succ_mul,Nat.add_mul];omega
     · simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
       repeat' first
         | exact ih (by omega) ihcode ihinner
         | exact hinner i (by omega)
         | exact eqOut_ok (.case order 1 .empty)
         | exact ple_refl _
         | exact True.intro
         | (apply cmp_bound <;> apply small_bits <;> omega)
         | (apply sub_bound <;> apply small_bits <;> omega)
         | apply And.intro
   obtain ⟨a,ha,hv,hp,hc⟩:=he
   have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)

theorem outer_clique_bound (n I:Nat)(g q:Value)(hi:I≤n)
 (hcode:∀ i,i<I→pairsCode g q i i=1)
 (hinner:∀ i,i<I→Bound program (.transfer 10 [g,q,.nat i,.nat i]) (.nat 1) (pairsBill n i)):
 Bound program (.transfer 11 [g,q,.nat I]) (.nat 1) (cliqueGraphBill n I) := by
 induction I with
 | zero=>exact outer_clique_zero n g q
 | succ i ih=>
   have hec:=hcode i (by omega)
   have ihcode:∀ j,j<i→pairsCode g q j j=1:=fun j hj=>hcode j (by omega)
   have ihinner:∀ j,j<i→Bound program (.transfer 10 [g,q,.nat j,.nat j]) (.nat 1) (pairsBill n j):=fun j hj=>hinner j (by omega)
   have hq:cliqueGraphCode g q i=1:=by
     apply (cliqueGraph_success _ _ _).2
     intro j hj a ha
     exact (pairs_success _ _ _ _).1 (ihcode j hj) a ha
   have he:∃ a,rawEval n (oracle n) [g,q,.nat (i+1)] body_cliqueGraph=some a ∧ a.v=.nat 1 ∧ a.p≤cliqueGraphBill n (i+1) ∧ Checks program a.asks := by
     simp [body_cliqueGraph,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,hec,hq,eqOut,flag626]
     constructor
     · simp [cliqueGraphBill,outerSeg,pairsBill,pairSeg,tri,base,unit,U,G,X,S,H,D,sc,Pair.le_def,Nat.succ_mul,Nat.add_mul];omega
     · simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
       repeat' first
         | exact ih (by omega) ihcode ihinner
         | exact hinner i (by omega)
         | exact eqOut_ok (.case order 1 .empty)
         | exact ple_refl _
         | exact True.intro
         | (apply cmp_bound <;> apply small_bits <;> omega)
         | (apply sub_bound <;> apply small_bits <;> omega)
         | apply And.intro
   obtain ⟨a,ha,hv,hp,hc⟩:=he
   have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
end LoomE4.ColourBound639
