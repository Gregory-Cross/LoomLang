import Text.Source
import LoomE3.Admission
open LoomText LoomE3
def big : Nat := 2^64 + 1
def progs : List (String × Source) := [
  ("number", ⟨[("mark", 2^65)], "main", "x", .op "c" (.cas ⟨"mark", 2^65⟩ big) (.cons (.loc "a" 0) .nil)⟩),
  ("twice", ⟨[("mark", 5), ("mark", 5)], "main", "x", .op "c" (.cas ⟨"mark", 5⟩ 2) (.cons (.loc "a" 0) .nil)⟩)]
def main (a : List String) : IO Unit := do
  for (n, p) in progs do
    let digest ← IO.FS.readFile s!"{a.head!}/{n}.sha"
    let t := String.ofList (p.tree digest.trimAscii.toString.toList .a3b []).print
    IO.FS.writeFile s!"{a.head!}/{n}.c" t
    IO.println s!"{n}: accepts = {accepts t p}, admitted = {(p.program fun _ => none).admitted}"
