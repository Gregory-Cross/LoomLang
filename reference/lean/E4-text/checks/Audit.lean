import Lean.Elab.Command
import Texts
import LoomE4.Decode
/-
No `sorry`, no axiom beyond Lean's three. The eighteen programs are those of their documents (texts/*.json), read by edition 4's reader;
its answer for each document is the outcome that the theorem speaks of. The statement once more, without the names of Real.lean. A
machine that meets no limit and others that do. Names and numbers that C would read otherwise are refused, and so are drivers with a fault.
-/
open Lean Elab Command LoomE4 LoomText4
abbrev Repeated.text := LoomText4.Loop.text
abbrev Repeated.source := LoomText4.Loop.source

example (M : Machine) (A : Assumed M) (o : Offer) (enters : (Shared.source.program o.pool).enters o.schedule o.input = true)
    (taken : M.taken Shared.text o) (done : M.exit Shared.text o = 0) :
    ∃ r, M.record Shared.text o = some r ∧
      Runs ⟨[], [⟨"d", 1, .plain (.prim ⟨"d", "x"⟩ .add
        (.letIn ⟨"d", "y"⟩ (.loc ⟨"d", "a"⟩ 0) (.prim ⟨"d", "b"⟩ .add (.loc ⟨"d", "c"⟩ 0) (.loc ⟨"d", "c"⟩ 0)))
        (.letIn ⟨"d", "y"⟩ (.loc ⟨"d", "a"⟩ 0) (.prim ⟨"d", "b"⟩ .add (.loc ⟨"d", "c"⟩ 0) (.loc ⟨"d", "c"⟩ 0))))⟩], 0⟩
        o.schedule o.input o.allowance r :=
  ⟨_, (Shared.right M A o (by
    intro d h; cases List.mem_singleton.1 h
    exact ⟨⟨trivial, ⟨trivial, trivial, trivial⟩⟩, ⟨trivial, ⟨trivial, trivial, trivial⟩⟩, trivial⟩) enters taken).1 done, runs_iff.2 rfl⟩

/-- The same for a program of the shelf with a choice: the larger of x and `six`. -/
example (M : Machine) (A : Assumed M) (o : Offer) (six : o.pool "six" = some (.nat 6)) (x : Nat) (input : o.input = .nat x) (plan : o.schedule = none)
    (taken : M.taken Larger.text o) (done : M.exit Larger.text o = 0) :
    ∃ r, M.record Larger.text o = some r ∧
      Runs ⟨[], [⟨"main", 1, .plain (.caseOf ⟨"main", "look"⟩ (.prim ⟨"main", "test"⟩ .compare (.loc ⟨"main", "a"⟩ 0) (.lit ⟨"main", "b"⟩ (.nat 6)))
        ⟨"order", 3⟩ [(0, .lit ⟨"main", "low"⟩ (.nat 6))] (some (.loc ⟨"main", "rest"⟩ 0)))⟩], 0⟩ none (.nat x) o.allowance r := by
  have prog : Larger.source.program o.pool = ⟨[], [⟨"main", 1, .plain (.caseOf ⟨"main", "look"⟩
      (.prim ⟨"main", "test"⟩ .compare (.loc ⟨"main", "a"⟩ 0) (.lit ⟨"main", "b"⟩ (.nat 6)))
      ⟨"order", 3⟩ [(0, .lit ⟨"main", "low"⟩ (.nat 6))] (some (.loc ⟨"main", "rest"⟩ 0)))⟩], 0⟩ := by
    simp [Larger.source, Source.program, Doing.body, Form.expr, Forms.exprs, exprOf, Paths.arms, Paths.other, six]
  have has : Larger.source.Has o.pool := by
    intro d h; cases List.mem_singleton.1 h
    exact ⟨⟨trivial, ⟨_, six⟩, trivial⟩, ⟨_, six⟩, trivial⟩
  have enters : (Larger.source.program o.pool).enters o.schedule o.input = true := by rw [prog, plan, input]; rfl
  refine ⟨_, (Larger.right M A o has enters taken).1 done, ?_⟩
  rw [prog, plan, input]; exact runs_iff.2 rfl

/-- And for one with calls: the sum of the numbers up to x, by a definition that calls itself. -/
example (M : Machine) (A : Assumed M) (o : Offer) (zero : o.pool "zero" = some (.nat 0)) (one : o.pool "one" = some (.nat 1)) (x : Nat)
    (input : o.input = .nat x) (plan : o.schedule = none)
    (taken : M.taken Sum.text o) (done : M.exit Sum.text o = 0) :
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
    simp [Sum.source, Source.program, Doing.body, Form.expr, Forms.exprs, exprOf, Paths.arms, Paths.other, zero, one]
  have has : Sum.source.Has o.pool := by
    intro d h
    simp only [Sum.source, List.mem_cons, List.not_mem_nil, or_false] at h
    rcases h with rfl | rfl
    · exact ⟨trivial, trivial⟩
    · exact ⟨⟨trivial, ⟨_, zero⟩, trivial⟩, ⟨_, zero⟩, trivial, ⟨⟨trivial, ⟨_, one⟩, trivial⟩, trivial⟩, trivial⟩
  have enters : (Sum.source.program o.pool).enters o.schedule o.input = true := by rw [prog, plan, input]; rfl
  refine ⟨_, (Sum.right M A o has enters taken).1 done, ?_⟩
  rw [prog, plan, input]; exact runs_iff.2 rfl

/-- Not for want of a machine: on `strong` each accepted text ends with exit 0, for every offer that has the literals. -/
example (text : String) (p : Source) (ok : accepts text p = true) (o : Offer) (has : p.Has o.pool)
    (enters : (p.program o.pool).enters o.schedule o.input = true) :
    strong.exit text o = 0 ∧ strong.record text o = some (outcome (p.program o.pool) o.schedule o.input o.allowance) := by
  have r := text_right text p ok strong (model_assumed _) o has enters trivial
  have e : strong.exit text o = 0 := model_done (r.2 strong_limit).1 strong_limit
  exact ⟨e, r.1 e⟩

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`LoomText4).isPrefixOf name then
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
      ("entry", Entry.source, [("v0", .nat 0), ("v1", one)]), ("turns", Turns.source, [("zero", .nat 0), ("one", one), ("five", .nat 5)]),
      ("seven", Seven.source, [("three", .nat 3)]), ("three", Three.source, [("zero", .nat 0), ("one", one), ("yes", .case truth 1 .empty), ("no", .case truth 0 .empty)]),
      ("two", Two.source, [("one", one)]), ("count", Count.source, [("zero", .nat 0), ("one", one)])] do
    let bytes ← IO.FS.readBinFile s!"texts/{name}.json"
    let .ok d := Decode.documentOfBytes bytes | throwError "{name}: the document can't be read"
    let .ok s := d.start | throwError "{name}: no start"
    unless d.grounds.isEmpty && (repr s.program).pretty == (repr (p.program (poolOf pool))).pretty do
      throwError "{name}: another program"
  logInfo "programs: the eighteen are those of their documents"

/- Limits do occur in machines that have all the properties, and then the exit isn't 0. In the third and at a call in a frame that is too deep a whole record
is there, and it isn't the program's: so the theorem must ask for exit 0. What `exec` computes is what the machine does (`exec_run`). -/
run_cmd do
  let trial (text : String) (p : Source) (o : Offer) (weak : List (Weak × Status × Bool)) : CommandElabM Unit := do
    let right := outcome (p.program o.pool) o.schedule o.input o.allowance
    let same (r : Option Outcome) := (repr r).pretty == (repr (some right)).pretty
    let some t := LoomText4.read text | throwError "no tree"
    let some g := t.root | throwError "no root"
    let run (w : Weak) : CommandElabM (Memory × Status × Nat) := do
      let some (s, st) := exec w text o t 100000 [(g, g.body)] (modelStart o) | throwError "no end"
      return (s.m, st, if st = .done ∧ s.m.limit = false then 0 else 3)
    unless (p.program o.pool).enters o.schedule o.input do throwError "a start that the language refuses"
    let (m, _, e) ← run {}
    unless e == 0 && !m.limit && same m.record do throwError "the strong machine"
    for (w, want, whole) in weak do
      let (m, st, e) ← run w
      unless e != 0 && m.limit && st == want && m.record.isSome == whole && !same m.record do throwError "a weak machine"
  trial Whole.text Whole.source ⟨poolOf [("one", .nat 1)], .nat 5, ⟨1000, 1000⟩, none⟩
    [({ before := some 3, short := true }, .incomplete, false), ({ before := some 3, fault := true }, .invalid, false), ({ before := some 3 }, .done, true)]
  for x in [5, 6, 7] do
    trial Larger.text Larger.source ⟨poolOf [("six", .nat 6)], .nat x, ⟨1000, 1000⟩, none⟩
      [({ enter := some 6, short := true }, .incomplete, false), ({ select := some 6, fault := true }, .invalid, false)]
  -- limits inside a called function go up to `root`
  let calls := poolOf [("zero", .nat 0), ("one", .nat 1), ("five", .nat 5)]
  trial Sum.text Sum.source ⟨calls, .nat 4, ⟨1000, 1000⟩, none⟩
    [({ before := some 20, short := true }, .incomplete, false), ({ before := some 20, fault := true }, .invalid, false), ({ deep := some 4 }, .done, true),
     ({ own := some (.opened 11), fault := true }, .invalid, false), ({ own := some (.ret 7), fault := true }, .invalid, false)]
  trial Turns.text Turns.source ⟨calls, .nat 3, ⟨1000, 1000⟩, none⟩
    [({ own := some (.hand 18), fault := true }, .invalid, false), ({ deep := some 1 }, .done, true)]
  trial Repeated.text Repeated.source ⟨calls, .case ⟨"a", 2⟩ 1 (.case ⟨"a", 2⟩ 0 .empty), ⟨1000, 1000⟩, none⟩ [({ own := some (.jump 8), fault := true }, .invalid, false)]
  -- the search among the rules
  let peano (n : Nat) : Value := Nat.repeat (.case ⟨"peano", 2⟩ 1) n (.case ⟨"peano", 2⟩ 0 .empty)
  for x in [Value.case option 1 (.case option 1 (.nat 7)), .case option 1 (.nat 7), .nat 7] do
    trial Two.text Two.source ⟨calls, x, ⟨1000, 1000⟩, none⟩ [({ matching := some 8, fault := true }, .invalid, false), ({ matching := some 8, short := true }, .incomplete, false)]
  for x in [peano 0, peano 3, .case ⟨"peano", 2⟩ 0 (.nat 1), .nat 5] do trial Count.text Count.source ⟨calls, x, ⟨1000, 1000⟩, none⟩ []
  -- on the texts with calls: runs to the end, with less allowance, and with a plan. (`textcheck --machine` makes many more)
  for (text, p, input) in [(Sum.text, Sum.source, Value.nat 3), (Walk.text, Walk.source, .tuple [.nat 3, .nat 4]), (Turns.text, Turns.source, .nat 3),
      (Entry.text, Entry.source, .nat 2), (Seven.text, Seven.source, .nat 22), (Count.text, Count.source, peano 2), (Repeated.text, Repeated.source, .case ⟨"a", 2⟩ 1 (.case ⟨"a", 2⟩ 1 (.case ⟨"a", 2⟩ 0 .empty)))] do
    let pool := fun s => (poolOf [("v0", .nat 0), ("v1", .nat 1), ("three", .nat 3)] s).or (calls s)
    for W in [3000, 17] do trial text p ⟨pool, input, ⟨W, 1000⟩, none⟩ []
    let all := outcome (p.program pool) none input ⟨3000, 1000⟩
    unless all.result matches .returned _ do throwError "it doesn't end with a value"
    for (e, a) in (all.trace.reverse.drop 4).zip [After.beforeQuote, .hold, .commit] do
      trial text p ⟨pool, input, ⟨3000, 1000⟩, some ⟨e.site, e.visit, a, "stack guard"⟩⟩ []
  logInfo "limits: twelve kinds of machines with one, and none ends with exit 0"

/-- The layout's own text of a program, with these drivers, and tables for some frames. -/
def ownText (p : Source) (written : List Nat := []) (drivers : List Driver := []) (order : List Nat := List.range p.defs.length) : String :=
  String.ofList (p.tree ⟨c!"00", written, 99, 9, 9, 9, drivers, order⟩).print

/- The layout's own text for a program whose names C reads as they are is accepted. With a name that has one of these signs C reads
something else, or the emitter writes the sign in octal, and it is refused. -/
run_cmd do
  let own (p : Source) (written : List Nat := []) (ds : List Driver := []) : Bool := accepts (ownText p written ds) p
  let trial (n : String) : Bool :=
    own ⟨[(n, 2)], [⟨"d", ["x"], .plain (.letIn n (.op n (.cas ⟨n, 2⟩ 1) (.cons (.op "a" (.call 1) (.cons (.loc "y" 0) .nil)) .nil)) (.lit "b" n))⟩, ⟨n, [n], .plain (.loc "z" 0)⟩]⟩ (written := [4])
  let number (k j : Nat) : Bool := own ⟨[("c", k)], [⟨"d", ["x"], .plain (.caseOf "e" (.loc "a" 0) ⟨"c", k⟩ (.arm j (.loc "b" 0) (.els (.loc "g" 0))))⟩]⟩
  let case (k j : Nat) : Bool := own ⟨[("c", k)], [⟨"d", ["x"], .plain (.op "f" (.cas ⟨"c", k⟩ j) (.cons (.loc "a" 0) .nil))⟩]⟩
  unless case (2 ^ 65) (2 ^ 63 - 1) && number (2 ^ 65) (2 ^ 63 - 1) do throwError "a number that C reads is refused"
  if case (2 ^ 65) (2 ^ 63) || case (2 ^ 65) (2 ^ 64 + 1) || number (2 ^ 65) (2 ^ 63) || number (2 ^ 65) (2 ^ 64 + 1) then throwError "accepted with a number that C reads otherwise"
  -- the runtime and `faults` would look for `c` in different ways
  let twice (l : List (String × Nat)) : Bool := own ⟨l, [⟨"d", ["x"], .plain (.loc "a" 0)⟩]⟩
  unless twice [("c", 2), ("b", 3)] do throwError "two choices are refused"
  for l in [[("c", 2), ("c", 3)], [("c", 2), ("c", 2)], [("order", 3)]] do if twice l then throwError "accepted with a choice that is declared twice"
  unless trial "a.b-c 7_" do throwError "a plain name is refused"
  for n in ["a\\", "a\"b", "a\",\"b", "a\nb", "a??/", "a/*", "ä", "a\tb", "a,b", "a{"] do
    if trial n then throwError "accepted with the name {n}"
  logInfo "names: ten that C would read otherwise, or the emitter writes otherwise, are refused, two numbers, and a choice that is declared twice"

/- Calls and drivers: a call needs its number of arguments and its definition; two sites are one only if definition and occurrence agree; the drivers need
each way, no other, one number each, and room for the arguments; a call goes through a driver if and only if its definition hands calls over. -/
run_cmd do
  let one : Forms := .cons (.loc "a" 0) .nil
  let calls (body : Form) (ys : List String) : Source := ⟨[], [⟨"d", ["x"], .plain body⟩, ⟨"f", ys, .plain (.loc "z" 0)⟩]⟩
  let good := calls (.op "c" (.call 1) one) ["y"]
  unless accepts (ownText good) good do throwError "a call is refused"
  for p in [calls (.op "c" (.call 1) one) ["y", "w"], calls (.op "c" (.call 1) one) [], calls (.op "c" (.call 2) one) ["y"], ⟨[], [⟨"d", ["x", "y"], .plain (.loc "z" 0)⟩]⟩, ⟨[], []⟩] do
    if accepts (ownText p) p then throwError "accepted, though it doesn't fit"
  let p : Source := ⟨[], [⟨"a", ["x"], .plain (.op "b.c" (.call 1) one)⟩, ⟨"a.b", ["y"], .plain (.loc "c" 0)⟩]⟩
  unless (p.tree ⟨[], [], 0, 0, 0, 0, [], []⟩).first == none do throwError "two sites are taken for one"
  for order in [[0], [1], [], [0, 1, 1], [0, 0]] do
    if accepts (ownText good (order := order)) good then throwError "accepted with the functions {order}"
  -- d calls f (row 3), f hands over to g (row 5), g back to f with two arguments (row 8), h is none of them. As `definition_0`, which isn't printed, d would hand over too
  let two : Forms := .cons (.loc "a" 0) (.cons (.loc "b" 0) .nil)
  let p : Source := ⟨[], [⟨"d", ["x"], .plain (.op "c" (.call 1) two)⟩, ⟨"f", ["y", "z"], .plain (.op "e" (.call 2) one)⟩, ⟨"g", ["w"], .plain (.op "k" (.call 1) two)⟩, ⟨"h", ["v"], .plain (.loc "u" 0)⟩]⟩
  let ways := [(3, 1), (5, 2), (8, 1)]
  unless p.given == [[(3, 1)], [(5, 2)], [(8, 1)], []] do throwError "the calls that are handed over: {p.given}"
  unless accepts (ownText p (drivers := [⟨1, 2, ways⟩])) p do throwError "a driver is refused"
  for (what, ds) in [("no driver", []), ("one way less", [⟨1, 2, [(3, 1), (5, 2)]⟩]), ("no first way", [⟨1, 2, [(5, 2), (8, 1)]⟩]), ("a way to another", [⟨1, 2, [(3, 1), (5, 3), (8, 1)]⟩]),
      ("too little room", [⟨1, 1, ways⟩]), ("two of one number", [⟨1, 2, ways⟩, ⟨1, 2, ways⟩]), ("a row that is there twice", [⟨1, 2, (5, 3) :: ways⟩]),
      ("a row that is none", [⟨1, 2, ways ++ [(77, 1)]⟩])] do
    if accepts (ownText p (drivers := ds)) p then throwError "accepted with {what}"
  -- the text of edition 3 for the same program has no driver and no `a1_hand`; its image column is 3
  let own := ownText p (drivers := [⟨1, 2, ways⟩])
  for (a, b) in [(",0,4,declared", ",0,3,declared"), ("if(!group_1(r,&f,3,pass))", "if(!definition_1(r,&f,3,pass))"), ("while((call=r->handed))", "while(0)"), ("a1_hand(r,&f,5,pass)", "a1_hand(r,&f,8,pass)"),
      ("a1_carry(r,call,given,pass,2)", "a1_carry(r,call,given,pass,1)"), ("(r,caller,5,pass)", "(r,caller,8,pass)"), ("else return a1_lost(r);", "")] do
    unless (own.splitOn a).length > 1 do throwError "nothing to change: {a}"
    if accepts (own.replace a b) p then throwError "accepted with {b}"
  if accepts (String.ofList (p.tree ⟨c!"00", [], 2 ^ 64 + 1, 9, 9, 9, [⟨1, 2, ways⟩], List.range 4⟩).print) p then throwError "accepted with a table that C can't have"
  -- C would read 2^64 + 1 as 1, and the second argument would lie outside the array
  if accepts (ownText p (drivers := [⟨1, 2 ^ 64 + 1, ways⟩])) p then throwError "accepted with room that C reads otherwise"
  -- rules: a head for each parameter, a rule that fits every call, and the arrays as they stand
  let rules (rs : List Ruling) : Source := ⟨[], [⟨"d", ["x"], .plain (.op "c" (.call 1) one)⟩, ⟨"f", ["y"], .ruled rs⟩]⟩
  let some1 : Ruling := ⟨[.con1 option 1 (.con0 truth 1)], .loc "u" 0⟩
  let first : Ruling := ⟨[.con1 option 1 (.var "v")], .loc "u" 0⟩
  let last : Ruling := ⟨[.var "w"], .loc "z" 0⟩
  unless accepts (ownText (rules [first, last])) (rules [first, last]) && accepts (ownText (rules [last])) (rules [last]) do throwError "rules are refused"
  for rs in [[], [first], [some1, last], [first, ⟨[], .loc "z" 0⟩], [first, ⟨[.var "w", .var "k"], .loc "z" 0⟩], [⟨[.con1 option 2 (.var "v")], .loc "u" 0⟩, last],
      [⟨[.con1 ⟨"other", 2⟩ 1 (.var "v")], .loc "u" 0⟩, last], [first, ⟨[.var "w"], .loc "z" 1⟩]] do
    if accepts (ownText (rules rs)) (rules rs) then throwError "accepted with rules that don't fit"
  let own := ownText (rules [first, last])
  for (a, b) in [("tags_5[]={{0,1},{0,0}}", "tags_5[]={{0,0},{0,0}}"), ("{tags_5+0,1,1,\"f.r0.v\"}", "{tags_5+0,0,1,\"f.r0.v\"}"), ("{tags_5+0,1,1,\"f.r0.v\"}", "{tags_5+0,1,2,\"f.r0.v\"}"),
      ("a1_match(r,&f,5)", "a1_select(r,&f,5)"), ("args_5[]={3,4}", "args_5[]={4,3}"), ("ruled,1}", "NULL,0}"), ("1,2,NULL,heads_5}", "1,1,NULL,heads_5}"),
      ("if(!a1_step(r,&f,3)) goto stop;\nif(!a1_release(r,&f,1,false)) return false;", "if(!a1_step(r,&f,3)) goto stop;")] do
    unless (own.splitOn a).length > 1 do throwError "nothing to change: {a}"
    if accepts (own.replace a b) (rules [first, last]) then throwError "accepted with {b}"
  logInfo "rules: eight programs that don't fit are refused, and eight faults in the text"
  logInfo "calls: arguments, sites, the order of the functions, eight faults in drivers and seven in their text"
