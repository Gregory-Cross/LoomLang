import LoomE3.Decode
import LoomE4.Decode
/-
Check 10: the comparison of two trees that `LoomE4/Decode.lean` writes out answers as the one that Lean derives for edition 3. First `lake build @loomE3/LoomE3`, then
`lake env lean --run checks/Trees.lean`; with the word `fault` behind it one side is changed on purpose, and the check must fail.

The derived one is hidden from Lean's kernel, so nothing can be proved of it. The reader uses it at seven places, and at each one side is a name or `null` (at the
operands of an operation the left one has been read as a site by then). So the kinds of trees matter, and small ones show them: all pairs of 3,014 trees are tried.
-/
open LoomE3.Decode

partial def moved : J → LoomE4.Decode.J
  | .null => .null
  | .num n => .num n
  | .str s => .str s
  | .arr l => .arr (l.map moved)
  | .obj l => .obj (l.map fun p => (p.1, moved p.2))

def leaves : List J := [.null, .num 0, .num 1, .str "", .str "0", .str "null", .arr [], .obj []]
/-- Lists and objects with one and with two of these. -/
def around (l : List J) : List J :=
  l.map (.arr [·]) ++ l.map (fun a => .obj [("", a)]) ++ l.map (fun a => .obj [("k", a)]) ++
    l.flatMap fun a => l.flatMap fun b => [.arr [a, b], .obj [("k", a), ("m", b)], .obj [("m", a), ("k", b)]]
def small : List J := leaves ++ around leaves
def trees : List J := small ++ around (small.take 30)

def main (args : List String) : IO UInt32 := do
  let change : LoomE4.Decode.J → LoomE4.Decode.J := if args == ["fault"] then fun | .obj [(_, a)] => .obj [("k", a)] | t => t else id
  let l := trees.toArray.map fun t => (t, change (moved t))
  let mut same := 0
  let mut other := 0
  let mut differ := 0
  for (a, a') in l do
    for (b, b') in l do
      let x := a == b
      if x != (a' == b') then differ := differ + 1
      if x then same := same + 1 else other := other + 1
  IO.println s!"trees: {l.size}, {same} pairs equal, {other} not, {differ} on which the two comparisons differ"
  return if differ = 0 ∧ same > l.size ∧ other > 0 then 0 else 1
