import Inverse
import PellLocal
import RejectSites
open LoomE3 Shelf10 Proof506 RejectSites511 PellLocal511 LoomE3.LocalEval
namespace RoadComparison511
set_option maxRecDepth 100000
set_option maxHeartbeats 1000000

/-- Applied inverse on the actual loop's first row selection and first analysis.
The computation may return any value; the selected row and length-three arm
are recovered, not assumed. Further guards need analogous subject witnesses. -/
theorem firstRowAndArm (d a0 x y i mp dp ap p2 p1 q2 q1 odd M Z A : Nat) (rs : List Value)
    (hrow : rs[i]?=some (.tuple [.nat M,.nat Z,.nat A])) (v : Value) (p : Pair)
    (h : Computes shelf
      [.nat d,.nat a0,.tuple rs,.nat rs.length,.nat i,.nat mp,.nat dp,.nat ap,.nat p2,.nat p1,.nat q2,.nat q1,.nat odd,.nat 0,.nat x,.nat y]
      (root loopDef) v p) :
    ∃ price, Computes shelf
      [.empty,.tuple [.nat M,.nat Z,.nat A],.nat d,.nat a0,.tuple rs,.nat rs.length,.nat i,.nat mp,.nat dp,.nat ap,.nat p2,.nat p1,.nat q2,.nat q1,.nat odd,.nat 0,.nat x,.nat y]
        at_loop_s14 v price := by
  let η : List Value := [.nat d,.nat a0,.tuple rs,.nat rs.length,.nat i,.nat mp,.nat dp,.nat ap,.nat p2,.nat p1,.nat q2,.nat q1,.nat odd,.nat 0,.nat x,.nat y]
  let r : Value := .tuple [.nat M,.nat Z,.nat A]
  have hh : Computes shelf η (.letIn ⟨"loop","s0"⟩ at_loop_s1 at_loop_s4) v p := h
  obtain ⟨u,pa,pb,ha,hb,_⟩ := LoomE3.Inverse.let_inv hh
  have hg : Computes shelf η at_loop_s1 r (localQuote.price+localQuote.price+Quote.price (.known .getInside (2+bits i) 0)) :=
    computes_get_inside (computes_loc rfl) (computes_loc rfl) hrow
  have hu := (LoomE3.Inverse.computes_unique ha hg).1
  subst u
  have hx : Computes shelf (r::η) (.caseOf ⟨"loop","s4"⟩ at_loop_s5 order [(0,at_loop_s12),(1,at_loop_s14),(2,at_loop_s655)] none) v pb := hb
  obtain ⟨u,ps,hs,hr⟩ := LoomE3.Inverse.analysis_inv hx
  have hlocal : eval oracle 20 (r::η) at_loop_s5 = some (.value (.case order 1 .empty)) := rfl
  obtain ⟨q,hq⟩ : ∃ q, Computes shelf (r::η) at_loop_s5 (.case order 1 .empty) q := sound oracle_sound _ _ _ _ hlocal
  have hu := (LoomE3.Inverse.computes_unique hs hq).1
  subst u
  rcases hr with ⟨env',body,rprice,hsel,hbody,_⟩ | ⟨hn,_,_⟩
  · have hh' : analyse (r::η) order [(0,at_loop_s12),(1,at_loop_s14),(2,at_loop_s655)] none (.case order 1 .empty) =
      some (.eval (Value.empty::r::η) at_loop_s14) := rfl
    rw [hh'] at hsel
    injection hsel with he
    injection he with henv hbodyeq
    subst env';subst body
    -- The actual branch payload stands before the already selected row.
    exact ⟨rprice,hbody⟩
  · have hh' : analyse (r::η) order [(0,at_loop_s12),(1,at_loop_s14),(2,at_loop_s655)] none (.case order 1 .empty) =
      some (.eval (Value.empty::r::η) at_loop_s14) := rfl
    rw [hh'] at hn
    cases hn
#print axioms firstRowAndArm
end RoadComparison511
