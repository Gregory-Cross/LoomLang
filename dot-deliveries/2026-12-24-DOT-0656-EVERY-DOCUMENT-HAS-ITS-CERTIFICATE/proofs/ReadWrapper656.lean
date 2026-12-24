import ParserStable656
namespace LoomE4.Reader656
open LoomE4.Decode

def readWith (fuel:Nat)(text:String):R J := do
  let (v, rest) ← readValueFuel fuel 64 text.toList
  if skip rest = [] then .ok v else .error "document: trailing input"

theorem read_wrapper (text:String):
    read text=readWith (2*text.toList.length+4) text := rfl
theorem readWith_stable {fuel more:Nat}(h:fuel≤more)(text:String):
    Stable (readWith fuel text) (readWith more text) := by
  unfold readWith
  apply stable_bind ((stable_all fuel).1 more h 64 text.toList)
  intro _; exact stable_refl _
theorem read_success_preserved (text:String)(j:J)(h:read text=.ok j)(more:Nat)
    (hb:2*text.toList.length+4≤more) : readWith more text=.ok j := by
  rw [read_wrapper] at h
  exact stable_success (readWith_stable hb text) h
theorem read_nonfuel_result_preserved (text:String)(more:Nat)
    (hb:2*text.toList.length+4≤more)(hn:read text≠.error sentinel):
    readWith more text=read text := by
  rw [read_wrapper] at hn ⊢
  exact (stable_of_no_sentinel (readWith_stable hb text) hn).symm
#print axioms read_wrapper
#print axioms read_success_preserved
#print axioms read_nonfuel_result_preserved
end LoomE4.Reader656
