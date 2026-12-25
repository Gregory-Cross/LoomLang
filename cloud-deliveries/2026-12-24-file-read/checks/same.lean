import LoomE4.Decode
import LoomE3.Decode
/- Is the written comparison the one that Lean derived? The derived one is hidden from the kernel, so this is a test: all pairs of small trees, and what the reader compares. -/
abbrev A := LoomE3.Decode.J
abbrev B := LoomE4.Decode.J
partial def to : A → B
  | .null => .null | .num n => .num n | .str s => .str s | .arr l => .arr (l.map to) | .obj l => .obj (l.map fun p => (p.1, to p.2))
def leaves : List A := [.null, .num 0, .num 1, .str "", .str "0", .str "null", .arr [], .obj []]
def grow (l : List A) : List A :=
  l.map (.arr [·]) ++ l.map (fun a => .obj [("", a)]) ++ l.map (fun a => .obj [("k", a)]) ++ l.flatMap fun a => l.flatMap fun b => [.arr [a, b], .obj [("k", a), ("m", b)], .obj [("m", a), ("k", b)]]
def one : List A := leaves ++ grow leaves
def two : List A := one ++ grow (one.take 30)
theorem dot (s : String) : s.contains '.' = s.toList.contains '.' := by rw [String.contains_char_eq, List.contains_eq_mem]
#print axioms dot
def main (args : List String) : IO Unit := do
  let bad := args == ["fault"]
  let l := two.toArray.map fun a => (a, if bad then (match to a with | .obj [(_, x)] => .obj [("k", x)] | b => b) else to a)
  let mut eq := 0; let mut ne := 0; let mut differ := 0
  for (a, a') in l do for (b, b') in l do
    let x := a == b
    if x != (a' == b') then differ := differ + 1
    if x then eq := eq + 1 else ne := ne + 1
  IO.println s!"{l.size} trees, {eq} pairs equal, {ne} not, {differ} pairs on which the two comparisons differ"
