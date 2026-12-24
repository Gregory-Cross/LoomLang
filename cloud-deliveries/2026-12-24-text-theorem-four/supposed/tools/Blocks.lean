import Text.Assumed
/- The same scripts through `Machine.line` and the four rules of `Machine.At`. usage: lean --run Blocks.lean TEXT < SCRIPTS -/
set_option linter.unusedVariables false
open LoomText LoomE3
deriving instance Inhabited for LoomText.Op
deriving instance Inhabited for LoomText.Row
structure St where
  script : List Char
  digest : UInt64 := 14695981039346656037
  calls : Nat := 0
  label : Nat := 0
  deepest : Nat := 0
  jumps : Nat := 0
  fault : Bool := false
  short : Bool := false
  cells : Array Nat                 -- 0: empty
  below : List (Nat × Array Nat) := []
  result : Nat := 0
  pass : Array Nat := #[]
def St.next (s : St) : Nat × St := match s.script with
  | c :: r => (c.toNat - 48, { s with script := r })
  | [] => (0, s)
def St.mix (s : St) (n : Nat) : St := { s with digest := (s.digest ^^^ n.toUInt64) * 1099511628211 }
def St.say (s : St) (i : Nat) : St × Bool :=
  let (a, s) := s.next
  ({ s with fault := s.fault || a == 2, short := s.short || a == 3 }, a == 1 || a > 3)
def some? (n : Nat) : Option Value := if n = 0 then none else some (.nat n)
def label? : Option Value → Nat | some (.nat n) => n | _ => 0
def asCells (a : Array Nat) : Nat → Option Value := fun i => some? (a.getD i 0)
def tab (n : Nat) (c : Nat → Option Value) : Array Nat := ((List.range n).map fun i => label? (c i)).toArray
def St.set (s : St) (i v : Nat) : St := { s with cells := s.cells.set! i v }
def St.depth (s : St) : Nat := s.below.length + 1
/-- The row of the call at which the function on top was called: the first of `below`. -/
def St.note (s : St) (name i : Nat) : St := Id.run do
  let mut s := { s with calls := s.calls + 1, deepest := max s.deepest s.depth }
  s := (s.mix name).mix i
  let mut c := s.cells
  for (j, b) in s.below do
    s := s.mix j
    for v in c do s := s.mix v
    c := b
  s := s.mix 0
  for v in c do s := s.mix v
  return s.mix s.result
def deep : Nat := 7
def talker (t : CText) (rows : Array LoomText.Row) (size : Nat → Nat) : Machine where
  State := St
  view s := ⟨asCells s.cells, s.below.map fun (i, c) => (i, asCells c), some? s.result, ⟨0, 0⟩, [], none, none, s.fault, s.short, false, false⟩
  depth := deep
  pass s := asCells s.pass
  taken _ _ := True
  atRoot _ _ := { script := [], cells := #[] }
  call _ _ c s :=
    let done (s : St) (i : Nat) (f : St → St) : St × Bool := let (s, y) := s.say i; if y then (f s, true) else (s, false)
    match c with
    | .step i =>
      let s := s.note 1 i; let r := rows[i]!
      if r.op = .call then (if s.depth ≥ deep then (s, false) else s.say i)
      else done s i fun s => { s with label := s.label + 1 }.set r.dest (s.label + 1)
    | .tail i => (s.note 2 i).say i
    | .bind i => done (s.note 3 i) i fun s => match t.moves i with
        | some (a, b) => let v := s.cells[a]!; (s.set a 0).set b v
        | none => s
    | .enter i => (s.note 4 i).say i
    | .move i => done (s.note 5 i) i fun s => { s with result := s.cells[i]! }.set i 0
    | .release i => done (s.note 6 i) i fun s => s.set i 0
    | .clean i => done (s.note 7 i) i fun s => s.set i 0
    | .releaseResult => done (s.note 6 999999) 0 fun s => { s with result := 0 }
    | .cleanResult => done (s.note 7 999999) 0 fun s => { s with result := 0 }
    | .opened i => (s.note 8 i).say i
    | .receive j =>
      let s := s.pass.foldl (·.mix ·) (s.note 9 j)
      done s j fun s => s.set j (s.pass[j]!)
    | .ret i => done (s.note 12 i) i fun s => match s.below with
        | (k, c) :: B => { s with below := (k, c.set! (rows[k]!).dest s.cells[i]!) :: B }.set i 0
        | [] => s
    | .jump i => done (s.note 13 i) i fun s =>
        let cs := (t.arguments i).getD []; let old := asCells s.cells
        { s with jumps := s.jumps + 1, cells := tab s.cells.size fun j => if j < cs.length then handed old cs j else without old cs j }
    | .project => (({ s with calls := s.calls + 1 }.mix 15).mix s.result).say 0
  select _ _ i s :=
    let (a, s) := (s.note 14 i).next; let r := rows[i]!
    if a = 0 then (s, none) else
      let paths := r.arity - 1; let k := (a - 1) % (paths + 1); let arms := (r.arms.bind fun k => t.arms.lookup k).getD []
      let s := s.set (rows[((t.children r).getD []).head!]!).dest 0
      let new (j : Nat) := { s with label := s.label + 1 }.set j (s.label + 1)
      (match arms[k]? with | some a => new a.2.1 | none => if k = paths then new r.dest else s, some k)
  abandon _ _ s := s.note 11 0
  close _ _ s := s.note 10 0
  -- as `c_enter` and `c_leave` say
  enter _ _ i cs s :=
    let old := asCells s.cells
    { s with cells := .replicate (size i) 0, below := (i, tab s.cells.size (without old cs)) :: s.below, pass := tab cs.length (handed old cs) }
  leave _ _ s := match s.below with | (_, c) :: B => { s with cells := c, below := B } | [] => s
  run _ _ := ({ script := [], cells := #[] }, .invalid)
  exit _ _ := 0
def word : Status → String | .done => "done" | .invalid => "invalid" | .incomplete => "incomplete"
partial def go (M : Machine) (o : Offer) (t : CText) : Stack → M.State → Option (M.State × Status)
  | (g, .call F i cs sp :: l) :: S, s => match t.fn F with
    | some h => go M o t ((h, h.body) :: (g, .call F i cs sp :: l) :: S) (M.enter "" o i cs s)
    | none => none
  | (g, l) :: S, s => match M.line "" o g l s with
    | some (.on l' s') => go M o t ((g, l') :: S) s'
    | some (.back s' st) => match S with
      | [] => some (s', st)
      | (g', .call _ _ _ _ :: l') :: S => go M o t ((g', if st = .done then l' else behind g'.body) :: S) (M.leave "" o s')
      | _ => none
    | none => none
  | [], _ => none
def one (t : CText) (size : Nat → Nat) (g : Fun) (start : St) : Option (St × Status) :=
  go (talker t t.rows.toArray size) ⟨fun _ => none, .empty, ⟨0, 0⟩, none⟩ t [(g, g.body)] start
def main (a : List String) : IO Unit := do
  let some t := LoomText.read (← IO.FS.readFile a.head!) | throw (.userError "not read")
  let some root := t.root | throw (.userError "no root")
  let sizes := (t.rows.map fun r => match r.callee with | some (_, F) => ((t.fn F).map (·.frame)).getD 0 | none => 0).toArray

  let h ← IO.getStdin
  let mut l ← h.getLine
  while !l.isEmpty do
    let start : St := { script := l.trimAscii.toString.toList, cells := .replicate root.frame 0 }
    match one t (fun i => sizes[i]!) root start with
    | some (s, st) => IO.println s!"{s.calls} {(s.mix s.result).digest} {word st} {s.deepest} {s.jumps}"
    | none => IO.println "NO LINE"
    l ← h.getLine
