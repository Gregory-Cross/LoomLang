import Shelf4.Colours.Price.Rows
import Shelf4.Colours.Price.Sym
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
theorem colours_zero (n K:Nat)(c:Value):Bound program (.transfer 6 [c,.nat K,.nat 0]) (.nat 1) (coloursBill n 0) := by
 have he:∃ a,rawEval n (oracle n) [c,.nat K,.nat 0] body_colours=some a ∧ a.v=.nat 1 ∧ a.p≤coloursBill n 0 ∧ Checks program a.asks := by
   simp [body_colours,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,coloursBill,base,unit,U,X,sc,Checks,Ask.ok,quotePrice_ext,Pair.le_def,Quote.price,nKTariffs]
   have h:=zeroCmp n
   simp [X,nKTariffs,Pair.le_def,Quote.price] at h
   simp [h,localQuote,literalQuote,Quote.known] <;> omega
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
theorem colours_bound (n K:Nat)(cs:List Nat)(hL:cs.length≤n)(hK:K≤n)(hC:∀c∈cs,c<K)(I:Nat)(hi:I≤cs.length):
 Bound program (.transfer 6 [graphVal cs,.nat K,.nat I]) (.nat 1) (coloursBill n I) := by
 induction I with
 | zero=>exact colours_zero n K _
 | succ i ih=>
   have hi':i<cs.length:=by omega
   have hr:=hC (cs.getD i 0) ((mem_iff_getD cs _).2 ⟨i,hi',rfl⟩)
   have hg:(getEvent (graphVal cs) (.nat i)).2=.nat (cs.getD i 0):=row_get cs i hi'
   have hq:coloursCode (graphVal cs) K i=1:=by
     apply (colours_success _ _ _).2
     intro j hj
     have hj':j<cs.length:=by omega
     exact ⟨cs.getD j 0,row_get cs j hj',hC _ ((mem_iff_getD cs _).2 ⟨j,hj',rfl⟩)⟩
   have hr':cs[i]?.getD 0<K:=by simpa [List.getD_eq_getElem?_getD] using hr
   have hne:cs[i]?.getD 0≠K:=by omega
   have hw:bits (cs[i]?.getD 0)≤bits (max 5 n):=small_bits n _ (by omega)
   have hget:(getEvent (graphVal cs) (.nat i)).1.price ≤ nKTariffs n .get := by
     have hidx:i<(cs.map Value.nat).length:=by simpa using hi'
     have hb:=get_inside_bound (xs:=cs.map Value.nat) (i:=i) (l:=bits (max 5 n)) (small_bits n i (by omega)) hidx
     exact ⟨hb.1,by simp [graphVal,Quote.price,nKTariffs,hb.2]⟩
   have he:∃ a,rawEval n (oracle n) [graphVal cs,.nat K,.nat (i+1)] body_colours=some a ∧ a.v=.nat 1 ∧ a.p≤coloursBill n (i+1) ∧ Checks program a.asks := by
     simp [body_colours,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,hg,hq,eqOut,ltOut,flag626,hr',hne]
     constructor
     · simp [coloursBill,colourSeg,base,unit,U,G,X,S,sc,Pair.le_def,Nat.succ_mul];omega
     · simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
       repeat' first
         | exact ih (by omega)
         | exact eqOut_ok (.case order 1 .empty)
         | exact ltOut_ok (.case order 0 .empty)
         | exact ple_refl _
         | exact True.intro
         | (apply cmp_bound <;> first | exact hw | (apply small_bits;omega))
         | (apply sub_bound <;> apply small_bits <;> omega)
         | exact hget
         | apply And.intro
   obtain ⟨a,ha,hv,hp,hc⟩:=he
   have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
theorem members_zero (n K:Nat)(c:Value):Bound program (.transfer 9 [c,.nat K,.nat 0]) (.nat 1) (coloursBill n 0) := by
 have he:∃ a,rawEval n (oracle n) [c,.nat K,.nat 0] body_cliqueMembers=some a ∧ a.v=.nat 1 ∧ a.p≤coloursBill n 0 ∧ Checks program a.asks := by
   simp [body_cliqueMembers,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,coloursBill,base,unit,U,X,sc,Checks,Ask.ok,quotePrice_ext,Pair.le_def,Quote.price,nKTariffs]
   have h:=zeroCmp n
   simp [X,nKTariffs,Pair.le_def,Quote.price] at h
   simp [h,localQuote,literalQuote,Quote.known] <;> omega
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
theorem members_bound (n K:Nat)(cs:List Nat)(hL:cs.length≤n)(hK:K≤n)(hC:∀c∈cs,c<K)(I:Nat)(hi:I≤cs.length):
 Bound program (.transfer 9 [graphVal cs,.nat K,.nat I]) (.nat 1) (coloursBill n I) := by
 induction I with
 | zero=>exact members_zero n K _
 | succ i ih=>
   have hi':i<cs.length:=by omega
   have hr:=hC (cs.getD i 0) ((mem_iff_getD cs _).2 ⟨i,hi',rfl⟩)
   have hg:(getEvent (graphVal cs) (.nat i)).2=.nat (cs.getD i 0):=row_get cs i hi'
   have hq:membersCode (graphVal cs) K i=1:=by
     apply (members_success _ _ _).2
     intro j hj
     have hj':j<cs.length:=by omega
     exact ⟨cs.getD j 0,row_get cs j hj',hC _ ((mem_iff_getD cs _).2 ⟨j,hj',rfl⟩)⟩
   have hr':cs[i]?.getD 0<K:=by simpa [List.getD_eq_getElem?_getD] using hr
   have hne:cs[i]?.getD 0≠K:=by omega
   have hw:bits (cs[i]?.getD 0)≤bits (max 5 n):=small_bits n _ (by omega)
   have hget:(getEvent (graphVal cs) (.nat i)).1.price ≤ nKTariffs n .get := by
     have hidx:i<(cs.map Value.nat).length:=by simpa using hi'
     have hb:=get_inside_bound (xs:=cs.map Value.nat) (i:=i) (l:=bits (max 5 n)) (small_bits n i (by omega)) hidx
     exact ⟨hb.1,by simp [graphVal,Quote.price,nKTariffs,hb.2]⟩
   have he:∃ a,rawEval n (oracle n) [graphVal cs,.nat K,.nat (i+1)] body_cliqueMembers=some a ∧ a.v=.nat 1 ∧ a.p≤coloursBill n (i+1) ∧ Checks program a.asks := by
     simp [body_cliqueMembers,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,hg,hq,eqOut,ltOut,flag626,hr',hne]
     constructor
     · simp [coloursBill,colourSeg,base,unit,U,G,X,S,sc,Pair.le_def,Nat.succ_mul];omega
     · simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
       repeat' first
         | exact ih (by omega)
         | exact eqOut_ok (.case order 1 .empty)
         | exact ltOut_ok (.case order 0 .empty)
         | exact ple_refl _
         | exact True.intro
         | (apply cmp_bound <;> first | exact hw | (apply small_bits;omega))
         | (apply sub_bound <;> apply small_bits <;> omega)
         | exact hget
         | apply And.intro
   obtain ⟨a,ha,hv,hp,hc⟩:=he
   have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
end LoomE4.ColourBound639
