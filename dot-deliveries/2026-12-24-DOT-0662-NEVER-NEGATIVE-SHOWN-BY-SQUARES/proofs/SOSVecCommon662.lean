import SOSValue662
namespace LoomE4.SOS662
open _root_.SOS662
set_option maxRecDepth 80000
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
set_option linter.unusedVariables false

theorem rawMap {α:Type}(f:α→Value)(xs:List α)(i:Nat)(h:i<xs.length):
 ((xs.map f)[i]?)=some (f xs[i]) :=by simp [List.getElem?_eq_getElem h]
theorem drop_at {α:Type}(xs:List α)(i:Nat)(d:α)(h:i<xs.length):
 xs.drop i=xs[i]?.getD d::xs.drop (i+1):=by rw [List.drop_eq_getElem_cons h];simp [List.getElem?_eq_getElem h]
theorem nat_value (x:Nat):program.value 0 [.nat x]=some yes:=by
 rw [f_nat];simp [natBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,yes,tv]
theorem pair_add_value (p q:NP):program.value 15 [pv p,pv q]=some (pv (plusP p q)):=by
 rw [f_addPair];simp [addPairBody,ev,evs,primEvent,getEvent,pv,plusP]
theorem pair_mul_value (p q:NP):program.value 16 [pv p,pv q]=some (pv (timesP p q)):=by
 rw [f_mulPair];simp [mulPairBody,ev,evs,primEvent,getEvent,pv,timesP]
theorem pair_scale_value (w:Nat)(p:NP):program.value 17 [pv p,.nat w]=some (pv (scaleP w p)):=by
 rw [f_scalePair];simp [scalePairBody,ev,evs,primEvent,getEvent,pv,scaleP,Nat.mul_comm]
theorem pair_same_value (p q:NP):program.value 21 [pv p,pv q]=some (tv (decide (p.1+q.2=p.2+q.1))):=by
 rw [f_samePair]
 by_cases he:p.1+q.2=p.2+q.1
 · have hlt:¬p.1+q.2<p.2+q.1:=by omega
   simp [samePairBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,pv,getEvent,he,hlt]
 · by_cases hlt:p.1+q.2<p.2+q.1 <;> simp [samePairBody,ev,evs,evArms,evElse,primEvent,orderOf,truth,order,Value.empty,tv,pv,getEvent,he,hlt]
#print axioms pair_same_value
end LoomE4.SOS662
