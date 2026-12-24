import Lean.Elab.Command
import Text
import LoomE3.Decode
/-
No `sorry`, no axiom beyond Lean's three. The fourteen programs are those of their documents (texts/*.json), read by edition 3's reader;
its answer for each document is the outcome that the theorem speaks of. The statement once more, without the names of Real.lean. A
machine that meets no limit and six that do. Names and numbers that C would read otherwise are refused, and so are tables that are too small.
-/
open Lean Elab Command LoomE3 LoomText
abbrev Repeated.text := LoomText.Loop.text
abbrev Repeated.source := LoomText.Loop.source

example (M : Machine) (A : Assumed M) (build : M.depth = 64) (o : Offer) (enters : (Shared.source.program o.pool).enters o.schedule o.input = true)
    (taken : M.taken Shared.text o) (done : M.exit Shared.text o = 0) (last : (M.view (M.run Shared.text o).1).guard = false) :
    ∃ r, M.record Shared.text o = some r ∧
      Runs ⟨[], [⟨"d", 1, .plain (.prim ⟨"d", "x"⟩ .add
        (.letIn ⟨"d", "y"⟩ (.loc ⟨"d", "a"⟩ 0) (.prim ⟨"d", "b"⟩ .add (.loc ⟨"d", "c"⟩ 0) (.loc ⟨"d", "c"⟩ 0)))
        (.letIn ⟨"d", "y"⟩ (.loc ⟨"d", "a"⟩ 0) (.prim ⟨"d", "b"⟩ .add (.loc ⟨"d", "c"⟩ 0) (.loc ⟨"d", "c"⟩ 0))))⟩], 0⟩
        o.schedule o.input o.allowance r :=
  ⟨_, (Shared.right M A build o (by
    intro d h; cases List.mem_singleton.1 h
    exact ⟨⟨trivial, ⟨trivial, trivial, trivial⟩⟩, ⟨trivial, ⟨trivial, trivial, trivial⟩⟩, trivial⟩) enters taken).1 ⟨done, last⟩, runs_iff.2 rfl⟩

/-- The same for a program of the shelf with a choice: the larger of x and `six`. -/
example (M : Machine) (A : Assumed M) (build : M.depth = 64) (o : Offer) (six : o.pool "six" = some (.nat 6)) (x : Nat) (input : o.input = .nat x) (plan : o.schedule = none)
    (taken : M.taken Larger.text o) (done : M.exit Larger.text o = 0) (last : (M.view (M.run Larger.text o).1).guard = false) :
    ∃ r, M.record Larger.text o = some r ∧
      Runs ⟨[], [⟨"main", 1, .plain (.caseOf ⟨"main", "look"⟩ (.prim ⟨"main", "test"⟩ .compare (.loc ⟨"main", "a"⟩ 0) (.lit ⟨"main", "b"⟩ (.nat 6)))
        ⟨"order", 3⟩ [(0, .lit ⟨"main", "low"⟩ (.nat 6))] (some (.loc ⟨"main", "rest"⟩ 0)))⟩], 0⟩ none (.nat x) o.allowance r := by
  have prog : Larger.source.program o.pool = ⟨[], [⟨"main", 1, .plain (.caseOf ⟨"main", "look"⟩
      (.prim ⟨"main", "test"⟩ .compare (.loc ⟨"main", "a"⟩ 0) (.lit ⟨"main", "b"⟩ (.nat 6)))
      ⟨"order", 3⟩ [(0, .lit ⟨"main", "low"⟩ (.nat 6))] (some (.loc ⟨"main", "rest"⟩ 0)))⟩], 0⟩ := by
    simp [Larger.source, Source.program, Form.expr, Forms.exprs, exprOf, Paths.arms, Paths.other, six]
  have has : Larger.source.Has o.pool := by
    intro d h; cases List.mem_singleton.1 h
    exact ⟨⟨trivial, ⟨_, six⟩, trivial⟩, ⟨_, six⟩, trivial⟩
  have enters : (Larger.source.program o.pool).enters o.schedule o.input = true := by rw [prog, plan, input]; rfl
  refine ⟨_, (Larger.right M A build o has enters taken).1 ⟨done, last⟩, ?_⟩
  rw [prog, plan, input]; exact runs_iff.2 rfl

/-- And for one with calls: the sum of the numbers up to x, by a definition that calls itself. -/
example (M : Machine) (A : Assumed M) (build : M.depth = 64) (o : Offer) (zero : o.pool "zero" = some (.nat 0)) (one : o.pool "one" = some (.nat 1)) (x : Nat)
    (input : o.input = .nat x) (plan : o.schedule = none)
    (taken : M.taken Sum.text o) (done : M.exit Sum.text o = 0) (last : (M.view (M.run Sum.text o).1).guard = false) :
    ∃ r, M.record Sum.text o = some r ∧
      Runs ⟨[], [⟨"main", 1, .plain (.call ⟨"main", "startSum"⟩ 1 [.loc ⟨"main", "n"⟩ 0])⟩,
        ⟨"sum", 1, .plain (.caseOf ⟨"sum", "look"⟩ (.prim ⟨"sum", "test"⟩ .compare (.loc ⟨"sum", "a"⟩ 0) (.lit ⟨"sum", "b"⟩ (.nat 0)))
          ⟨"order", 3⟩ [(1, .lit ⟨"sum", "done"⟩ (.nat 0))] (some (.prim ⟨"sum", "step"⟩ .add (.loc ⟨"sum", "head"⟩ 0)
            (.call ⟨"sum", "tail"⟩ 1 [.prim ⟨"sum", "dec"⟩ .sub (.loc ⟨"sum", "n2"⟩ 0) (.lit ⟨"sum", "one"⟩ (.nat 1))]))))⟩], 0⟩
        none (.nat x) o.allowance r := by
  have prog : Sum.source.program o.pool = ⟨[], [⟨"main", 1, .plain (.call ⟨"main", "startSum"⟩ 1 [.loc ⟨"main", "n"⟩ 0])⟩,
        ⟨"sum", 1, .plain (.caseOf ⟨"sum", "look"⟩ (.prim ⟨"sum", "test"⟩ .compare (.loc ⟨"sum", "a"⟩ 0) (.lit ⟨"sum", "b"⟩ (.nat 0)))
          ⟨"order", 3⟩ [(1, .lit ⟨"sum", "done"⟩ (.nat 0))] (some (.prim ⟨"sum", "step"⟩ .add (.loc ⟨"sum", "head"⟩ 0)
            (.call ⟨"sum", "tail"⟩ 1 [.prim ⟨"sum", "dec"⟩ .sub (.loc ⟨"sum", "n2"⟩ 0) (.lit ⟨"sum", "one"⟩ (.nat 1))]))))⟩], 0⟩ := by
    simp [Sum.source, Source.program, Form.expr, Forms.exprs, exprOf, Paths.arms, Paths.other, zero, one]
  have has : Sum.source.Has o.pool := by
    intro d h
    simp only [Sum.source, List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with rfl | rfl
    · exact ⟨trivial, trivial⟩
    · exact ⟨⟨trivial, ⟨_, zero⟩, trivial⟩, ⟨_, zero⟩, trivial, ⟨⟨trivial, ⟨_, one⟩, trivial⟩, trivial⟩, trivial⟩
  have enters : (Sum.source.program o.pool).enters o.schedule o.input = true := by rw [prog, plan, input]; rfl
  refine ⟨_, (Sum.right M A build o has enters taken).1 ⟨done, last⟩, ?_⟩
  rw [prog, plan, input]; exact runs_iff.2 rfl

/-- Not for want of a machine: on `strong` each accepted text ends with exit 0, for every offer that has the literals. -/
example (D : Nat) (text : String) (p : Source) (ok : accepts D text p = true) (o : Offer) (has : p.Has o.pool)
    (enters : (p.program o.pool).enters o.schedule o.input = true) :
    (strong D).exit text o = 0 ∧ (strong D).record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance) := by
  have r := text_right D text p ok (strong D) (model_assumed _ _) rfl o has enters trivial
  exact ⟨(r.2 strong_limit).1, r.1 (r.2 strong_limit)⟩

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
      ("pair", Pair.source, [("n", one)]), ("branch", Branch.source, []), ("ways", Ways.source, [("one", one)]),
      ("sum", Sum.source, [("zero", .nat 0), ("one", one)]), ("walk", Walk.source, [("zero", .nat 0), ("one", one)]), ("loop", Repeated.source, []),
      ("entry", Entry.source, [("v0", .nat 0), ("v1", one)]), ("turns", Turns.source, [("zero", .nat 0), ("one", one), ("five", .nat 5)])] do
    let bytes ← IO.FS.readBinFile s!"texts/{name}.json"
    let .ok d := Decode.documentOfBytes bytes | throwError "{name}: the document can't be read"
    let .ok s := d.start | throwError "{name}: no start"
    unless d.grounds.isEmpty && (repr s.program).pretty == (repr (p.program (poolOf pool))).pretty do
      throwError "{name}: another program"
  logInfo "programs: the fourteen are those of their documents"

/- Limits do occur in machines that have all the properties, in six ways, and then the exit isn't 0, but for the last. In the third a whole record is
there, and it isn't the program's: so the theorem must ask for exit 0. Two meet theirs at a line of a choice. The last meets it at a call in a frame that is
too deep: a whole record, not the program's, and exit 0, and only `guard` tells it: so the theorem must ask for that too. What `exec` computes is what the
machine does (`exec_run`). -/
run_cmd do
  let trial (text : String) (p : Source) (o : Offer) (weak : List (Weak × Status × Bool)) : CommandElabM Unit := do
    let right := outcome (p.program o.pool) o.schedule o.input o.allowance
    let same (r : Option Outcome) := (repr r).pretty == (repr (some right)).pretty
    let some t := LoomText.read text | throwError "no tree"
    let some g := t.root | throwError "no root"
    let run (w : Weak) : CommandElabM (Memory × Status × Nat) := do
      let some (s, st) := exec 64 w text o t 100000 [(g, g.body)] (modelStart o) | throwError "no end"
      return (s.m, st, if st = .done ∧ (s.m.limit = false ∨ s.m.guard = true) then 0 else 3)
    unless (p.program o.pool).enters o.schedule o.input do throwError "a start that the language refuses"
    let (m, _, e) ← run {}
    unless e == 0 && !m.limit && !m.guard && same m.record do throwError "the strong machine"
    for (w, want, whole) in weak do
      let (m, st, e) ← run w
      unless (e == 0) == w.deep.isSome && m.guard == w.deep.isSome && m.limit && st == want && m.record.isSome == whole && !same m.record do throwError "a weak machine"
  trial Whole.text Whole.source ⟨poolOf [("one", .nat 1)], .nat 5, ⟨1000, 1000⟩, none⟩
    [({ before := some 3, short := true }, .incomplete, false), ({ before := some 3, fault := true }, .invalid, false), ({ before := some 3 }, .done, true)]
  for x in [5, 6, 7] do
    trial Larger.text Larger.source ⟨poolOf [("six", .nat 6)], .nat x, ⟨1000, 1000⟩, none⟩
      [({ enter := some 6, short := true }, .incomplete, false), ({ select := some 6, fault := true }, .invalid, false)]
  -- limits inside a called function go up to `root`
  let calls := poolOf [("zero", .nat 0), ("one", .nat 1), ("five", .nat 5)]
  trial Sum.text Sum.source ⟨calls, .nat 4, ⟨1000, 1000⟩, none⟩
    [({ before := some 20, short := true }, .incomplete, false), ({ before := some 20, fault := true }, .invalid, false), ({ deep := some 4 }, .done, true)]
  -- on the texts with calls: runs to the end, with less allowance, and with a plan. (`textcheck --machine` makes many more)
  for (text, p, input) in [(Sum.text, Sum.source, Value.nat 3), (Walk.text, Walk.source, .tuple [.nat 3, .nat 4]), (Turns.text, Turns.source, .nat 3),
      (Entry.text, Entry.source, .nat 2), (Repeated.text, Repeated.source, .case ⟨"a", 2⟩ 1 (.case ⟨"a", 2⟩ 1 (.case ⟨"a", 2⟩ 0 .empty)))] do
    let pool := fun s => (poolOf [("v0", .nat 0), ("v1", .nat 1)] s).or (calls s)
    for W in [3000, 17] do trial text p ⟨pool, input, ⟨W, 1000⟩, none⟩ []
    let all := outcome (p.program pool) none input ⟨3000, 1000⟩
    unless all.result matches .returned _ do throwError "it doesn't end with a value"
    for (e, a) in (all.trace.reverse.drop 4).zip [After.beforeQuote, .hold, .commit] do
      trial text p ⟨pool, input, ⟨3000, 1000⟩, some ⟨e.site, e.visit, a, "stack guard"⟩⟩ []
  logInfo "limits: six machines with one; only the guard for deep calls ends with exit 0"

/-- The layout's own text of a program, with tables for D frames. -/
def ownText (D : Nat) (p : Source) (profile : Profile := .a3b) (written : List Nat := []) : String :=
  let l := p.needs D
  String.ofList (p.tree ⟨c!"00", profile, written, l.getD 0 0 + 1, l.getD 1 0, l.getD 2 0, l.getD 3 0, List.range p.defs.length⟩).print

/- The layout's own text for a program whose names C reads as they are is accepted. With a name that has one of these signs C reads
something else, or the emitter writes the sign in octal, and it is refused. -/
run_cmd do
  let own (p : Source) (profile : Profile := .a3b) (written : List Nat := []) : Bool := accepts 64 (ownText 64 p profile written) p
  let trial (n : String) : Bool :=
    own ⟨[(n, 2)], [⟨"d", ["x"], .letIn n (.op n (.cas ⟨n, 2⟩ 1) (.cons (.op "a" (.call 1) (.cons (.loc "y" 0) .nil)) .nil)) (.lit "b" n)⟩, ⟨n, [n], .loc "z" 0⟩]⟩ (written := [4])
  let number (k j : Nat) : Bool :=
    let p : Source := ⟨[("c", k)], [⟨"d", ["x"], .caseOf "e" (.loc "a" 0) ⟨"c", k⟩ (.arm j (.loc "b" 0) (.els (.loc "g" 0)))⟩]⟩
    own p && !own p .a3a
  let case (k j : Nat) : Bool := own ⟨[("c", k)], [⟨"d", ["x"], .op "f" (.cas ⟨"c", k⟩ j) (.cons (.loc "a" 0) .nil)⟩]⟩
  unless case (2 ^ 65) (2 ^ 63 - 1) && number (2 ^ 65) (2 ^ 63 - 1) do throwError "a number that C reads is refused, or a choice passes in a3a-pair"
  if case (2 ^ 65) (2 ^ 63) || case (2 ^ 65) (2 ^ 64 + 1) || number (2 ^ 65) (2 ^ 63) || number (2 ^ 65) (2 ^ 64 + 1) then throwError "accepted with a number that C reads otherwise"
  unless trial "a.b-c 7_" do throwError "a plain name is refused"
  for n in ["a\\", "a\"b", "a\",\"b", "a\nb", "a??/", "a/*", "ä", "a\tb", "a,b", "a{"] do
    if trial n then throwError "accepted with the name {n}"
  logInfo "names: ten that C would read otherwise, or the emitter writes otherwise, are refused, and two numbers"

/- Calls: the tables must have room for the build's number of frames; a call needs its number of arguments and its definition; two sites are one only if
definition and occurrence agree, not if the joined names do. -/
run_cmd do
  for (n, text, p) in [("sum", Sum.text, Sum.source), ("walk", Walk.text, Walk.source), ("entry", Entry.text, Entry.source), ("turns", Turns.text, Turns.source)] do
    unless accepts 63 text p && !accepts 65 text p do throwError "{n}: tables for 64 frames"
  let calls (body : Form) (ys : List String) : Source := ⟨[], [⟨"d", ["x"], body⟩, ⟨"f", ys, .loc "z" 0⟩]⟩
  let one : Forms := .cons (.loc "a" 0) .nil
  unless accepts 64 (ownText 64 (calls (.op "c" (.call 1) one) ["y"])) (calls (.op "c" (.call 1) one) ["y"]) do throwError "a call is refused"
  for p in [calls (.op "c" (.call 1) one) ["y", "w"], calls (.op "c" (.call 1) one) [], calls (.op "c" (.call 2) one) ["y"], ⟨[], [⟨"d", ["x", "y"], .loc "z" 0⟩]⟩, ⟨[], []⟩] do
    if accepts 64 (ownText 64 p) p then throwError "accepted, though it doesn't fit"
  let p : Source := ⟨[], [⟨"a", ["x"], .op "b.c" (.call 1) one⟩, ⟨"a.b", ["y"], .loc "c" 0⟩]⟩
  unless (p.tree ⟨[], .a3b, [], 0, 0, 0, 0, []⟩).first == none do throwError "two sites are taken for one"
  -- an order of the functions that leaves one out, or has one twice
  let p := calls (.op "c" (.call 1) one) ["y"]
  for order in [[0], [1], [], [0, 1, 1], [0, 0]] do
    let l := p.needs 64
    let t := String.ofList (p.tree ⟨c!"00", .a3b, [], l.getD 0 0 + 1, l.getD 1 0, l.getD 2 0, l.getD 3 0, order⟩).print
    if accepts 64 t p then throwError "accepted with the functions {order}"
  logInfo "calls: tables, arguments, sites and the order of the functions"
