import LoomE3.Names.Decode
import LoomE3.Names.Memory
/-
`e3names FILE`: one start document per line of FILE, one JSON line out for each, with the record of the run
of today (`old`), the record under the decided rule (`new`), the translation of the new record
(`translated`), and whether the names of the document are in order (`good`).
-/
open LoomE3 LoomE3.Names

def quoted (s : String) : String := "\"" ++ s ++ "\""
def object (l : List (String × String)) : String :=
  "{" ++ ",".intercalate (l.map fun (k, v) => quoted k ++ ":" ++ v) ++ "}"
def array (l : List String) : String := "[" ++ ",".intercalate l ++ "]"

/-- A name as the reference writes it.
SOURCE compiler/m2/editions/E3/EDITION.md: "Use ["canonical","natural-zero"] for seeded canonical_zero." -/
def nameJson : Name → String
  | .doc (.label s) => quoted s
  | .doc .zero => array [quoted "canonical", quoted "natural-zero"]
  | .doc .builtinEmpty => array [quoted "builtin", quoted "empty-tuple"]
  | .doc .builtinNone => array [quoted "builtin", quoted "none"]
  | .formed k => array [quoted "formed", toString k]

def keyJson : Key → String
  | .nat n => array [quoted "natural", quoted (toString n)]
  | .tuple as => array [quoted "tuple", array (as.map nameJson)]
  | .case c j a => array [quoted "case", quoted c.name, toString c.count, toString j, nameJson a]

partial def valueJson : NValue → String
  | .nat a n => array [nameJson a, quoted (toString n)]
  | .tuple a vs => array [nameJson a, array (vs.map valueJson)]
  | .case a c j v => array [nameJson a, quoted c.name, toString j, valueJson v]

def actJson : Act → String
  | .formed k a i => object ([("kind", quoted "formed"), ("key", keyJson k), ("name", nameJson a)] ++
      match i with | some b => [("interned", toString b)] | none => [])
  | .chose a => object [("kind", quoted "chose"), ("name", nameJson a)]
  | .entered => object [("kind", quoted "entered")]

def pairJson (p : Pair) : String := array [toString p.W, toString p.C]
def placeJson (s : Site) (v : Nat) : String := array [quoted s.definition, quoted s.occurrence, toString v]

def endJson : NEnd → String
  | .returned v => array [quoted "return", valueJson v]
  | .failed f vs => array [quoted "failure", toString f, array (vs.map valueJson)]
  | .cut r ops => array [quoted "cut", quoted (if r.axis = .work then "work" else "construction"),
      placeJson r.site r.visit, pairJson r.before, array (ops.map nameJson)]
  | .interrupted i o => array [quoted "interruption", placeJson i.site i.visit, pairJson o]
  | .malformed => array [quoted "malformed"]

def recordJson (k : Pair) (r : Record) : String :=
  let events := r.trace.reverse
  let balances := (ledger k events).map (·.2)
  object [("events", array ((events.zip balances).map fun (x, b) => object [
      ("place", placeJson x.base.site x.base.visit), ("price", pairJson ⟨x.base.work, x.base.cons⟩),
      ("after", pairJson b), ("operands", array (x.operands.map nameJson)), ("act", actJson x.act)])),
    ("end", endJson r.result), ("balances", pairJson r.bal)]

def report (text : String) : String :=
  match Decode.start text, catalogue text with
  | .error e, _ | _, .error e => object [("error", quoted (e.replace "\"" "'"))]
  | .ok d, .ok D =>
    let o := oldRun D d.program d.schedule d.input d.allowance
    let n := newRun D d.program d.schedule d.input d.allowance
    object [("start", quoted d.name), ("good", toString (D.good d.program d.input)),
      ("old", recordJson d.allowance o.record), ("new", recordJson d.allowance n.record),
      ("translated", recordJson d.allowance (translate D n.record)),
      ("counters", array [toString o.names.next, toString n.names]),
      ("kept", array [toString o.names.keys.length, toString D.table.keys.length])]

def main : List String → IO UInt32
  | [file] => do
    for line in ← IO.FS.lines file do
      if line ≠ "" then IO.println (report line)
    return 0
  | _ => do IO.eprintln "usage: e3names FILE (one start document per line)"; return 2
