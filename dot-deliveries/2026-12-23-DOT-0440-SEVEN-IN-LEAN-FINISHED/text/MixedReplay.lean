import Unified
namespace LoomE4.MixedReplay
open Lean LoomE3 LoomE3.Names LoomE4.Unified

structure Instr where
  site : String
  event : String
  kind : String := ""
  ref : String := ""
  number : Nat := 0
deriving Inhabited, FromJson
structure Start4 where
  id : String
  policy : String
  profile : String
  work : Nat
  construction : Nat
  hookSite : String
  hookVisit : Nat
  hook : String
  instrs : List Instr
deriving FromJson

def site (s : String) : Site :=
  let p := s.splitOn "."
  ⟨p[0]?.getD "",p[1]?.getD ""⟩

def value (i : Instr) : Value :=
  if i.kind = "natural" then .nat i.number
  else if i.kind = "tuple" then Value.empty else Value.none

def docName (i : Instr) : DocName :=
  if i.ref = "canonical:natural-zero" then .zero
  else if i.ref = "builtin:empty-tuple" then .builtinEmpty
  else if i.ref = "builtin:none" then .builtinNone
  else .label i.ref

def tree (xs : List Instr) : Option (LoomE3.Expr × Extensions) := Id.run do
  let mut es : List LoomE3.Expr := []
  let mut ext : Extensions := []
  for i in xs do
    let s := site i.site
    if i.event = "local" then es := .loc s 0 :: es
    else if i.event = "literal" then es := .lit s (value i) :: es
    else
      match LoomE4.Op.parse i.event,es with
      | some op,y::x::rest =>
        es := .call s 1 [x,y] :: rest
        ext := (s,op)::ext
      | _,_ => return none
  match es with
  | [e] => return some (e,ext)
  | _ => return none

def pair (b : Pair) : Json := toJson [b.W,b.C]
def siteText (s : Site) := s.definition ++ "." ++ s.occurrence

def eventJson (e : NEvent) : Json := Json.mkObj [
  ("site",toJson (siteText e.base.site)),("visit",toJson e.base.visit),
  ("debit", toJson [e.base.work,e.base.cons])]

def extraJson (e : Entry) : Json := Json.mkObj [
  ("site",toJson (siteText e.site)),("visit",toJson e.visit),
  ("row",toJson e.record.row),("phases",toJson e.record.phases),
  ("requested",toJson [e.record.requested.1,e.record.requested.2]),
  ("deficits",toJson [e.record.deficits.1,e.record.deficits.2]),
  ("stop",toJson e.record.stop),("before",pair e.record.before),
  ("settled",pair e.record.settled),("debit",pair e.record.debit),
  ("nextName",toJson e.record.nextName)]

def oldStatus : NEnd → String
  | .returned _ => "returned"
  | .failed .. => "failed"
  | .malformed => "malformed"
  | .cut r _ => match r.axis with | .work => "work" | .construction => "construction"
  | .interrupted i _ => match i.after with | .beforeQuote => "before-quote" | .hold => "hold" | .commit => "commit"

def summary (s : Start4) (status : String) (bal : Pair) (tr : List NEvent) (j : List Entry) (k : Nat) : Json :=
  Json.mkObj [("id",toJson s.id),("policy",toJson s.policy),("status",toJson status),
    ("settled",pair bal),("nextName",toJson k),("events",toJson (tr.reverse.map eventJson)),
    ("extra",toJson (j.reverse.map extraJson))]

def emit (s : Start4) : Json := Id.run do
  let bad (why : String) := summary s why ⟨s.work,s.construction⟩ [] [] 1
  if s.instrs.any (fun i => i.event != "entry" && i.event != "local" && i.event != "literal" && (LoomE4.Op.parse i.event).isNone) then
    return bad "malformed-op"
  if s.profile != "a4-pair" then return bad "malformed-profile"
  let some inp := s.instrs.head? | return bad "malformed-stack"
  let some (e,ext) := tree (s.instrs.drop 1) | return bad "malformed-stack"
  let d : Catalogue := ⟨(s.instrs.filter fun i => i.event = "entry" || i.event = "literal").map
    (fun i => (value i, docName i))⟩
  let p : Program := ⟨[],[⟨"d",1,.plain e⟩],0⟩
  let σ : Schedule := if s.hook = "" then none else
    some ⟨site s.hookSite,s.hookVisit,(if s.hook = "hold" then .hold else if s.hook = "commit" then .commit else .beforeQuote),"test"⟩
  let pol := if s.policy = "R+1" then LoomSchedule.Policy.grouped else .draft
  let some o := runSteps d p ext pol σ 500 ⟨nstart d 1 (value inp) ⟨s.work,s.construction⟩,[]⟩ | return bad "step-limit"
  match o with
  | .old o j => return summary s (oldStatus o.result) o.bal o.trace j o.names
  | .extension u => return summary s ((u.journal.head?.map (·.record.stop)).getD "missing") u.core.bal u.core.trace u.journal u.core.names
end LoomE4.MixedReplay

def main : IO Unit := do
  let i ← IO.getStdin
  let o ← IO.getStdout
  repeat
    let l ← i.getLine
    if l.isEmpty then break
    match Lean.Json.parse l >>= Lean.fromJson? (α:=LoomE4.MixedReplay.Start4) with
    | .ok s => o.putStrLn (LoomE4.MixedReplay.emit s).compress
    | .error e => o.putStrLn (Lean.Json.compress (Lean.Json.mkObj [("error",Lean.toJson e)]))
