import Shelf4.Colours.Price.Budget
import Shelf4.Colours.Price.CE
import Shelf4.Colours.Price.ColourMain
import Shelf4.Colours.Price.ColourTyped
import Shelf4.Colours.Price.ColourGraphFacts
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631 PackedColour Colour631 Colour631Graph
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false
def eqOut (v:Value):Value:=match v with | .case c j (.tuple [])=>.nat (if c=order ∧ j=1 then 1 else 0) | _=>.nat 0
def ltOut (v:Value):Value:=match v with | .case c j (.tuple [])=>.nat (if c=order ∧ j=0 then 1 else 0) | _=>.nat 0
def oracle (n:Nat):Oracle
 | 0,[v]=>some (eqOut v,U)
 | 1,[v]=>some (ltOut v,U)
 | 2,[g,a,b]=>some (rawEd g a b,edgeBill n)
 | 3,[g,.nat N,.nat i]=>some (.nat (rowsCode g N i),rowsBill n i)
 | 4,[g,.nat i,.nat j]=>some (.nat (symCode g i j),symBill n j)
 | 5,[g,.nat i]=>some (.nat (graphCode g i),graphBill n i)
 | 6,[c,.nat k,.nat i]=>some (.nat (coloursCode c k i),coloursBill n i)
 | 7,[g,c,.nat i,.nat j]=>some (.nat (edgesCode g c i j),edgesBill n j)
 | 8,[g,c,.nat i]=>some (.nat (colourGraphCode g c i),colourGraphBill n i)
 | 9,[q,.nat N,.nat i]=>some (.nat (membersCode q N i),coloursBill n i)
 | 10,[g,q,.nat i,.nat j]=>some (.nat (pairsCode g q i j),pairsBill n j)
 | 11,[g,q,.nat i]=>some (.nat (cliqueGraphCode g q i),cliqueGraphBill n i)
 | _,_=>none
theorem eqOut_ok (v:Value):Bound program (.transfer 0 [v]) (eqOut v) U := by
 have matchF:∃ bs s,firstMatch rules_eqResult [v]=some (bs,.lit s (eqOut v)) := by
   cases v with
   | nat n=>exact ⟨_,_,rfl⟩
   | tuple xs=>exact ⟨_,_,rfl⟩
   | case c j p=>
     cases p with
     | nat n=>exact ⟨_,_,rfl⟩
     | case c' j' p'=>exact ⟨_,_,rfl⟩
     | tuple xs=>
       cases xs with
       | cons x xs=>exact ⟨_,_,rfl⟩
       | nil=>
         by_cases h:c=order∧j=1
         · obtain ⟨rfl,rfl⟩:=h;exact ⟨_,_,rfl⟩
         · refine ⟨[.case c j (.tuple [])],⟨"eqResult","no"⟩,?_⟩
           simp [rules_eqResult,firstMatch,fitHead,Pattern.fit,eqOut,order] at *
           grind
 obtain ⟨bs,s,hs⟩:=matchF
 exact ⟨_,.ruled rfl rfl hs .lit,ple_refl _⟩
theorem ltOut_ok (v:Value):Bound program (.transfer 1 [v]) (ltOut v) U := by
 have matchF:∃ bs s,firstMatch rules_ltResult [v]=some (bs,.lit s (ltOut v)) := by
   cases v with
   | nat n=>exact ⟨_,_,rfl⟩
   | tuple xs=>exact ⟨_,_,rfl⟩
   | case c j p=>
     cases p with
     | nat n=>exact ⟨_,_,rfl⟩
     | case c' j' p'=>exact ⟨_,_,rfl⟩
     | tuple xs=>
       cases xs with
       | cons x xs=>exact ⟨_,_,rfl⟩
       | nil=>
         by_cases h:c=order∧j=0
         · obtain ⟨rfl,rfl⟩:=h;exact ⟨_,_,rfl⟩
         · refine ⟨[.case c j (.tuple [])],⟨"ltResult","no"⟩,?_⟩
           simp [rules_ltResult,firstMatch,fitHead,Pattern.fit,ltOut,order] at *
           grind
 obtain ⟨bs,s,hs⟩:=matchF
 exact ⟨_,.ruled rfl rfl hs .lit,ple_refl _⟩
theorem quotePrice_ext (q:Quote)(vs:List Value):({q with operands:=vs}:Quote).price=q.price:=rfl
theorem cmpQuote_le (n x y:Nat)(hx:bits x≤bits (max 5 n))(hy:bits y≤bits (max 5 n)):
 (compareQuote x y).price≤X n:=cmp_bound hx hy
theorem unitLiteral (v:Value):Ask.ok program (.charge literalQuote U):=ple_refl _
theorem zero_rows_eval (n N:Nat)(g:Value):
 ∃ a,readEval program n (oracle n) [g,.nat N,.nat 0] body_rows=some a ∧ a.v=.nat 1 ∧ a.p=base n ∧ Checks program a.asks := by
 simp only [readEval,body_rows,eval,evalArgs,locRes,litRes,fixed,nilArgs,consArgs,primRes,emit,bid,Op.event,Op.priced,caseYes,Out.seq,base,U,unit,X,sc,nKTariffs,primEvent,orderOf,order,Value.empty,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Option.map_some,List.nil_append,List.append_nil,pair_zero_left,pair_zero_right,Nat.reduceEqDiff,ite_true,ite_false,↓reduceDIte,Option.some.injEq]
 simp [Checks,Ask.ok,Quote.price]
 refine ⟨?_,ple_refl _,ple_refl _,?_,ple_refl _⟩
 · apply Pair.ext' <;> simp [Pair.add_W,Pair.add_C] <;> omega
 · exact cmpQuote_le n 0 0 (bits_mono (Nat.zero_le _)) (bits_mono (Nat.zero_le _))
end LoomE4.ColourBound639
