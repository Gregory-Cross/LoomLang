import CoreRepaired
/- Reviewer's recount, card 0238: the author's 27 panel programs typed in as Core starts and run with Core's `next` (not the author's Python). -/
open LoomTrial
def tn : VName := .pool "pair"
def st (off : VName) (d : List (Site × Op)) (f : List (Site × Op)) (mark : Option Marker) (g : Pair) (gr : List String := []) : Start :=
  let s := makeStart "r" d g off [(tn,.tuple [one,one])] []
  {s with defs := s.defs ++ [("f",⟨["p"],"h",f⟩)], schedule := mark.map fun m => ⟨⟨"d","r"⟩,1,m,"x"⟩, grounds := gr}
def A1 : Site × Op := ("a",.literal "one")
def A3 : Site × Op := ("a",.literal "three")
def Ap : Site × Op := ("a",.localRef "d.p")
def B1 : Site × Op := ("b",.literal "one")
def B3 : Site × Op := ("b",.literal "three")
def idf : List (Site × Op) := [("h",.localRef "p")]
def base : List (String × VName × List (Site × Op) × List (Site × Op)) := [
  ("local",one,[("r",.localRef "d.p")],idf), ("literal",one,[("r",.literal "three")],idf), ("empty",one,[("r",.makeTuple [])],idf),
  ("one-field",one,[("r",.makeTuple ["a"]),Ap],idf), ("two-fields",one,[("r",.makeTuple ["a","b"]),A1,B3],idf), ("equal-fields",one,[("r",.makeTuple ["a","b"]),A1,B1],idf),
  ("let",one,[("r",.binding "x" "a" "b"),Ap,("b",.localRef "x")],idf), ("get-in",tn,[("r",.getField "a" "b"),Ap,B1],idf), ("get-kind",one,[("r",.getField "a" "b"),Ap,B1],idf),
  ("length-tuple",tn,[("r",.getLength "a"),Ap],idf), ("length-kind",one,[("r",.getLength "a"),Ap],idf), ("add-equal",one,[("r",.add "a" "a"),A1],idf),
  ("add-different",one,[("r",.add "a" "b"),A1,B3],idf), ("sub-zero",one,[("r",.sub "a" "a"),Ap],idf), ("sub-width",one,[("r",.sub "a" "b"),A3,B1],idf),
  ("call",one,[("r",.call "f" ["a"]),Ap],idf), ("recurring",one,[("r",.call "f" ["a"]),Ap],[("h",.call "f" ["b"]),("b",.localRef "p")])]
def all27 : List (String × (Pair → Start)) :=
  base.map (fun (n,o,d,f) => (n,st o d f none)) ++
  (base.filter fun (n,_) => n ∈ ["empty","add-equal","call"]).flatMap (fun (n,o,d,f) => [Marker.beforeQuote,.hold,.commit].map fun m => (n ++ reprStr m,st o d f (some m))) ++
  [("pre-entry",fun g => st one [("r",.localRef "d.p")] idf none g ["ground"])]
def key (m : Machine) : String := match m.ctrl with
  | .returned _ => "returned" | .preEntry _ => "pre-entry" | .outside r => "OUTSIDE " ++ r
  | .cut t => (match t.reason with | .work => "work" | .construction => "construction" | .host .beforeQuote _ => "host.beforeQuote" | .host .hold _ => "host.hold" | .host .commit _ => "host.commit")
  | _ => "not final"
def main : IO Unit := do
  let gs : List Pair := (List.range 41).flatMap fun w => (List.range 5).map fun c => ⟨w,c⟩
  let mut ends : List (String × Nat) := []
  let mut (runs, ord, suf, non) := (0,0,0,0)
  for (_,f) in all27 do
    for g in gs do
      let s := f g
      let m := (runFor s 2000 (initialMachine s)).getD (initialMachine s)
      let k := key m
      runs := runs+1
      ends := match ends.lookup k with | none => (k,1)::ends | some n => (k,n+1)::ends.filter (·.1 != k)
      for h in gs do
        let le := g.w ≤ h.w && g.c ≤ h.c
        if le then ord := ord+1
        if k == "returned" && m.st.spent.w ≤ h.w && m.st.spent.c ≤ h.c then
          suf := suf+1
          if !le then non := non+1
  IO.println s!"programs {all27.length} grants {gs.length} runs {runs} ordered {ord} sufficient {suf} of them not ordered {non}"
  IO.println s!"{ends}"
