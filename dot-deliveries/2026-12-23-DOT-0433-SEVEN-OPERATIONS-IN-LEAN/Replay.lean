import E4Core
namespace LoomE4
open LoomE3 Lean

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

def pairJson (b : Pair) := toJson [b.W,b.C]
def optPairJson (p : Option Nat × Option Nat) := toJson [p.1,p.2]
def obj := Json.mkObj

def Endpt.json : Endpt → Json
  | .number n => toJson n
  | .sym k a z => obj [("power",toJson k),("plus",toJson a),("minus",toJson z)]

def Widths.json : Widths → Json
  | .set xs => obj [("kind",toJson "set"),("members",toJson xs)]
  | .interval l h => obj [("kind",toJson "interval"),("lower",l.json),("upper",h.json)]
  | .pointInterval n l h => obj [("kind",toJson "point-interval"),("point",toJson n),("lower",l.json),("upper",h.json)]

def V.json (v : V) : Json :=
  let content := match v.content with
    | .nat n => toJson n
    | .tuple [.nat a,.nat b] => toJson [a,b]
    | .tuple _ => toJson "tuple"
    | .case _ _ _ => toJson "none"
  obj [("reference",toJson v.ref),("content",content),("slots",toJson v.slots)]

def rangesJson (rs : Option (List Range)) (x y : V) : Json :=
  match rs with
  | none => Json.null
  | some l => toJson (l.map (fun r => obj [("position",toJson r.position),("first",toJson r.first),
      ("last",toJson r.last),("sweep",toJson r.sweep),("reference",toJson (if r.position=1 then x.ref else y.ref))]))

def Record.json (r : Record) (site event : String) (visit : Nat) (x y : V) : Json :=
  obj [("site",toJson site),("event",toJson event),("visit",toJson visit),("row",toJson r.row),
       ("phases",toJson r.phases),("requested",optPairJson r.requested),("quoteRequest",optPairJson r.quoteRequest),
       ("deficits",optPairJson r.deficits),("before",pairJson r.before),("settled",pairJson r.settled),("debit",pairJson r.debit),
       ("held",toJson (r.held.map pairJson)),("released",toJson (r.released.map pairJson)),("stop",toJson r.stop),
       ("size",rangesJson r.size x y),("emission",rangesJson r.emission x y),
       ("S",toJson (r.S.map Widths.json)),("D",toJson (r.D.map Widths.json)),
       ("result",toJson (r.result.map V.json)),("forms",toJson r.forms),("nextName",toJson r.nextName)]

def simple (b : Pair) (k : Nat) (hook : Hook) (value : V) : Record :=
  let base : Record := ⟨"",[],(none,none),(none,none),(none,none),b,b,⟨0,0⟩,[],none,"",none,none,none,none,none,[],k⟩
  if hook=.beforeQuote then {base with stop := "before-quote"}
  else
    let r := {base with phases := ["Quote","WorkCheck"],requested := (some 1,some 0),quoteRequest := (some 1,some 0),deficits := (some 0,some 0)}
    if b.W=0 then {r with deficits := (some 1,some 0),stop := "work"}
    else if hook=.hold then {r with phases := r.phases++["FullHold","HostStop","Release"],held := [⟨1,0⟩],released := some ⟨1,0⟩,stop := "hold"}
    else {r with phases := r.phases++["FullHold","Stage","Commit"],held := [⟨1,0⟩],settled := ⟨b.W-1,b.C⟩,debit := ⟨1,0⟩,result := some value,stop := if hook=.commit then "commit" else ""}

def Instr.value (i : Instr) : V :=
  let v := if i.kind="natural" then Value.nat i.number else if i.kind="tuple" then Value.empty else Value.none
  ⟨v,i.ref,[]⟩

def selectHook (s : Start4) (site : String) (visit : Nat) : Hook :=
  if site=s.hookSite && visit=s.hookVisit then
    if s.hook="before-quote" then .beforeQuote else if s.hook="hold" then .hold else if s.hook="commit" then .commit else .none
  else .none

def invalid (i : Instr) : Bool := i.event != "entry" && i.event != "local" && i.event != "literal" && (Op.parse i.event).isNone

def emit (s : Start4) : Json := Id.run do
  if s.instrs.any invalid then return obj [("id",toJson s.id),("policy",toJson s.policy),("status",toJson "malformed-op"),("events",toJson ([] : List Json))]
  if s.profile != "a4-pair" && s.instrs.any (fun i => (Op.parse i.event).isSome) then return obj [("id",toJson s.id),("policy",toJson s.policy),("status",toJson "malformed-profile"),("events",toJson ([] : List Json))]
  let pol := if s.policy="R+1" then LoomSchedule.Policy.grouped else LoomSchedule.Policy.draft
  let empty := V.nat "" 0
  let mut stack : List V := []
  let mut count : List String := []
  let mut events : Array Json := #[]
  let mut grant : Pair := ⟨s.work,s.construction⟩
  let mut k := 1
  let mut stop := ""
  for i in s.instrs do
    let v := count.count i.site+1
    let hook := selectHook s i.site v
    let mut xx := empty
    let mut yy := empty
    let mut r := simple grant k hook i.value
    let mut rest := stack
    if let some op := Op.parse i.event then
      match stack with
      | y::x::xs =>
        xx := x
        yy := y
        rest := xs
        r := transaction pol op x y grant k hook
      | _ => return obj [("id",toJson s.id),("policy",toJson s.policy),("status",toJson "malformed-stack"),("events",toJson events)]
    events := events.push (r.json i.site i.event v xx yy)
    count := i.site::count
    k := r.nextName
    grant := r.settled
    if i.event != "entry" then
      if let some value := r.result then stack := value::rest
    if r.stop != "" then
      stop := r.stop
      break
  return obj [("id",toJson s.id),("policy",toJson s.policy),("status",toJson (if stop="" then "returned" else stop)),("events",toJson events),("settled",pairJson grant),("nextName",toJson k),("result",toJson (stack.head?.map V.json))]
end LoomE4

def main : IO Unit := do
  let inH ← IO.getStdin
  let out ← IO.getStdout
  repeat
    let l ← inH.getLine
    if l.isEmpty then break
    match Lean.Json.parse l >>= Lean.fromJson? (α:=LoomE4.Start4) with
    | .error e => out.putStrLn (Lean.Json.compress (Lean.Json.mkObj [("error",Lean.toJson e)]))
    | .ok s => out.putStrLn (LoomE4.emit s).compress
