import Shelf4.Colours.Price.Sym
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
theorem graph_zero (n:Nat)(g:Value):Bound program (.transfer 5 [g,.nat 0]) (.nat 1) (graphBill n 0) := by
 have he:∃ a,rawEval n (oracle n) [g,.nat 0] body_graph=some a ∧ a.v=.nat 1 ∧ a.p≤graphBill n 0 ∧ Checks program a.asks := by
   simp [body_graph,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,graphBill,tri,graphSeg,symSeg,base,unit,U,X,sc,Checks,Ask.ok,quotePrice_ext,Pair.le_def,Quote.price,nKTariffs]
   have h:=zeroCmp n
   simp [X,nKTariffs,Pair.le_def,Quote.price] at h
   simp [h,localQuote,literalQuote,Quote.known] <;> omega
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
theorem graph_bound (n:Nat)(rs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)
 (hd:∀i<n,bit rs i i=false)(hs:∀ i j,i<n→j<n→bit rs i j=bit rs j i)(I:Nat)(hi:I≤n):
 Bound program (.transfer 5 [graphVal rs,.nat I]) (.nat 1) (graphBill n I) := by
 induction I with
 | zero=>exact graph_zero n _
 | succ i ih=>
   have hii:i<n:=by omega
   have he1:rawEd (graphVal rs) (.nat i) (.nat i)=.nat 0:=by rw [rawEd_nat rs i i (by omega),hd i hii];rfl
   have hsym:symCode (graphVal rs) i i=1:=by
     apply (sym_good _ _ _).2
     intro a ha
     rw [edge_bit rs i a (by omega),edge_bit rs a i (by omega),hs i a hii (by omega)]
     cases bit rs a i <;> rfl
   have hq:graphCode (graphVal rs) i=1:=by
     apply (graph_good _ _).2
     intro a ha
     constructor
     · rw [edge_bit rs a a (by omega),hd a (by omega)];rfl
     · intro b hb
       rw [edge_bit rs a b (by omega),edge_bit rs b a (by omega),hs a b (by omega) (by omega)]
       cases bit rs b a <;> rfl
   have he:∃ a,rawEval n (oracle n) [graphVal rs,.nat (i+1)] body_graph=some a ∧ a.v=.nat 1 ∧ a.p≤graphBill n (i+1) ∧ Checks program a.asks := by
     simp [body_graph,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,he1,hsym,hq,eqOut,flag626]
     constructor
     · simp [graphBill,graphSeg,symBill,symSeg,tri,base,edgeBill,unit,U,G,X,S,H,D,sc,Pair.le_def,Nat.succ_mul,Nat.add_mul];omega
     · simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
       have h1:=edge_bound n rs hL hR i i hii hii
       have h2:=sym_bound n rs hL hR hs i i hii (by omega)
       simp [hd i hii] at h1
       repeat' first
         | exact ih (by omega)
         | exact h1
         | exact h2
         | exact eqOut_ok (.case order 1 .empty)
         | exact ple_refl _
         | exact True.intro
         | (apply cmp_bound <;> apply small_bits <;> omega)
         | (apply sub_bound <;> apply small_bits <;> omega)
         | apply And.intro
   obtain ⟨a,ha,hv,hp,hc⟩:=he
   have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
end LoomE4.ColourBound639
