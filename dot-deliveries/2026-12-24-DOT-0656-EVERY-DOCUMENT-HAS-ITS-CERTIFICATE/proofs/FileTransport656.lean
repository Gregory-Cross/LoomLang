import FileGraphs656
namespace LoomE4.FileExamples656
open Decode

-- This theorem carries the outer accepted document and exact paid result
-- through the conditional equality of the actual graph and hand graph.
theorem file_transport {bytes : ByteArray} {d : Document} {st : Decode.Start}
    {p : Program} {x : Value} {g : Pair} {v : Nat} {paid : Pair}
    (hd : documentOfBytes bytes = .ok d) (hg : d.grounds = [])
    (hs : d.start = .ok st) (hp : st.program=p) (hx : st.input=x)
    (hk : st.allowance=g) (hσ : st.schedule=none)
    (hr : ∃ o, Runs p none x g o ∧ o.result = .returned (.nat v) ∧ total o.trace=paid) :
    ∃ dd ss o, documentOfBytes bytes = .ok dd ∧ dd.grounds = [] ∧ dd.start = .ok ss ∧
      Runs ss.program ss.schedule ss.input ss.allowance o ∧
      o.result = .returned (.nat v) ∧ total o.trace=paid := by
  obtain ⟨o,hr,hv,ht⟩ := graph_to_file hd hg hs hp hx hk hσ hr
  exact ⟨d,st,o,hd,hg,hs,hr,hv,ht⟩

#print axioms file_transport
#print axioms file_of_project
end LoomE4.FileExamples656
