import Shelf4.Colours.Price.Edge
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
theorem zeroCmp (n:Nat):(compareQuote 0 0).price≤X n:=cmpQuote_le _ _ _ (small_bits n 0 (by omega)) (small_bits n 0 (by omega))
theorem sym_zero (n I:Nat)(g:Value):Bound program (.transfer 4 [g,.nat I,.nat 0]) (.nat 1) (symBill n 0) := by
 have he:∃ a,rawEval n (oracle n) [g,.nat I,.nat 0] body_sym=some a ∧ a.v=.nat 1 ∧ a.p≤symBill n 0 ∧ Checks program a.asks := by
   simp [body_sym,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,symBill,base,unit,U,X,sc,Checks,Ask.ok,quotePrice_ext,Pair.le_def,Quote.price,nKTariffs]
   have h:=zeroCmp n
   simp [X,nKTariffs,Pair.le_def,Quote.price] at h
   simp [h,localQuote,literalQuote,Quote.known]
   omega
 obtain ⟨a,ha,hv,hp,hc⟩:=he
 have h:=raw_sound ha hc;rw [hv] at h;exact bodyBound rfl rfl (h.weaken hp)
theorem sym_bound (n:Nat)(rs:List Nat)(hL:rs.length=n)(hR:∀r∈rs,r<2^n)
 (hs:∀ i j,i<n→j<n→bit rs i j=bit rs j i)(I J:Nat)(hi:I<n)(hj:J≤n):
 Bound program (.transfer 4 [graphVal rs,.nat I,.nat J]) (.nat 1) (symBill n J) := by
 induction J with
 | zero=>exact sym_zero n I _
 | succ j ih=>
   have hb:bit rs I j=bit rs j I:=hs I j hi (by omega)
   have he1:rawEd (graphVal rs) (.nat I) (.nat j)=.nat (if bit rs I j then 1 else 0):=rawEd_nat rs I j (by omega)
   have he2:rawEd (graphVal rs) (.nat j) (.nat I)=.nat (if bit rs j I then 1 else 0):=rawEd_nat rs j I (by omega)
   have hq:symCode (graphVal rs) I j=1:=by
     apply (sym_good _ _ _).2
     intro a ha
     rw [edge_bit rs I a (by omega),edge_bit rs a I (by omega),hs I a hi (by omega)]
     cases bit rs a I <;> rfl
   have he:∃ a,rawEval n (oracle n) [graphVal rs,.nat I,.nat (j+1)] body_sym=some a ∧ a.v=.nat 1 ∧ a.p≤symBill n (j+1) ∧ Checks program a.asks := by
     simp [body_sym,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,primEvent,orderOf,order,Value.empty,he1,he2,hb,hq,eqOut,flag626]
     cases he:bit rs j I <;> simp [he,eqOut,primEvent,orderOf,order,Value.empty,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map, fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,oracle,hq]
     all_goals constructor
     all_goals try (simp [symBill,symSeg,base,edgeBill,unit,U,G,X,S,H,D,sc,Pair.le_def,Nat.succ_mul];omega)
     all_goals simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
     all_goals have h1:=edge_bound n rs hL hR I j hi (by omega)
     all_goals have h2:=edge_bound n rs hL hR j I (by omega) hi
     all_goals simp [hb,he] at h1 h2
     all_goals repeat' first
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
