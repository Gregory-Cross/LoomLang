import Shelf4.Pell.Input
/-
Program 10 on rows of another form than three naturals.
-/
namespace LoomE4.ShelfPell
open LoomE3.Pell LoomE3.Pell501
set_option maxRecDepth 100000
set_option maxHeartbeats 2000000
set_option linter.unusedSimpArgs false
def lengthFlag (v:Value) (n:Nat) : Nat :=
  match v with | .tuple vs => if vs.length=n then 1 else 0 | _=>0
theorem lengthTag (v:Value) (n:Nat) :
    program.value 7 [(primEvent .compare (lengthEvent v).2 (.nat n)).2] = some (.nat (lengthFlag v n)) := by
  cases v with
  | nat a => exact eqtag_none
  | case c j v => exact eqtag_none
  | tuple vs => exact eqtag_nat vs.length n

macro "readAt" l:Lean.Parser.Tactic.location : tactic => `(tactic| simp (config := {maxSteps:=1000000}) (disch := decide) only [ev_loc,ev_lit,ev_let,ev_call,ev_tup,ev_prim,ev_len,ev_get,ev_onLoc,ev_onCall,ev_cmp,ev_test,evs,evArms,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ] $l)
theorem main_shape (v:Value) (h:program.value 5 [v]=some yes) :
    ∃ d x y mode a0 per, v=.tuple [.nat d,.nat x,.nat y,.nat mode,.nat a0,.tuple per] := by
  rw [PellGenerated.main_value,PellGenerated.body_main] at h
  readAt at h
  simp only [lengthTag,Option.bind_some,cmp_nat,ev_cas,ev_lit] at h
  cases v with
  | nat n => simp [lengthFlag,no,yes,truth,Value.empty] at h
  | case c j v => simp [lengthFlag,no,yes,truth,Value.empty] at h
  | tuple vs =>
    by_cases hlen:vs.length=6
    · obtain ⟨vd,vx,vy,vm,va,vp,rfl⟩ : ∃ d x y mode a0 per, vs=[d,x,y,mode,a0,per] := by
        rcases vs with _|⟨d, _|⟨x, _|⟨y, _|⟨mode, _|⟨a0, _|⟨per, _|⟨v,vs⟩⟩⟩⟩⟩⟩⟩ <;> simp at hlen ⊢
      simp only [lengthFlag,hlen,ite_true,Nat.reduceLT,ite_false,ite_true,eq_self,Option.bind_some,get_nat,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,isnat_value,cmp_nat] at h
      cases vd with
      | tuple _ => simp [natFlag,yes,truth,Value.empty] at h
      | case _ _ _ => simp [natFlag,yes,truth,Value.empty] at h
      | nat d =>
        simp [natFlag] at h
        cases vx with
        | tuple _ => simp [natFlag,yes,truth,Value.empty] at h
        | case _ _ _ => simp [natFlag,yes,truth,Value.empty] at h
        | nat x =>
          simp [natFlag] at h
          cases vy with
          | tuple _ => simp [natFlag,yes,truth,Value.empty] at h
          | case _ _ _ => simp [natFlag,yes,truth,Value.empty] at h
          | nat y =>
            simp [natFlag] at h
            cases vm with
            | tuple _ => simp [natFlag,yes,truth,Value.empty] at h
            | case _ _ _ => simp [natFlag,yes,truth,Value.empty] at h
            | nat mode =>
              simp [natFlag] at h
              cases va with
              | tuple _ => simp [natFlag,yes,truth,Value.empty] at h
              | case _ _ _ => simp [natFlag,yes,truth,Value.empty] at h
              | nat a0 =>
                simp [natFlag] at h
                cases vp with
                | tuple per => exact ⟨d,x,y,mode,a0,per,rfl⟩
                | nat n =>
                  simp [lengthEvent,Value.none,natFlag,isnat_value,cmp_nat,mul_value,add_nat,yes,truth,Value.empty] at h
                | case c j v =>
                  simp [lengthEvent,Value.none,natFlag,isnat_value,cmp_nat,mul_value,add_nat,yes,truth,Value.empty] at h
    · simp [lengthFlag,hlen,yes,truth,Value.empty] at h

theorem loop_shape (d a0:Nat) (per:List Value) (i mp dp ap p2 p1 q2 q1 odd mode x y:Nat) (hi:i<per.length)
    (h:program.value 4 (loopArgs d a0 per i mp dp ap p2 p1 q2 q1 odd mode x y)=some yes) :
    ∃ r:LoomE3.Pell501.Row, per[i]?=some (pv r) := by
  have hh:(getEvent (.tuple per) (.nat i)).2 = per[i] := by simp [get_nat,List.getElem?_eq_getElem hi]
  rw [PellGenerated.loop_value,PellGenerated.body_loop] at h
  simp only [loopArgs] at h
  readAt at h
  simp only [hh,lengthTag,Option.bind_some,cmp_nat,ev_cas,ev_lit] at h
  generalize hw:per[i]=w at h
  cases w with
  | nat n => simp [lengthFlag,yes,truth,Value.empty] at h
  | case c j v => simp [lengthFlag,yes,truth,Value.empty] at h
  | tuple ws =>
    by_cases hl:ws.length=3
    · obtain ⟨vm,vz,va,rfl⟩ : ∃ m z a, ws=[m,z,a] := by
        rcases ws with _|⟨m,_|⟨z,_|⟨a,_|⟨w,ws⟩⟩⟩⟩ <;> simp at hl ⊢
      simp only [lengthFlag,hl,ite_true,Nat.reduceLT,ite_false,ite_true,eq_self,Option.bind_some,get_nat,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,isnat_value,cmp_nat] at h
      cases vm with
      | tuple _ => simp [natFlag,yes,truth,Value.empty] at h
      | case _ _ _ => simp [natFlag,yes,truth,Value.empty] at h
      | nat m =>
        simp [natFlag] at h
        cases vz with
        | tuple _ => simp [natFlag,yes,truth,Value.empty] at h
        | case _ _ _ => simp [natFlag,yes,truth,Value.empty] at h
        | nat z =>
          simp [natFlag] at h
          cases va with
          | tuple _ => simp [natFlag,yes,truth,Value.empty] at h
          | case _ _ _ => simp [natFlag,yes,truth,Value.empty] at h
          | nat a => exact ⟨(m,z,a),by rw [List.getElem?_eq_getElem hi,hw]; rfl⟩
    · simp [lengthFlag,hl,yes,truth,Value.empty] at h
end LoomE4.ShelfPell
