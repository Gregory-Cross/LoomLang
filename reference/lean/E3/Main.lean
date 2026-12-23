import LoomE3.Decode
import LoomE3.Total
/-
`e3run FILE`: one start document per line of FILE, one JSON line out for each: the events, the end of
the run, the balances left and the linked-exact sample. A refused document gives {"error": …}.
-/
open LoomE3

/-- SOURCE docs/spec/evaluator/CASE.md: "A *case* `name.j(v)` is one value marked as case j of a declared choice" -/
partial def Value.text : Value → String
  | .nat n => toString n
  | .tuple vs => "⟨" ++ ",".intercalate (vs.map Value.text) ++ "⟩"
  | .case c j v => s!"{c.name}.{j}({Value.text v})"

-- The reader admits no escapes and no control bytes, so a string is written as it is.
def quoted (s : String) : String := "\"" ++ s ++ "\""
/-- A natural alone is a number, any other value its text. -/
def shown : Value → String
  | .nat n => toString n
  | v => quoted (Value.text v)
def object (l : List (String × String)) : String :=
  "{" ++ ",".intercalate (l.map fun (k, v) => quoted k ++ ":" ++ v) ++ "}"
def array (l : List String) : String := "[" ++ ",".intercalate l ++ "]"
def Pair.json (p : Pair) : String := array [toString p.W, toString p.C]
def orNull (lo hi : Nat) : String := if lo = hi then toString lo else "null"

/-- The row in the words of the price table, and the event in the words of the reference. -/
def Row.words : Row → String × String
  | .addNatural => ("add.natural", "add")
  | .addWrongKind => ("add.wrong-kind", "add")
  | .callOrdinary => ("call.ordinary", "call")
  | .caseForm => ("case.form", "case")
  | .compareDifferentWidth => ("compare.different-width", "compare")
  | .compareSameWidth => ("compare.same-width", "compare")
  | .compareWrongKind => ("compare.wrong-kind", "compare")
  | .getInside => ("get.inside", "get")
  | .getOutside => ("get.outside", "get")
  | .getWrongKind => ("get.wrong-kind", "get")
  | .lengthTuple => ("length.tuple", "length")
  | .lengthWrongKind => ("length.wrong-kind", "length")
  | .literalRead => ("literal.read", "literal")
  | .localRead => ("local.read", "local")
  | .subNatural => ("sub.natural", "sub")
  | .subWrongKind => ("sub.wrong-kind", "sub")
  | .topEntry => ("top.entry", "entry")
  | .tupleForm => ("tuple.form", "tuple")

/-- The check that refused.
SOURCE compiler/m2/editions/E3/EDITION.md: "Check pairs before holding, or work alone for work-only events."
Natural add and sub check work first and construction after sizing. -/
def phase (r : Refusal) : String :=
  match r.row, r.axis with
  | .addNatural, .construction | .subNatural, .construction => "ConstructionCheck"
  | .tupleForm, _ | .caseForm, _ | .lengthTuple, _
  | .compareSameWidth, _ | .compareDifferentWidth, _ => "PairCheck"
  | _, _ => "WorkCheck"

def place (s : Site) (visit : Nat) : List (String × String) :=
  [("definition", quoted s.definition), ("occurrence", quoted s.occurrence), ("visit", toString visit)]

def kindOf (row : Row) : List (String × String) :=
  [("event", quoted (Row.words row).2), ("row", quoted (Row.words row).1)]

/-- Classification of the construction deficit where the headers show only possible widths.
SOURCE compiler/m2/editions/E3/EDITION.md: "sufficient if max D=0, short if min D>0, otherwise undetermined" -/
def widths (r : Refusal) : List (String × String) :=
  if r.axis = .work ∧ (r.row = .addNatural ∨ r.row = .subNatural) then
    [("possible_widths", array [toString r.lo, toString r.hi]),
     ("deficit_interval", array [toString r.consDeficitLo, toString r.consDeficitHi]),
     ("classification", quoted (if r.consDeficitHi = 0 then "sufficient"
        else if r.consDeficitLo > 0 then "short" else "undetermined"))]
  else []

def endJson (P : Program) (committed : Pair) : End → String
  | .returned v => object [("kind", quoted "return"), ("result", shown v)]
  | .failed f vs => object [("kind", quoted "failure"),
      ("definition", quoted ((P.defs[f]?.map Def.name).getD "")), ("arguments", array (vs.map shown))]
  | .cut r => object ([("kind", quoted "cut"),
      ("axis", quoted (if r.axis = .work then "work" else "construction")), ("phase", quoted (phase r))]
      ++ place r.site r.visit ++ kindOf r.row ++
      [("requested", array [toString r.work, orNull r.lo r.hi]),
       ("deficits", array [toString r.workDeficit, orNull r.consDeficitLo r.consDeficitHi]),
       ("before", Pair.json r.before)] ++ widths r)
  | .interrupted i out => object ([("kind", quoted "interruption"),
      ("after", quoted (match i.after with
        | .beforeQuote => "before-quote" | .hold => "hold" | .commit => "commit")),
      ("cause", quoted i.cause)] ++ place i.site i.visit ++
      [("outstanding", Pair.json out), ("committed", Pair.json committed)])
  | .malformed => object [("kind", quoted "malformed")]

/-- Each event, the oldest first, with the balances after it. -/
def eventsAfter (k : Pair) : List Event → List (Event × Pair)
  | [] => []
  | e :: t => let k' : Pair := ⟨k.W - e.work, k.C - e.cons⟩; (e, k') :: eventsAfter k' t

/-- The linked-exact sample.
SOURCE docs/spec/evaluator/LINKED-EXACT.md: "In an admitted run that ends without the selected Commit, buy a selected debit of (0,0) and the same account’s final available pair after applicable cleanup." -/
def sample (events : List (Event × Pair)) (final : Pair) (sel : Site × Nat) : Pair × Pair :=
  match events.find? fun (e, _) => e.site = sel.1 ∧ e.visit = sel.2 with
  | some (e, after) => (⟨e.work, e.cons⟩, after)
  | none => (⟨0, 0⟩, final)

def report (text : String) : String :=
  match Decode.start text with
  | .error e => object [("error", quoted (e.replace "\"" "'"))]
  | .ok d =>
    let o := outcome d.program d.schedule d.input d.allowance
    let events := eventsAfter d.allowance o.trace.reverse
    let linked := match d.linkedGrounds with
      | [] => let (debit, available) := sample events o.bal d.selection
              object [("selected_debit", Pair.json debit), ("available", Pair.json available)]
      | l => object [("refused", array (l.map quoted))]
    object [("start", quoted d.name),
      ("events", array (events.map fun (e, after) => object (place e.site e.visit ++ kindOf e.row ++
        [("work", toString e.work), ("construction", toString e.cons), ("after", Pair.json after)]))),
      ("end", endJson d.program (total o.trace) o.result),
      ("balances", Pair.json o.bal), ("linked", linked)]

def main : List String → IO UInt32
  | [file] => do
    for line in ← IO.FS.lines file do
      if line ≠ "" then IO.println (report line)
    return 0
  | _ => do IO.eprintln "usage: e3run FILE (one start document per line)"; return 2
