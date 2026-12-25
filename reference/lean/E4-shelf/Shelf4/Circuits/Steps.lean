import Shelf4.Circuits.Program
import Shelf4.Circuits.Carried
import Shelf4.Circuits.Columns
/-
What the definitions 18 to 20 return: one gate, the input lines, all gates.
-/
namespace LoomE4.Circuits
open Network (linked ebit lbit onOrder)
set_option maxRecDepth 100000
set_option maxHeartbeats 40000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false
theorem sameDefs (f:Nat)(d:Def)(h:Network.program.defs[f]?=some d):program.defs[f]?=some d := by
 have ⟨hl,_⟩:=List.getElem?_eq_some_iff.mp h
 unfold program
 rw [List.getElem?_append_left hl]
 exact h
theorem eqC (x y:Value):program.value 2 [x,y]=some (.nat (ebit x y)) := liftValue sameDefs (Network.eq_sem x y)
theorem ltC (x y:Value):program.value 3 [x,y]=some (.nat (lbit x y)) := liftValue sameDefs (Network.lt_sem x y)
theorem columnC (n i:Nat):program.value 5 [.nat (2^i),.nat (2^n)]=some (.nat (Network.makeColumn n i)) :=
 liftValue sameDefs (Network.column_sem n i)
theorem atC (xs:List Nat)(i:Nat)(h:i<xs.length):program.value 7 [linked xs,.nat i]=some (.nat (xs.getD i 0)) :=
 liftValue sameDefs (Network.at_sem xs i h)
theorem findC (n mask lo:Nat):program.value 13 [.nat mask,.nat (2^n),.nat lo]=some (.nat (Network.findMask n mask lo)) :=
 liftValue sameDefs (Network.find_value n mask lo)
macro "readC " value:ident text:ident : tactic => `(tactic|
 (rw [$value:ident,$text:ident]
  simp only [Network.ev_loc, Network.ev_lit, Network.ev_let, Network.ev_call, Network.ev_tup, Network.ev_cas, Network.ev_prim, Network.ev_len, Network.ev_get, Network.ev_order, evs,
    List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,Option.bind_assoc,eqC,ltC,Network.guard_nat,
    Network.add_nat,Network.sub_nat,Network.shl_nat,Network.shr_nat,Network.bor_nat,Network.band_nat,Network.bxor_nat,Network.one_shl]))
def gateVal (g:Gate):Value := .tuple [.nat g.op,.nat g.a,.nat g.b]
def gatesVal (gs:List Gate):Value := .tuple (gs.map gateVal)
def question (n:Nat)(a b:List Gate):Value := .tuple [.nat n,gatesVal a,gatesVal b]
def yes:Value := .case ⟨"circuit",2⟩ 0 (.tuple [])
def no(j:Nat):Value:=.case ⟨"circuit",2⟩ 1 (.nat j)
def invalid:Value:=.case ⟨"truth",2⟩ 0 (.tuple [])
theorem gateOp_sem (all op a b:Nat):program.value 18 [.nat op,.nat a,.nat b,.nat all]=some (.nat (maskOp all op a b)) := by
 readC val_gateOp body_gateOp
 simp only [Network.ebit_nat,maskOp]
 by_cases h0:op=0
 · simp [h0]
 · by_cases h1:op=1
   · simp [h0,h1]
   · by_cases h2:op=2 <;> simp [h0,h1,h2]
theorem inputs_sem (n i:Nat)(hi:i≤n)(cols:List Nat):
 program.value 19 [.nat i,.nat n,.nat (2^n),linked cols]=some (linked (((List.range' i (n-i)).map (Network.makeColumn n)).reverse++cols)) := by
 readC val_inputs body_inputs
 by_cases he:i=n
 · subst i;simp [ebit]
 · have hl:i<n:=by omega
   simp only [Network.ebit_nat,he,ite_false,Nat.reduceEqDiff]
   rw [columnC n i]
   simp only [Option.bind_some]
   change program.value 19 [.nat (i+1),.nat n,.nat (2^n),linked (Network.makeColumn n i::cols)] = _
   rw [inputs_sem n (i+1) (by omega)]
   have hs:n-i=(n-(i+1))+1:=by omega
   rw [hs,List.range'_succ,List.map_cons,List.reverse_cons,List.append_assoc]
   rfl
termination_by n-i
decreasing_by omega
theorem input_start (n:Nat):program.value 19 [.nat 0,.nat n,.nat (2^n),linked []]=some (linked (initMasks n)) := by
 have h:=inputs_sem n 0 (Nat.zero_le _) []
 simpa [initMasks,List.range_eq_range',Nat.sub_zero] using h
theorem read_valid (n:Nat)(cols:List Nat)(k:Nat)(hl:cols.length=k)(i:Nat)(hi:i<k):
 program.value 7 [linked cols,.nat (k-1-i)]=some (.nat (readLine 0 cols i)) := by
 rw [←hl];exact atC cols _ (by omega)
theorem gates_sem (n all:Nat)(pre rest:List Gate)(cols:List Nat)(hl:cols.length=n+pre.length)(hv:validAt (n+pre.length) rest):
 program.value 20 [.nat n,gatesVal (pre++rest),.nat (pre++rest).length,.nat pre.length,linked cols,.nat all]=some (linked (maskRun all cols rest)) := by
 induction rest generalizing pre cols with
 | nil=>readC val_gates body_gates;simp [ebit,maskRun]
 | cons g gs ih=>
   have hle:pre.length<(pre++g::gs).length:=by simp
   have hneq:pre.length≠(pre++g::gs).length:=by omega
   have hget:(getEvent (gatesVal (pre++g::gs)) (.nat pre.length)).2=gateVal g := by simp [gatesVal,getEvent,List.map_append]
   obtain ⟨hg,hgs⟩:=hv
   obtain ⟨ho,ha,hb,hn⟩:=hg
   readC val_gates body_gates
   simp only [Network.ebit_nat,hneq,ite_false,Nat.reduceEqDiff,hget]
   simp only [gateVal,getEvent,List.getElem?_cons_zero,List.getElem?_cons_succ,Network.sub_nat]
   rw [read_valid n cols (n+pre.length) hl g.a ha]
   simp only [Option.bind_some]
   rw [read_valid n cols (n+pre.length) hl g.b hb]
   simp only [Option.bind_some,gateOp_sem,maskRun]
   have he:(pre++[g])++gs=pre++g::gs:=by simp
   have hh:=ih (pre++[g]) (maskStep all g cols) (by simp [maskStep,hl];omega) (by simpa [Nat.add_assoc] using hgs)
   rw [he] at hh
   simp only [List.length_append,List.length_singleton] at hh ⊢
   exact hh
end LoomE4.Circuits
