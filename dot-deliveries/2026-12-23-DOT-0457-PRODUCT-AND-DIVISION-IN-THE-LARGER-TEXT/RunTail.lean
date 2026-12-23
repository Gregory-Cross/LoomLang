import LoomE3.Names.SevenTail
open LoomE3 LoomE3.Names LoomE3.Names.SevenTail
def fmt (n : Name) : String :=
  match n with
  | .formed k => toString k
  | .doc .zero => "z"
  | .doc (.label s) => s
  | .doc .builtinEmpty => "empty"
  | .doc .builtinNone => "none"
def fmtV : NValue → String
  | .nat _ n => toString n
  | .tuple _ [NValue.nat _ a, NValue.nat _ b] => toString a ++ "," ++ toString b
  | _ => "none"
def val (kind : String) (v : Nat) (nm : Name) : NValue :=
  if kind = "N" then .nat nm v else .tuple nm []
def marker (s : String) : Marker :=
  if s = "beforeQuote" then .beforeQuote else if s = "hold" then .hold else if s = "commit" then .commit else .normal
def sNat (s : String) : Nat := s.toNat?.getD 0
def evalLine (s : String) : String := Id.run do
  let l := (s.trimAscii.toString.splitOn " ").toArray
  let op := l[0]!
  let x := val l[1]! (sNat l[2]!) (.doc (.label "x"))
  let y := val l[3]! (sNat l[4]!) (.doc (.label "y"))
  let n := sNat l[5]!
  let b : Pair := ⟨sNat l[6]!, sNat l[7]!⟩
  let m := marker l[8]!
  let D : Catalogue := ⟨[]⟩
  if op = "mul" || op = "divmod" then
    let o := if op = "mul" then Extra.mul else Extra.divmod
    let q := invoice o x.erase y.erase
    let t := transact D o x y n b m
    return String.intercalate "\t" [reprStr q.tag, toString q.W, toString q.C, reprStr t.status, toString t.available.W, toString t.available.C, toString t.next, String.intercalate "," (t.formed.map (fmt ∘ Prod.snd)), t.value.map fmtV |>.getD "-"]
  else
    let p := if op = "and" then PrimOp.band else if op = "or" then .bor else if op = "xor" then .bxor else if op = "shl" then .shl else .shr
    -- certified huge shifts are excluded by input extraction; no huge allocation.
    let (q,v) := primEvent p x.erase y.erase
    let stat := if m = .beforeQuote then Status.beforeQuote else if b.W < q.work then .work else if b.C < q.cons then .construction else if m = .hold then .hold else if m = .commit then .commit else .returned
    let committed := stat == .commit || stat == .returned
    let vstr := match v with | .nat k => toString k | _ => "none"
    let forms := if committed && q.cons > 0 then 1 else 0
    return String.intercalate "\t" [reprStr q.row,toString q.work,toString q.cons,reprStr stat,toString (if committed then b.W-q.work else b.W),toString (if committed then b.C-q.cons else b.C),toString (n+forms),if forms = 1 then toString n else "",if stat == .returned then vstr else "-"]
def main : IO Unit := do
  let i ← IO.getStdin
  let o ← IO.getStdout
  repeat
    let s ← i.getLine
    if s.isEmpty then break
    o.putStrLn (evalLine s)
