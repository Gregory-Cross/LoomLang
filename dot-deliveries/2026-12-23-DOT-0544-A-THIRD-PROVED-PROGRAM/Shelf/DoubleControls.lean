import Shelf.DoubleScope
open LoomE3 LoomE3.ShelfDouble

def status : End → String
  | .returned (.case c j (.tuple [])) => c.name++"."++toString j
  | .returned _ => "other-return"
  | .cut r => if r.axis=.work then "cut.work" else "cut.construction"
  | .interrupted .. => "interrupted"
  | .failed .. => "failed"
  | .malformed => "malformed"

def cases : List (Value × Pair × String × Pair) := [
  (input 6 3,⟨1000,200⟩,"truth.1",⟨80,5⟩),
  (input 6 2,⟨1000,200⟩,"truth.0",⟨80,5⟩),
  (input 0 0,⟨63,3⟩,"truth.1",⟨63,3⟩),
  (input 2 1,⟨67,4⟩,"truth.1",⟨67,4⟩),
  (input 3 1,⟨67,4⟩,"truth.0",⟨67,4⟩),
  (input 4 1,⟨64,4⟩,"truth.0",⟨64,4⟩),
  (input 4 2,⟨80,5⟩,"truth.1",⟨80,5⟩),
  (input 1 0,⟨63,3⟩,"truth.0",⟨63,3⟩),
  (.tuple [.nat 2,.nat 1,no],⟨67,4⟩,"truth.1",⟨67,4⟩),
  (.nat 4,⟨24,0⟩,"option.0",⟨24,0⟩),
  (.tuple [],⟨20,0⟩,"option.0",⟨20,0⟩),
  (.tuple [.nat 2],⟨21,0⟩,"option.0",⟨21,0⟩),
  (.tuple [no,.nat 1],⟨42,2⟩,"option.0",⟨42,2⟩),
  (input 2 1,⟨13,0⟩,"cut.work",⟨13,0⟩),
  (input 2 1,⟨37,1⟩,"cut.construction",⟨13,0⟩),
  (input 2 1,⟨37,2⟩,"cut.work",⟨37,2⟩),
  (input 2 1,⟨66,4⟩,"cut.work",⟨66,4⟩),
  (input 2 1,⟨67,3⟩,"cut.construction",⟨38,2⟩)]

def main : IO Unit := do
  for (x,k,want,p) in cases do
    let o := outcome program none x k
    if status o.result != want || total o.trace != p then
      throw (IO.userError s!"control failed {repr x}: {status o.result} {repr (total o.trace)}")
    IO.println s!"{status o.result} paid={repr (total o.trace)}"
  for (site,after,price) in [("test",After.beforeQuote,⟨38,2⟩),("test",After.hold,⟨38,2⟩),
                              ("test",After.commit,⟨66,4⟩),("yes",After.commit,⟨67,4⟩)] do
    let schedule := some (⟨s site,1,after,"reader-control"⟩ : Interrupt)
    let o := outcome program schedule (input 2 1) ⟨67,4⟩
    if status o.result != "interrupted" || total o.trace != price then
      throw (IO.userError s!"scheduled {site} {repr after}: {status o.result} {repr (total o.trace)}")
    IO.println s!"scheduled {site} {repr after}: interrupted paid={repr (total o.trace)}"
  IO.println "22/22 healthy model controls passed"
