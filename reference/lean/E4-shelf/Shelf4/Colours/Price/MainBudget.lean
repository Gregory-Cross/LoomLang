import Shelf4.Colours.Price.Rows
import Shelf4.Colours.Price.ColourTheorem
import Shelf4.Colours.Price.BudgetAlgebra
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
set_option pp.maxSteps 8000
-- These callbacks are proved by the six phase obligations, not assumed to execute for free.
def mainOracle (n:Nat):Oracle
 | 0,[v]=>some (eqOut v,U)
 | 1,[v]=>some (ltOut v,U)
 | 3,[g,.nat N,.nat i]=>some (.nat 1,rowsBill n i)
 | 5,[g,.nat i]=>some (.nat 1,graphBill n i)
 | 6,[c,.nat k,.nat i]=>some (.nat 1,coloursBill n i)
 | 8,[g,c,.nat i]=>some (.nat 1,colourGraphBill n i)
 | 9,[q,.nat N,.nat i]=>some (.nat 1,coloursBill n i)
 | 11,[g,q,.nat i]=>some (.nat 1,cliqueGraphBill n i)
 | _,_=>none

theorem main_bound (n k:Nat)(rs cs qs:List Nat)(h:Evidence n k rs cs qs)
 (hrow:Bound program (.transfer 3 [graphVal rs,.nat n,.nat n]) (.nat 1) (rowsBill n n))
 (hgraph:Bound program (.transfer 5 [graphVal rs,.nat n]) (.nat 1) (graphBill n n))
 (hcs:Bound program (.transfer 6 [graphVal cs,.nat k,.nat n]) (.nat 1) (coloursBill n n))
 (hcgraph:Bound program (.transfer 8 [graphVal rs,graphVal cs,.nat n]) (.nat 1) (colourGraphBill n n))
 (hqs:Bound program (.transfer 9 [graphVal qs,.nat n,.nat k]) (.nat 1) (coloursBill n k))
 (hqgraph:Bound program (.transfer 11 [graphVal rs,graphVal qs,.nat k]) (.nat 1) (cliqueGraphBill n k)):
 Bound program (.enter (enc n k rs cs qs)) (.nat 1) (nKGrant n k) := by
 obtain ⟨hr,hc,hq,hkn,rest⟩:=h
 have hnlt:¬ n<k:=by omega
 have hlt:ltOut (orderOf n k)=.nat 0:=by
   simp [ltOut,orderOf,order,Value.empty,hnlt];split <;> decide
 have hzero : (if n=k then (1:Nat) else 2) ≠ 0 := by split <;> decide
 have he:∃ a,rawEval n (mainOracle n) [enc n k rs cs qs] body_main=some a ∧
    a.v=.nat 1 ∧ entryQuote.price+a.p≤wholeBill n k ∧ Checks program a.asks := by
   simp [body_main,enc,graphVal,rawEval,rawArgs,Bind.bind,Pure.pure,Option.bind,Option.map,
     fixed,emitOp,argsCons,argsNil,emit,callEmit,Out.seq,Op.event,Op.priced,bid,mainOracle,
     getEvent,lengthEvent,primEvent,eqOut,orderOf,order,Value.empty,hr,hc,hq,hnlt,hzero,ltOut]
   constructor
   · simp [wholeBill,sc,unit,U,G,L,X,Pair.le_def,entryQuote,Quote.known,Quote.price]
     omega
   · have hlocal : localQuote.price ≤ unit := by exact ple_refl unit
     have hliteral : literalQuote.price ≤ unit := by exact ple_refl unit
     have hcall : callQuote.price ≤ unit := by exact ple_refl unit
     have hltB : Bound program (.transfer 1 [orderOf n k]) (.nat 0) U := by
       simpa only [hlt] using ltOut_ok (orderOf n k)
     have hltB' : Bound program (.transfer 1 [.case order (if n=k then 1 else 2) .empty]) (.nat 0) U := by
       simpa [orderOf,hnlt] using hltB
     simp only [checks_cons,checks_nil,Ask.ok,quotePrice_ext]
     repeat' first
       | exact hlocal
       | exact hliteral
       | exact hcall
       | exact hltB'
       | exact hrow
       | exact hgraph
       | exact hcs
       | exact hcgraph
       | exact hqs
       | exact hqgraph
       | exact eqOut_ok _
       | exact ltOut_ok _
       | exact ple_refl _
       | exact True.intro
       | (apply cmp_bound <;> apply small_bits <;> omega)
       | (apply get_inside_bound <;> first | (apply small_bits;omega) | decide)
       | (apply tuple_len_bound;apply small_bits;omega)
       | (simp [Quote.price,Quote.known,nKTariffs,Pair.le_def,small_bits n 0 (by omega),
          small_bits n 1 (by omega),small_bits n 2 (by omega),small_bits n 3 (by omega),
          small_bits n 4 (by omega),small_bits n 5 (by omega),small_bits n n (by omega),small_bits n k (by omega)]; done)
       | apply And.intro
     all_goals decide
 obtain ⟨a,ha,hv,hp,hc'⟩:=he
 have hbody:=raw_sound ha hc'
 rw [hv] at hbody
 obtain ⟨q',hpr,hb⟩:=bodyBound (f:=12) (d:=def_main) rfl rfl hbody
 refine ⟨entryQuote.price+q',.enter hpr,?_⟩
 rw [←wholeBill_eq]
 exact ple_trans (ple_add (ple_refl _) hb) hp
end LoomE4.ColourBound639
