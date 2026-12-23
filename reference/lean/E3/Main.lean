import LoomE3.Decode
import LoomE3.Names.Faithful
import LoomE3.Names.Old
/-
`e3run FILE`: one start document per line of FILE, one JSON line out for each, with the answer for both observers:
  {"refused":…}  no record, with the reason in words
  {"grounds":n}  no record, since there are n ≥ 2 grounds against entry
  {"report":c}   one report before entry, of cause c
  {"run":…}      for the ordinary observer the committed events, the end and the balances left
  {"sample":…}   for linked-exact, beside the same run, the selected debit and the balances available
`e3run --earlier FILE`: the same under the earlier rule for names, each formation with its member `interned`.
Printing is compared with the reference evaluator (checks/compare.py), nothing about it is proved.
-/
open LoomE3 LoomE3.Names

/-- The printed form of a value.
SOURCE compiler/m2/editions/E3/EDITION.md: "Render tuples and cases as full text: a natural in decimal, a tuple as its fields in order between ⟨ and ⟩ with a comma and no space between them, and a case as the name of its choice, a dot, its number and its payload in round brackets, as in ⟨1,option.0(⟨⟩)⟩." -/
partial def Value.text : Value → String
  | .nat n => toString n
  | .tuple vs => "⟨" ++ ",".intercalate (vs.map Value.text) ++ "⟩"
  | .case c j v => s!"{c.name}.{j}({Value.text v})"

-- The reader admits no escapes and no control bytes, so a string is written as it is.
def quoted (s : String) : String := "\"" ++ s ++ "\""
/-- SOURCE compiler/m2/editions/E3/EDITION.md: "Render a top-level natural or natural failure argument as a JSON number." -/
def shown : Value → String
  | .nat n => toString n
  | v => quoted (Value.text v)
def object (l : List (String × String)) : String :=
  "{" ++ ",".intercalate (l.map fun (k, v) => quoted k ++ ":" ++ v) ++ "}"
def array (l : List String) : String := "[" ++ ",".intercalate l ++ "]"
def pairJson (p : Pair) : String := array [toString p.W, toString p.C]
def orNull (lo hi : Nat) : String := if lo = hi then toString lo else "null"
def placeJson (s : Site) (v : Nat) : String := array [quoted s.definition, quoted s.occurrence, toString v]

/-- A name as a record writes it. -/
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

/-- What a projection reads of a value: each access with the name read, the name obtained, and `arg`, the number of the
failure argument or null.
SOURCE compiler/m2/editions/E3/EDITION.md: "Preserve every repeated access, marking each access for a failure argument with its one-based failure_argument."
SOURCE compiler/m2/editions/E3/EDITION.md: "The projection's accesses follow the text: `natural-payload` for a natural, otherwise `construction-header` and then, for each position in order, `construction-slot` and at once the accesses of the value in it." -/
partial def reads (arg : String) : NValue → List String
  | .nat a _ => [array [quoted "natural-payload", nameJson a, "null", arg]]
  | .tuple a vs => array [quoted "construction-header", nameJson a, "null", arg] :: vs.flatMap (slot a)
  | .case a _ _ v => array [quoted "construction-header", nameJson a, "null", arg] :: slot a v
where slot (a : Name) (v : NValue) : List String :=
  array [quoted "construction-slot", nameJson a, nameJson v.name, arg] :: reads arg v

/-- The row in the words of the price table, and the event in the words of a record. -/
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
Add and sub on two naturals check work first and construction after sizing. -/
def phase (r : Refusal) : String :=
  match r.rows, r.axis with
  | [.addNatural], .construction | [.subNatural], .construction => "ConstructionCheck"
  | [.tupleForm], _ | [.caseForm], _ | [.lengthTuple], _
  | [.compareSameWidth], _ | [.compareDifferentWidth], _ => "PairCheck"
  | _, _ => "WorkCheck"

/-- What the headers show of the construction when add or sub on two naturals is refused for work.
SOURCE compiler/m2/editions/E3/EDITION.md: "sufficient if max D=0, short if min D>0, otherwise undetermined" -/
def widths (r : Refusal) : String :=
  if r.axis = .work ∧ (r.rows = [.addNatural] ∨ r.rows = [.subNatural]) then
    array [array [toString r.lo, toString r.hi], array [toString r.consDeficitLo, toString r.consDeficitHi],
      quoted (if r.consDeficitHi = 0 then "sufficient" else if r.consDeficitLo > 0 then "short" else "undetermined")]
  else "null"

/-- SOURCE compiler/m2/editions/E3/EDITION.md: "If such an event is refused for work, `requested` has as construction the only possible width of the result, or null if S (E3-b) has more than one member. `deficits` has as construction the only member of D, or null if D has more than one." -/
def endJson (P : Program) (committed : Pair) : NEnd → String
  | .returned v => object [("kind", quoted "return"), ("result", shown v.erase), ("reads", array (reads "null" v))]
  | .failed f vs => object [("kind", quoted "failure"),
      ("definition", quoted ((P.defs[f]?.map Def.name).getD "")), ("arguments", array (vs.map (shown ·.erase))),
      ("reads", array (vs.zipIdx.flatMap fun (v, i) => reads (toString (i + 1)) v))]
  | .cut r ops => object [("kind", quoted "cut"),
      ("axis", quoted (if r.axis = .work then "work" else "construction")), ("phase", quoted (phase r)),
      ("place", placeJson r.site r.visit), ("rows", array (r.rows.map fun w => quoted (Row.words w).1)),
      ("operands", array (ops.map nameJson)), ("requested", array [toString r.work, orNull r.lo r.hi]),
      ("deficits", array [toString r.workDeficit, orNull r.consDeficitLo r.consDeficitHi]),
      ("before", pairJson r.before), ("widths", widths r)]
  | .interrupted i out => object [("kind", quoted "interruption"),
      ("after", quoted (match i.after with
        | .beforeQuote => "before-quote" | .hold => "hold" | .commit => "commit")),
      ("cause", quoted i.cause), ("place", placeJson i.site i.visit),
      ("outstanding", pairJson out), ("committed", pairJson committed)]
  | .malformed => object [("kind", quoted "malformed")]

/-- The events, the oldest first, with the balances after each. `flags` has `interned` for each formation,
if the rule has it. -/
def eventsJson (flags : List Bool) : List (NEvent × Pair) → List String
  | [] => []
  | (x, after) :: rest =>
    let (act, flags) := match x.act with
      | .formed k a => ([("formed", nameJson a), ("key", keyJson k)] ++
          (flags.head?.map fun b => ("interned", toString b)).toList, flags.tail)
      | .chose a => ([("chose", nameJson a)], flags)
      | .entered => ([], flags)
    object ([("place", placeJson x.base.site x.base.visit), ("event", quoted (Row.words x.base.row).2),
      ("row", quoted (Row.words x.base.row).1), ("price", pairJson ⟨x.base.work, x.base.cons⟩),
      ("after", pairJson after), ("operands", array (x.operands.map nameJson))] ++ act) :: eventsJson flags rest

/-- The linked-exact sample.
SOURCE docs/spec/evaluator/LINKED-EXACT.md: "In an admitted run that ends without the selected Commit, buy a selected debit of (0,0) and the same account’s final available pair after applicable cleanup." -/
def sample (events : List (Event × Pair)) (final : Pair) (sel : Site × Nat) : Pair × Pair :=
  match events.find? fun (e, _) => e.site = sel.1 ∧ e.visit = sel.2 with
  | some (e, after) => (⟨e.work, e.cons⟩, after)
  | none => (⟨0, 0⟩, final)

def groundsJson : List String → String
  | [cause] => object [("report", quoted cause)]
  | l => object [("grounds", toString l.length)]

/-- The two answers to a document. -/
def answers (bytes : ByteArray) (earlier : Bool) : String × String × String :=
  match Decode.documentOfBytes bytes with
  | .error why => let r := object [("refused", quoted (why.replace "\"" "'"))]; ("", r, r)
  | .ok d =>
    let run : String × String := match d.start with
      | .error why => let r := object [("refused", quoted (why.replace "\"" "'"))]; (r, r)
      | .ok s =>
        let print {S : Type} (o : NOutcome S) (flags : List Bool) :=
          let events := o.trace.reverse
          let settled := ledger s.allowance events
          let (debit, available) := sample settled o.bal d.selection
          (object [("run", object [
              ("names_in_order", toString (s.names.good s.program s.input)),
              ("events", array (eventsJson flags (events.zip (settled.map (·.2))))),
              ("end", endJson s.program (total (o.trace.map NEvent.base)) o.result), ("balances", pairJson o.bal)])],
            object [("sample", array [pairJson debit, pairJson available])])
        if earlier then
          let o := oldRun s.names s.program s.schedule s.input s.allowance
          print o o.names.interned.reverse
        else print (newRun s.names s.program s.schedule s.input s.allowance) []
    (d.name, if d.grounds.isEmpty then run.1 else groundsJson d.grounds,
      if d.grounds.isEmpty && d.linkedGrounds.isEmpty then run.2 else groundsJson (d.grounds ++ d.linkedGrounds))

/-- The lines of a file, cut where `IO.FS.lines` cuts them (LF or CR LF ends one), and what follows the last LF, which may be
empty; `main` skips empty lines. They are bytes, not text: `IO.FS.lines` puts U+FFFD in the
place of bytes that are not UTF-8, and the reader wouldn't see them. -/
def byteLines (b : ByteArray) : Array ByteArray := Id.run do
  let mut lines := #[]
  let mut start := 0
  for i in [0:b.size] do
    if b[i]! = 10 then
      lines := lines.push (b.extract start (if start < i ∧ b[i - 1]! = 13 then i - 1 else i))
      start := i + 1
  return lines.push (b.extract start b.size)

def main (args : List String) : IO UInt32 := do
  let (file, earlier) ← match args with
    | [file] => pure (file, false)
    | ["--earlier", file] => pure (file, true)
    | _ => do IO.eprintln "usage: e3run [--earlier] FILE (one start document per line)"; return 2
  for line in byteLines (← IO.FS.readBinFile file) do
    if !line.isEmpty then
      let (start, ordinary, linked) := answers line earlier
      IO.println (object [("start", quoted start), ("ordinary", ordinary), ("linked-exact", linked)])
  return 0
