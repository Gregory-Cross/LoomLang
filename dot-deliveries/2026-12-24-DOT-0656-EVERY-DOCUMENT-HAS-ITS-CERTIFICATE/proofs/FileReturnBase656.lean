import LoomE4.Decode
import LoomE4.Total

namespace LoomE4.FileExamples656
open Decode

set_option maxRecDepth 100000
set_option maxHeartbeats 20000000

def project (bytes : ByteArray) : Option Nat :=
  match documentOfBytes bytes with
  | .error _ => none
  | .ok d =>
    if d.grounds != [] then none else
    match d.start with
    | .error _ => none
    | .ok s =>
      match runFor s.program s.schedule 500 (LoomE4.start s.input s.allowance) with
      | some o => match o.result with | .returned (.nat v) => some v | _ => none
      | none => none

def FileReturns (bytes : ByteArray) (v : Nat) : Prop :=
  ∃ d s o, documentOfBytes bytes = .ok d ∧ d.grounds = [] ∧ d.start = .ok s ∧
    Runs s.program s.schedule s.input s.allowance o ∧ o.result = .returned (.nat v)

theorem file_of_project {bytes v} (h : project bytes = some v) : FileReturns bytes v := by
  unfold project at h
  split at h
  · contradiction
  · rename_i d hd
    split at h
    · contradiction
    · rename_i hg
      have hg' : d.grounds = [] := by simpa using hg
      split at h
      · contradiction
      · rename_i s hs
        split at h
        · rename_i o ho
          have hr : Runs s.program s.schedule s.input s.allowance o := runFor_ends ho
          split at h <;> try contradiction
          rename_i n hn
          have hnv : n=v := Option.some.inj h
          subst v
          exact ⟨d,s,o,hd,hg',hs,hr,hn⟩
        · contradiction


end LoomE4.FileExamples656
