import ActionContract
open LoomE4.OneSweep

def bitsN (v : Nat) := if v=0 then 1 else v.log2+1

def leDigits (v : Nat) : List Bool := (List.range (bitsN v)).map (fun i => v.testBit i)

def check (n d : Nat) : Bool :=
  if d=0 then true else if bitsN n < bitsN d then
    let o := shortDivision (leDigits n).reverse
    value o.q == n/d && value o.r == n%d && o.actions == bitsN n + 4
  else
    let a := bitsN n
    let b := bitsN d
    let q := divideNote (leDigits n).reverse (leDigits d)
    let r := retainedNote (leDigits n).reverse (leDigits d)
    let z := divideSize (leDigits n).reverse (leDigits d)
    let t := twoPass (leDigits n).reverse (leDigits d)
    let Q := n/d
    let R := n%d
    let K := a-b+1
    let B := b+1
    value q.result.q == Q && value q.result.r == R &&
    q.result.q.length == K && q.result.r.length == b &&
    max 1 q.qw == bitsN Q && max 1 q.rwid == bitsN R &&
    z.qw == q.qw && z.rwid == q.rwid && z.actions == q.result.actions &&
    2*q.result.actions+3 == cloudReserve a b &&
    r.actions == B+K*(B+1)+b+a+4 &&
    value r.q == Q && value r.r == R &&
    t.q == r.q && t.r == r.r && t.actions == cloudReserve a b &&
    r.q.length == bitsN Q && r.r.length == bitsN R

def rng (x : Nat) : Nat := (6364136223846793005*x+1442695040888963407) % 2^64

def draw (s w : Nat) : Nat × Nat := Id.run do
  let mut state := s
  let mut v := 0
  for i in [0:(w+63)/64] do
    state := rng state
    v := v + state*2^(64*i)
  return (2^(w-1)+(v % 2^(w-1)), state)

def main : IO Unit := do
  let mut full := 0
  let mut short := 0
  let mut zeros := 0
  for n in [0:512] do
    for d in [0:512] do
      if d=0 then zeros := zeros+1
      else if bitsN n < bitsN d then do
        short := short+1
        if !(check n d) then throw (IO.userError s!"FAIL short {n} {d}")
      else do
        full := full+1
        if full ≤ 64 && (wholeActions (leDigits n).reverse (leDigits d)).length != cloudReserve (bitsN n) (bitsN d) then
          throw (IO.userError s!"FAIL trace {n} {d}")
        if !(check n d) then throw (IO.userError s!"FAIL exhaustive {n} {d}")
  IO.println s!"exhaustive total={full+short+zeros} long={full} short={short} zero={zeros} all in-domain checks passed"
  let mut s := 532
  let mut large := 0
  let mut shortLarge := 0
  for i in [0:1000] do
    s := rng s
    let a := if i%10=0 then 400 else s%400+1
    s := rng s
    let b := if i%4=0 then a else s%400+1
    let (n,s1) := draw s a
    let (d,s2) := draw s1 b
    s := s2
    if a < b then do
      shortLarge := shortLarge+1
      if !(check n d) then throw (IO.userError s!"FAIL drawn short {i}")
    else do
      large := large+1
      if !(check n d) then throw (IO.userError s!"FAIL drawn {i} {n} {d}")
  IO.println s!"drawn total={large+shortLarge} long={large} short={shortLarge} all in-domain checks passed"

  s := 532
  for i in [0:1000] do
    s := rng s
    let a := if i%10=0 then 400 else s%400+1
    s := rng s
    let b := min a (if i%4=0 then a else s%400+1)
    let (n,s1) := draw s a
    let (d,s2) := draw s1 b
    s := s2
    if !(check n d) then throw (IO.userError s!"FAIL all-long draw {i}")
    if (wholeActions (leDigits n).reverse (leDigits d)).length != cloudReserve a b then
      throw (IO.userError s!"FAIL all-long trace {i}")
  IO.println "fresh-long 1000/1000; trace panel 1064/1064"
