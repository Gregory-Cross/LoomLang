import Text.Assumed
open LoomText4 LoomE4
def Two.source : Source := ⟨[], [⟨"main", ["x"], .plain (.op "c" (.call 1) (.cons (.loc "x1" 0) (.cons (.lit "n" "one") .nil)))⟩,
  ⟨"f", ["a", "b"], .ruled [⟨[.con1 option 1 (.con1 option 1 (.var "p")), .var "q"], .op "s" (.prim .add) (.cons (.loc "p1" 0) (.cons (.loc "q1" 1) .nil))⟩,
    ⟨[.var "u", .var "w"], .loc "w1" 1⟩]⟩]⟩
def Count.source : Source := ⟨[("peano", 2)], [⟨"main", ["x"], .plain (.op "c" (.call 1) (.cons (.loc "x1" 0) (.cons (.lit "n" "zero") .nil)))⟩,
  ⟨"f", ["a", "b"], .ruled [⟨[.con0 ⟨"peano", 2⟩ 0, .var "q"], .loc "q1" 0⟩,
    ⟨[.con1 ⟨"peano", 2⟩ 1 (.var "p"), .var "w"], .op "again" (.call 1) (.cons (.loc "p1" 0) (.cons (.op "s" (.prim .add) (.cons (.loc "w1" 1) (.cons (.lit "o" "one") .nil))) .nil))⟩,
    ⟨[.var "u", .var "y"], .op "g" (.call 2) (.cons (.loc "u1" 0) .nil)⟩]⟩,
  ⟨"g", ["z"], .ruled [⟨[.var "t"], .loc "t1" 0⟩]⟩]⟩
def look (n : String) (p : Source) : IO Unit := do
  let s ← IO.FS.readFile s!"texts/{n}.c.txt"
  match guess s.toList with
  | none => IO.println "no guess"
  | some t =>
    IO.println s!"{n} read {(LoomText4.read s).isSome} accepted {accepts s p}"
    let a := (String.ofList t.print).splitOn "\n"; let b := s.splitOn "\n"
    for (x, y) in a.zip b do if x ≠ y then IO.println s!"mine {x}\nits  {y}"; break
    let c := (String.ofList (p.tree t.open).print).splitOn "\n"
    for (x, y) in c.zip b do if x ≠ y then IO.println s!"tree {x}\nits  {y}"; break
#eval look "two" Two.source
#eval look "count" Count.source
