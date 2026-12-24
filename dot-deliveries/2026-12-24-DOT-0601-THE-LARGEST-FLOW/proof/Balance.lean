import Shelf4.Flow.Typed
namespace LoomE4.FlowShelf
open FlowGenerated Flow16
set_option maxRecDepth 100000
set_option maxHeartbeats 20000000
set_option linter.unusedSimpArgs false
def localBalance (out inc i s t v:Nat) : Bool :=
 if i=s then decide (out=inc+v) else if i=t then decide (inc=out+v) else decide (out=inc)
theorem checkOne_mean (out inc i s t v:Nat) :
 program.value 7 [.nat out,.nat inc,.nat i,.nat s,.nat t,.nat v]=some (flag (localBalance out inc i s t v)) := by
 rw [checkOne_value,body_checkOne]
 simp only [ev_if,ev_loc,ev_call,ev_prim,ev_lit,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,eq_mean,pick_eq_nat,add_event,localBalance]
 by_cases h:i=s
 · simp [h,eqV,flag]
 · by_cases ht:i=t
   · subst i; simp [h,eqV,flag]
   · simp [h,ht,eqV,flag]
def balanceR (es:List Edge)(s t v:Nat) : Nat→Bool
 | 0=>true
 | k+1=>localBalance (outFlow es k) (inFlow es k) k s t v && balanceR es s t v k
theorem sum_full_out (es:List Edge)(i:Nat):
 program.value 8 [encEdges es,.nat es.length,.nat i,.nat 0,.nat 0]=some (.nat (outFlow es i)) := by
 have h:=sum_mean es es.length i 0 false (by omega)
 simpa [flag,accum_out] using h
theorem sum_full_in (es:List Edge)(i:Nat):
 program.value 8 [encEdges es,.nat es.length,.nat i,.nat 1,.nat 0]=some (.nat (inFlow es i)) := by
 have h:=sum_mean es es.length i 0 true (by omega)
 simpa [flag,accum_in] using h
theorem cut_full (es:List Edge)(cut:Nat):
 program.value 6 [encEdges es,.nat es.length,.nat cut,.nat 0]=some (.nat (cutCap es cut)) := by
 simpa using cut_mean es es.length cut 0 (by omega)
theorem balance_mean (es:List Edge)(k s t v:Nat) :
 program.value 9 [encEdges es,.nat es.length,.nat k,.nat s,.nat t,.nat v]=some (flag (balanceR es s t v k)) := by
 induction k with
 | zero=>rw [allBalance_value,body_allBalance];simp [ev_if,ev_call,ev_loc,ev_lit,evs,eq_mean,pick_eq_nat,flag,balanceR]
 | succ k ih=>
   rw [allBalance_value,body_allBalance]
   simp only [ev_if,ev_loc,ev_call,ev_let,ev_prim,ev_lit,evs,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,eq_mean,pick_eq_nat,Nat.succ_ne_zero,ite_false,sub_one_succ,sum_full_in,sum_full_out,checkOne_mean,pick_flag,ih,balanceR]
   cases localBalance (outFlow es k) (inFlow es k) k s t v <;> simp [flag]
theorem localBalance_eq {out inc i s t v:Nat}(hst:s≠t)
 (h:localBalance out inc i s t v=true) :
 out + (if i=t then v else 0)=inc+(if i=s then v else 0) := by
 unfold localBalance at h
 by_cases hs:i=s
 · subst i; simp [hst] at h ⊢; exact h
 · by_cases ht:i=t
   · subst i; simp [hs] at h ⊢; omega
   · simp [hs,ht] at h ⊢; exact h
theorem balanceR_all {es:List Edge}{n s t v:Nat}(hst:s≠t)
 (h:balanceR es s t v n=true) :
 ∀ i, i<n → outFlow es i+(if i=t then v else 0)=inFlow es i+(if i=s then v else 0) := by
 induction n with
 | zero=>intro i hi;omega
 | succ k ih=>
   simp only [balanceR,Bool.and_eq_true] at h
   intro i hi
   by_cases he:i=k
   · subst i;exact localBalance_eq hst h.1
   · exact ih h.2 i (by omega)
end LoomE4.FlowShelf
