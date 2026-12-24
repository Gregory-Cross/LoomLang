import Lean.Elab.Command
import Text
import LoomE3.Decode
/-
No `sorry`, no axiom beyond Lean's three. The nine programs are those of their documents (texts/*.json), read by edition 3's reader;
its answer for each document is the outcome that the theorem speaks of. The statement once more, without the names of Real.lean. A
machine that meets no limit and five that do. And names and numbers that C would read otherwise are refused.
-/
open Lean Elab Command LoomE3 LoomText

example (M : Machine) (A : Assumed M) (o : Offer) (enters : (Shared.source.program o.pool).enters o.schedule o.input = true)
    (taken : M.taken Shared.text o) (done : M.exit Shared.text o = 0) (last : (M.view (M.run Shared.text o).1).guard = false) :
    ∃ r, M.record Shared.text o = some r ∧
      Runs ⟨[], [⟨"d", 1, .plain (.prim ⟨"d", "x"⟩ .add
        (.letIn ⟨"d", "y"⟩ (.loc ⟨"d", "a"⟩ 0) (.prim ⟨"d", "b"⟩ .add (.loc ⟨"d", "c"⟩ 0) (.loc ⟨"d", "c"⟩ 0)))
        (.letIn ⟨"d", "y"⟩ (.loc ⟨"d", "a"⟩ 0) (.prim ⟨"d", "b"⟩ .add (.loc ⟨"d", "c"⟩ 0) (.loc ⟨"d", "c"⟩ 0))))⟩], 0⟩
        o.schedule o.input o.allowance r :=
  ⟨_, (Shared.right M A o ⟨⟨trivial, ⟨trivial, trivial, trivial⟩⟩, ⟨trivial, ⟨trivial, trivial, trivial⟩⟩, trivial⟩ enters taken).1 ⟨done, last⟩, runs_iff.2 rfl⟩

/-- The same for a program of the shelf with a choice: the larger of x and `six`. -/
example (M : Machine) (A : Assumed M) (o : Offer) (six : o.pool "six" = some (.nat 6)) (x : Nat) (input : o.input = .nat x) (plan : o.schedule = none)
    (taken : M.taken Larger.text o) (done : M.exit Larger.text o = 0) (last : (M.view (M.run Larger.text o).1).guard = false) :
    ∃ r, M.record Larger.text o = some r ∧
      Runs ⟨[], [⟨"main", 1, .plain (.caseOf ⟨"main", "look"⟩ (.prim ⟨"main", "test"⟩ .compare (.loc ⟨"main", "a"⟩ 0) (.lit ⟨"main", "b"⟩ (.nat 6)))
        ⟨"order", 3⟩ [(0, .lit ⟨"main", "low"⟩ (.nat 6))] (some (.loc ⟨"main", "rest"⟩ 0)))⟩], 0⟩ none (.nat x) o.allowance r := by
  have prog : Larger.source.program o.pool = ⟨[], [⟨"main", 1, .plain (.caseOf ⟨"main", "look"⟩
      (.prim ⟨"main", "test"⟩ .compare (.loc ⟨"main", "a"⟩ 0) (.lit ⟨"main", "b"⟩ (.nat 6)))
      ⟨"order", 3⟩ [(0, .lit ⟨"main", "low"⟩ (.nat 6))] (some (.loc ⟨"main", "rest"⟩ 0)))⟩], 0⟩ := by
    simp [Larger.source, Source.program, Form.expr, Forms.exprs, exprOf, Paths.arms, Paths.other, six]
  have has : Larger.source.body.Has o.pool := ⟨⟨trivial, ⟨_, six⟩, trivial⟩, ⟨_, six⟩, trivial⟩
  have enters : (Larger.source.program o.pool).enters o.schedule o.input = true := by rw [prog, plan, input]; rfl
  refine ⟨_, (Larger.right M A o has enters taken).1 ⟨done, last⟩, ?_⟩
  rw [prog, plan, input]; exact runs_iff.2 rfl

/-- Not for want of a machine: on `strong` each accepted text ends with exit 0, for every offer that has the literals. -/
example (text : String) (p : Source) (ok : accepts text p = true) (o : Offer) (has : p.body.Has o.pool)
    (enters : (p.program o.pool).enters o.schedule o.input = true) :
    strong.exit text o = 0 ∧ strong.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance) := by
  obtain ⟨t, ht, laid⟩ := accepts_iff ok
  have T : strong.Taken text o t := ⟨ht, ⟨p, laid⟩, trivial⟩
  have r := text_right text p ok strong (model_assumed _) o has enters trivial
  exact ⟨(r.2 (strong_limit T)).1, r.1 (r.2 (strong_limit T))⟩

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`LoomText).isPrefixOf name then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (info matches .thmInfo _) && !name.isInternal then count := count + 1
  logInfo m!"axioms: {count} theorems, none on more than {allowed}"

def poolOf (l : List (String × Value)) (s : String) : Option Value := l.lookup s

run_cmd do
  let one : Value := .nat 1
  for (name, p, pool) in [("shelf", Shelf.source, [("two", .nat 2)]), ("zero", Zero.source, [("v1", one)]), ("shared", Shared.source, []),
      ("whole", Whole.source, [("one", one)]), ("larger", Larger.source, [("six", .nat 6)]),
      ("double", Double.source, [("zero", .nat 0), ("one", one), ("true", .case truth 1 .empty), ("false", .case truth 0 .empty)]),
      ("pair", Pair.source, [("n", one)]), ("branch", Branch.source, []), ("ways", Ways.source, [("one", one)])] do
    let bytes ← IO.FS.readBinFile s!"texts/{name}.json"
    let .ok d := Decode.documentOfBytes bytes | throwError "{name}: the document can't be read"
    let .ok s := d.start | throwError "{name}: no start"
    unless d.grounds.isEmpty && (repr s.program).pretty == (repr (p.program (poolOf pool))).pretty do
      throwError "{name}: another program"
  logInfo "programs: the nine are those of their documents"

/- Limits do occur in machines that have all the properties, in five ways, and then the exit isn't 0. In the third a whole record is there,
and it isn't the program's: so the theorem must ask for exit 0. The last two meet theirs at a line of a choice: one can't store the line that
announces the subject, the other breaks off with a fault where the path is selected. -/
run_cmd do
  let trial (text : String) (p : Source) (o : Offer) (weak : List (Weak × Status × Bool)) : CommandElabM Unit := do
    let right := outcome (p.program o.pool) o.schedule o.input o.allowance
    let same (r : Option Outcome) := (repr r).pretty == (repr (some right)).pretty
    let run (w : Weak) := (modelRun w text o, (model w).exit text o)
    unless (p.program o.pool).enters o.schedule o.input do throwError "a start that the language refuses"
    let (s, e) := run {}
    unless e == 0 && same s.1.record do throwError "the strong machine"
    for (w, st, whole) in weak do
      let (s, e) := run w
      unless e != 0 && s.1.limit && s.2 == st && s.1.record.isSome == whole && !same s.1.record do throwError "a weak machine"
  trial Whole.text Whole.source ⟨poolOf [("one", .nat 1)], .nat 5, ⟨1000, 1000⟩, none⟩
    [({ before := some 3, short := true }, .incomplete, false), ({ before := some 3, fault := true }, .invalid, false), ({ before := some 3 }, .done, true)]
  for x in [5, 6, 7] do
    trial Larger.text Larger.source ⟨poolOf [("six", .nat 6)], .nat x, ⟨1000, 1000⟩, none⟩
      [({ enter := some 6, short := true }, .incomplete, false), ({ select := some 6, fault := true }, .invalid, false)]
  logInfo "limits: five machines with one, never with exit 0"

/- The layout's own text for a program whose names C reads as they are is accepted. With a name that has one of these signs C reads
something else, or the emitter writes the sign in octal, and it is refused. -/
run_cmd do
  let trial (n : String) : Bool :=
    let p : Source := ⟨[(n, 2)], "d", "x", .letIn n (.op n (.cas ⟨n, 2⟩ 1) (.cons (.loc "a" 0) .nil)) (.lit "b" n)⟩
    accepts (String.ofList (p.tree c!"00" .a3b [3]).print) p
  let number (k j : Nat) : Bool :=
    let p : Source := ⟨[("c", k)], "d", "x", .caseOf "e" (.loc "a" 0) ⟨"c", k⟩ (.arm j (.loc "b" 0) (.els (.loc "g" 0)))⟩
    accepts (String.ofList (p.tree c!"00" .a3b []).print) p && !accepts (String.ofList (p.tree c!"00" .a3a []).print) p
  let case (k j : Nat) : Bool :=
    let p : Source := ⟨[("c", k)], "d", "x", .op "f" (.cas ⟨"c", k⟩ j) (.cons (.loc "a" 0) .nil)⟩
    accepts (String.ofList (p.tree c!"00" .a3b []).print) p
  unless case (2 ^ 65) (2 ^ 63 - 1) && number (2 ^ 65) (2 ^ 63 - 1) do throwError "a number that C reads is refused, or a choice passes in a3a-pair"
  if case (2 ^ 65) (2 ^ 63) || case (2 ^ 65) (2 ^ 64 + 1) || number (2 ^ 65) (2 ^ 63) || number (2 ^ 65) (2 ^ 64 + 1) then throwError "accepted with a number that C reads otherwise"
  unless trial "a.b-c 7_" do throwError "a plain name is refused"
  for n in ["a\\", "a\"b", "a\",\"b", "a\nb", "a??/", "a/*", "ä", "a\tb", "a,b", "a{"] do
    if trial n then throwError "accepted with the name {n}"
  logInfo "names: ten that C would read otherwise, or the emitter writes otherwise, are refused, and two numbers"
