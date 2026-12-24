import Shelf.Walk.ValueGuard
import Shelf.Walk.ValueLocal
namespace LoomE3.ShortestShelf
open CertifiedWalk
open Edges
set_option maxRecDepth 30000
set_option linter.unusedSimpArgs false
def fwdGood (q:Input) (e:Edges.Edge) : Bool := markedForward (q.S[e.u-1]?.getD 0) (q.S[e.v-1]?.getD 0)
theorem fwdFields (q:Input) (hg:q.G.all (Edges.Edge.good q.n)=true) (hs:q.S.length=q.n) :
    ∀ e∈q.G, program.value 11 [maskVal q.S,.nat e.u,.nat e.v] = some (Edges.bool (fwdGood q e)) := by
  intro e he
  obtain ⟨⟨hu,hu'⟩,⟨hv,hv'⟩,_⟩:=Edges.Edge.good_iff.1 (List.all_eq_true.1 hg e he)
  let x:=q.S[e.u-1]'(by omega)
  let y:=q.S[e.v-1]'(by omega)
  have hx:ck q.S e.u x:=List.getElem?_eq_getElem (by omega)
  have hy:ck q.S e.v y:=List.getElem?_eq_getElem (by omega)
  have hh:=forward_value q.S e.u e.v x y hx hy
  unfold ck at hx hy
  simpa [fwdGood,hx,hy] using hh
def noPathOK (q:Input) : Bool :=
 (q.S.length==q.n) && q.S.all maskGood &&
 ((q.S[q.s-1]?.getD 0)==1) && ((q.S[q.t-1]?.getD 0)==0) && q.G.all (fwdGood q)
theorem noPath_value (q:Input) (hc:checkOK q=true) :
    program.value 19 (argsCert q (noPathCert q)) = some (if noPathOK q then noPathResult else Edges.no) := by
  have ⟨_,hs,ht,hg⟩ : (1≤q.n) ∧ isVertex q.n q.s=true ∧ isVertex q.n q.t=true ∧ q.G.all (Edges.Edge.good q.n)=true := by simpa [checkOK] using hc
  have ⟨hsl,hsu⟩ : 1≤q.s ∧ q.s≤q.n := by simpa [isVertex] using hs
  have ⟨htl,htu⟩ : 1≤q.t ∧ q.t≤q.n := by simpa [isVertex] using ht
  rw [noPath_def,noPathBody]
  have hm:=mask_value q.S q.n
  by_cases H:(q.S.length==q.n && q.S.all maskGood)=true
  · have hlen:q.S.length=q.n:=by simp at H; exact H.1
    have hAll:q.S.all maskGood=true:=by simpa only [hlen,beq_self_eq_true,Bool.true_and] using H
    let x:=q.S[q.s-1]'(by omega)
    let y:=q.S[q.t-1]'(by omega)
    have hx:ck q.S q.s x:=List.getElem?_eq_getElem (by omega)
    have hy:ck q.S q.t y:=List.getElem?_eq_getElem (by omega)
    have hf:=edgesForward_value q (fwdGood q) (fwdFields q hg hlen) 0 (by omega)
    simp only [List.drop_zero] at hf
    rw [H] at hm
    simp (config := {maxSteps:=1000000}) only [argsCert,noPathCert,guard_value,ev_call,ev_let,ev_loc,ev_lit,ev_len,ev_get,ev_prim,evs,
      List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,len_tuple,get_nat,Option.getD,List.length_cons,List.length_nil,
      eq_value,guard_bool,sub_nat,hm,mask_get _ _ _ hx,mask_get _ _ _ hy,hf]
    unfold ck at hx hy
    by_cases Hx:x=1 <;> by_cases Hy:y=0 <;> by_cases Hg:q.G.all (fwdGood q)=true <;>
      simp [Hx,Hy,Hg,eq_value,guard_bool,Edges.bool,Edges.no,noPathResult,Value.empty,truth,onCase,noPathOK,hlen,hAll,hx,hy]
  · have Hf: (q.S.length==q.n && q.S.all maskGood)=false := Bool.eq_false_iff.mpr H
    rw [Hf] at hm
    simp (config := {maxSteps:=1000000}) only [argsCert,noPathCert,guard_value,ev_call,ev_let,ev_loc,ev_lit,ev_len,ev_get,ev_prim,evs,
      List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,len_tuple,get_nat,Option.getD,List.length_cons,List.length_nil,
      eq_value,guard_bool,hm]
    simp [Edges.no,Edges.bool,Value.empty,truth,onCase,noPathOK,Hf]
#print axioms noPath_value
end LoomE3.ShortestShelf
