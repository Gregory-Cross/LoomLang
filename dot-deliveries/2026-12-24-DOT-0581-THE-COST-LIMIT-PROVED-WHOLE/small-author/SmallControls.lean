import Double581
import Seven581
namespace LoomE4.SmallControls

example : Returns Double581.program (.nat 3) .none ⟨22,0⟩ := Double581.whole _
example : Returns Double581.program (.tuple [.nat 6]) .none ⟨22,0⟩ := Double581.whole _
example : Returns SmallSevenGenerated.program (.tuple [.nat 3,.nat 3]) (.nat 0) ⟨45,2⟩ := Seven581.whole _
example : Returns SmallSevenGenerated.program (.tuple [.nat 3,.nat 2]) (.nat 1) ⟨74,3⟩ := Seven581.whole _
example : Behaves SmallSevenGenerated.program none (.tuple [.nat 2,.nat 3]) (.failed 1 [orderOf 2 3,.nat 2,.nat 3]) ⟨44,2⟩ := Seven581.whole _
example : Behaves SmallSevenGenerated.program none (.nat 3) (.failed 1 [.none,.none,.none]) ⟨21,0⟩ := Seven581.whole _

def category : End → String
  | .returned (.nat n) => s!"nat {n}"
  | .returned (.case c j (.tuple [])) =>
    if c=truth then s!"truth {j}" else if c=option ∧ j=0 then "none" else "other"
  | .failed _ _ => "failed"
  | .cut _ => "cut"
  | _ => "other"

def rows : List (String × Program × Value × String × Pair) := [
  ("06-yes",Double581.program,.tuple [.nat 6,.nat 3],"truth 1",⟨80,5⟩),
  ("06-no",Double581.program,.tuple [.nat 6,.nat 2],"truth 0",⟨80,5⟩),
  ("06-malformed-nat",Double581.program,.nat 3,"none",⟨22,0⟩),
  ("06-malformed-single",Double581.program,.tuple [.nat 6],"none",⟨22,0⟩),
  ("07-eq",SmallSevenGenerated.program,.tuple [.nat 3,.nat 3],"nat 0",⟨45,2⟩),
  ("07-gt",SmallSevenGenerated.program,.tuple [.nat 3,.nat 2],"nat 1",⟨74,3⟩),
  ("07-lt",SmallSevenGenerated.program,.tuple [.nat 2,.nat 3],"failed",⟨44,2⟩),
  ("07-malformed",SmallSevenGenerated.program,.nat 3,"failed",⟨21,0⟩)]

def test (name : String) (p : Program) (x : Value) (want : String) (grant : Pair) (paid : Option Pair) : IO Unit := do
  match runFor p none 10000 (start x grant) with
  | none => IO.println s!"{name}: NOT RUN TO COMPLETION (10,000 bound)"
  | some o =>
    let a := total o.trace
    let w := category o.result
    let ok := (w==want) && (match paid with | none=>true | some k => decide (k=a))
    IO.println s!"{name}: {if ok then "MATCH" else "DIFF"} result={w} W={a.W} C={a.C}"
def panel : IO Unit := do
  for (name,p,x,want,k) in rows do
    test (name++"-exact") p x want k (some k)
    test (name++"-W-short") p x "cut" ⟨k.W-1,k.C⟩ none
    if k.C>0 then test (name++"-C-short") p x "cut" ⟨k.W,k.C-1⟩ none

#eval panel
end LoomE4.SmallControls
