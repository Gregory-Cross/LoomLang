import LoomE3.Rules
namespace LoomE3.TraceCap667
/-- For actual paid trace events, a count bound and per-event pair bound imply
the total pair bound. No termination or semantic invariant is assumed silently. -/
theorem counted (events:List Event)(q:Pair)(h:∀ e∈events,e.work≤q.W ∧ e.cons≤q.C):
 total events ≤ ⟨events.length*q.W,events.length*q.C⟩ := by
 induction events with
 | nil=>simp [total,Pair.le_def]
 | cons e es ih=>
   have he:=h e (by simp)
   have ht:=ih (fun a ha=>h a (by simp [ha]))
   simp only [Pair.le_def,total,List.length_cons,Nat.succ_mul] at *
   exact ⟨by omega,by omega⟩
def budget11 (M:Nat):Pair:=
 let B:=bits (4*M+4)
 let K:=233*M*M+1037*M+977
 ⟨K*(5*B+4*bits (4*B+4)+3),K*(B+1)⟩
theorem paid_if_counted {P:Program}{x:Value}{k:Pair}{o:Outcome}{M:Nat}
 (_run:Runs P none x k o)
 (hn:o.trace.length≤233*M*M+1037*M+977)
 (hq:∀ e∈o.trace,e.work≤5*bits (4*M+4)+4*bits (4*bits (4*M+4)+4)+3 ∧ e.cons≤bits (4*M+4)+1):
 total o.trace≤budget11 M := by
 have h:=counted o.trace ⟨5*bits (4*M+4)+4*bits (4*bits (4*M+4)+4)+3,bits (4*M+4)+1⟩ hq
 exact ⟨Nat.le_trans h.1 (Nat.mul_le_mul_right _ hn),Nat.le_trans h.2 (Nat.mul_le_mul_right _ hn)⟩
#print axioms paid_if_counted
end LoomE3.TraceCap667
