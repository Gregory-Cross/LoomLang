import Borrow
import LoomE4.Decode
import LoomE4.Digits
import LoomE4.Refused
import LoomE4.Names.Faithful
import LoomE4.Names.Old
/-
`e4run FILE`: one start document per line of FILE, one JSON line out for each, with the answer for both observers:
  {"refused":…}  no record, with the reason in words
  {"grounds":n}  no record, since there are n ≥ 2 grounds against entry
  {"report":c}   one report before entry, of cause c
  {"run":…}      for the ordinary observer the committed events, the end and the balances left
  {"sample":…}   for linked-exact, beside the same run, the selected debit and the balances available
Under the profile with the later operations a line has also "digits": the ranges of digits read by each operation on two numbers.
`e4run --earlier FILE`: the same under the earlier rule for names, each formation with its member `interned`.
Printing is compared with the reference evaluator (checks/compare.py), nothing about it is proved.
-/

open LoomE4 LoomE4.Names

borrow "E3/Main.lean" from Value.text until Row.words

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
  | .andNatural => ("and.natural", "and")
  | .andWrongKind => ("and.wrong-kind", "and")
  | .orNatural => ("or.natural", "or")
  | .orWrongKind => ("or.wrong-kind", "or")
  | .xorNatural => ("xor.natural", "xor")
  | .xorWrongKind => ("xor.wrong-kind", "xor")
  | .shlZero => ("shl.zero", "shl")
  | .shlNatural => ("shl.natural", "shl")
  | .shlWrongKind => ("shl.wrong-kind", "shl")
  | .shrNatural => ("shr.natural", "shr")
  | .shrWrongKind => ("shr.wrong-kind", "shr")
  | .mulNatural => ("mul.natural", "mul")
  | .mulWrongKind => ("mul.wrong-kind", "mul")
  | .divmodZero => ("divmod.zero", "divmod")
  | .divmodShort => ("divmod.short", "divmod")
  | .divmodFunded => ("divmod.funded", "divmod")
  | .divmodWrongKind => ("divmod.wrong-kind", "divmod")
  | .subWrongKind => ("sub.wrong-kind", "sub")
  | .topEntry => ("top.entry", "entry")
  | .tupleForm => ("tuple.form", "tuple")

/-- The rows whose construction is found after the work is held. -/
def sized : List Row → Bool
  | [.addNatural] | [.subNatural] | [.andNatural] | [.orNatural] | [.xorNatural] | [.shlNatural] | [.shrNatural] | [.mulNatural] | [.divmodFunded] => true
  | _ => false

/-- The check that refused.
SOURCE compiler/m2/editions/E3/EDITION.md: "Check pairs before holding, or work alone for work-only events."
Add, sub, the bitwise operations and the shifts on two naturals, but the left shift of 0, check work first and construction after sizing. -/
def phase (r : Refusal) : String :=
  if sized r.rows ∧ r.axis = .construction then "ConstructionCheck" else match r.rows, r.axis with
  | [.tupleForm], _ | [.caseForm], _ | [.lengthTuple], _
  | [.compareSameWidth], _ | [.compareDifferentWidth], _ | [.shlZero], _ | [.divmodZero], _ | [.divmodShort], _ => "PairCheck"
  | _, _ => "WorkCheck"

/-- What the headers show of the construction when a sized row is refused for work: the least and the greatest width. A gap
between them (`mulLo`) is not shown.
SOURCE compiler/m2/editions/E3/EDITION.md: "sufficient if max D=0, short if min D>0, otherwise undetermined" -/
def widths (r : Refusal) : String :=
  if r.axis = .work ∧ sized r.rows then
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
      ("operands", array (ops.map nameJson)), ("requested", array [if r.certified then "null" else toString r.work, orNull r.lo r.hi]),
      ("deficits", array [if r.certified then "null" else toString r.workDeficit, orNull r.consDeficitLo r.consDeficitHi]),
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
      | .divided q r a b c => ([("parts", array [array [toString q, nameJson a], array [toString r, nameJson b]]), ("formed", nameJson c),
          ("key", keyJson (.tuple [a, b]))] ++ (flags.head?.map fun _ => ("interned", array (flags.take 3 |>.map toString))).toList, flags.drop 3)
      | .chose a => ([("chose", nameJson a)], flags)
      | .entered => ([], flags)
    object ([("place", placeJson x.base.site x.base.visit), ("event", quoted (Row.words x.base.row).2),
      ("row", quoted (Row.words x.base.row).1), ("price", pairJson ⟨x.base.work, x.base.cons⟩),
      ("after", pairJson after), ("operands", array (x.operands.map nameJson))] ++ act) :: eventsJson flags rest

borrow "E3/Main.lean" from sample until answers

def Sweep.text : Sweep → String
  | .column => "column" | .dividend => "dividend" | .divisor => "divisor" | .compare => "compare" | .remainder => "remainder-emission"
  | .amount => "amount" | .copy => "copy"

/-- The digits read by the operations on two numbers, event by event: place, size pass, emission. The run is gone through once more, since
its events don't hold the operands. An event that is refused for construction or stopped under its hold has done its size pass, and
one refused for work or stopped before its quote nothing. -/
partial def readsOf (D : Catalogue) (P : Program) (σ : Schedule) (c : NConfig Nat) (acc : Array String) : List String :=
  let next := nstep newRule D P σ c
  let ranges : Option (List Range) → String
    | none => "null"
    | some l => array (l.map fun r => array [if r.right then "2" else "1", toString r.first, toString r.last, quoted (Sweep.text r.sweep)])
  let acc := match c.control with
    | .obtain _ s (.prim op) [.nat _ x, .nat _ y] [] =>
      let d := digits op x y
      let seen : Digits := match next with
        | .go _ => d
        | .stop o => if o.trace.length > c.trace.length then d else match o.result with
          | .cut r _ => ⟨if r.axis = .construction then d.size else none, none⟩
          | .interrupted i _ => ⟨if i.after = .hold then d.size else none, none⟩
          | _ => ⟨none, none⟩
      if seen = ⟨none, none⟩ then acc
      else acc.push (array [placeJson s (visitOf s (c.trace.map NEvent.base)), ranges seen.size, ranges seen.stage])
    | _ => acc
  match next with
  | .go c => readsOf D P σ c acc
  | .stop _ => acc.toList

/-- That list for a document whose profile shows it and which runs. -/
def readsJson (read : Decode.R Decode.Document) : List (String × String) :=
  match read with
  | .ok d => if d.later && d.grounds.isEmpty then match d.start with
      | .ok s => [("digits", array (readsOf s.names s.program s.schedule (nstart s.names 1 s.input s.allowance) #[]))]
      | _ => []
    else []
  | _ => []

borrow "E3/Main.lean" from answers until main

def main (args : List String) : IO UInt32 := do
  let (file, earlier) ← match args with
    | [file] => pure (file, false)
    | ["--earlier", file] => pure (file, true)
    | _ => do IO.eprintln "usage: e4run [--earlier] FILE (one start document per line)"; return 2
  for line in byteLines (← IO.FS.readBinFile file) do
    if !line.isEmpty then
      let (start, ordinary, linked) := answers line earlier
      IO.println (object ([("start", quoted start), ("ordinary", ordinary), ("linked-exact", linked)] ++ if earlier then [] else readsJson (Decode.documentOfBytes line)))
  return 0
