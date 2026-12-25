import Lean.Elab.Command
import LoomE3
/-
Every theorem of the library rests on Lean's own three axioms at most. checks/build.py runs this file; it fails
on `sorry`, on `native_decide` and on any added axiom, and if one of the theorems that README.md names is missing. Then it
reads the six programs from `checks/programs.jsonl` and compares them with the programs of the theorems, sites included. Last it
reads the shelf's program 09 itself and looks for the seven definitions of `Programs/Edges.lean` in it, each at its place. White
space in that file doesn't matter.
-/
open Lean Elab Command LoomE3

def named : List Name := [`LoomE3.run_exactly_one, `LoomE3.price_independent, `LoomE3.larger_allowance,
  `LoomE3.run_before, `LoomE3.returns_after, `LoomE3.run_before_choice, `LoomE3.returned_before, `LoomE3.returned_after, `LoomE3.Renaming.runs_named,
  `LoomE3.refused_agrees, `LoomE3.finishes_iff_covers, `LoomE3.finishes_iff, `LoomE3.account, `LoomE3.events_comparable,
  `LoomE3.get_route_hidden, `LoomE3.add_range, `LoomE3.sub_range, `LoomE3.admitted_never_malformed,
  `LoomE3.cut_iff_short, `LoomE3.cut_axis, `LoomE3.behaves_iff, `LoomE3.behaves_of_finished, `LoomE3.Parity.solves,
  `LoomE3.TupleSum.solves, `LoomE3.Sum.solves, `LoomE3.Gcd.solves, `LoomE3.Search.solves, `LoomE3.Search.fails_whole,
  `LoomE3.ParityWrong.dear_fails, `LoomE3.TupleSumWrong.noStep_fails,
  `LoomE3.Solves.any_run, `LoomE3.exists_solves_iff, `LoomE3.Decode.documentOfBytes_ok, `LoomE3.runs_iff_body,
  `LoomE3.finished_enters_body,
  `LoomE3.program_returns, `LoomE3.program_fails, `LoomE3.Sum.correct, `LoomE3.Gcd.correct, `LoomE3.Search.correct,
  `LoomE3.loop, `LoomE3.loop_cut, `LoomE3.loop_cut_last, `LoomE3.which_turn,
  `LoomE3.program_loop_cut, `LoomE3.first_unpaid, `LoomE3.program_endless, `LoomE3.Passes.one_price,
  `LoomE3.TupleSumLoop.price_is_sum, `LoomE3.TupleSumLoop.refused_in_round, `LoomE3.TupleSumLoop.noStep_endless,
  `LoomE3.Pell.firstHit_minimal, `LoomE3.Edges.edgesValid_computes, `LoomE3.Edges.refused_at_edge, `LoomE3.Edges.refused_at_last, `LoomE3.Edges.solves,
  `LoomE3.Names.run_erase, `LoomE3.Names.kth_forming_event, `LoomE3.Names.counter_counts,
  `LoomE3.Names.one_name_one_value, `LoomE3.Names.made_number_paid, `LoomE3.Names.held_cost_paid,
  `LoomE3.Names.core_decides, `LoomE3.Names.dead_stays_dead, `LoomE3.Names.dead_at_end,
  `LoomE3.Names.two_ways_one_run, `LoomE3.Names.translation_gives_old_record]

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  for name in named do
    unless (env.find? name matches some (.thmInfo _)) do throwError "no theorem {name}"
  -- File by file: if one file has an axiom and another a theorem of its name, Lean keeps the theorem, and two such files can prove each other's.
  for m in env.header.moduleNames, d in env.header.moduleData do
    unless [`Init, `Std, `Lean].contains m.getRoot do
      unless m.getRoot == `LoomE3 do throwError "the file {m} belongs to no folder that is checked"
      for i in d.constants do
        if i matches .axiomInfo _ then throwError "the file {m} has the axiom {i.name}"
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`LoomE3).isPrefixOf name then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (info matches .thmInfo _) && !name.isInternal then count := count + 1
  logInfo m!"axioms: {count} theorems, with those that Lean generates; none rests on more than {allowed}"

run_cmd do
  let programs : List (String × LoomE3.Program) := [("Parity", Parity.program), ("TupleSum", TupleSum.program),
    ("Sum", Sum.program), ("Gcd", Gcd.program), ("Search", Search.program), ("Edges", Edges.program)]
  let lines ← IO.FS.lines "checks/programs.jsonl"
  unless lines.size = programs.length do throwError "{lines.size} documents for {programs.length} programs"
  for (line, name, program) in lines.toList.zip programs do
    let .ok d := Decode.document line | throwError "the document of {name} can't be read"
    let .ok s := d.start | throwError "the document of {name} has no start"
    unless d.grounds.isEmpty && (repr s.program).pretty == (repr program).pretty do
      throwError "the document of {name} is another program:\n{repr s.program}"
  logInfo m!"programs: {programs.length} are those of their documents"

run_cmd do
  let text ← IO.FS.readFile "../../../examples/09-shortest-walk/program.json"
  let start := "{\"batch\":\"P\",\"start\":\"shelf\",\"context\":{\"admission\":\"A\",\"admission_map\":\"M\",\"build\":\"B\"," ++
    "\"descriptors\":{\"canonical\":\"K0\",\"hash\":\"H0\",\"profile\":\"a3b-pair\"},\"export\":\"b\",\"program\":\"P\"," ++
    "\"schedule\":\"no-external-interruption\",\"scope\":\"serial-root\"},\"admissions\":{\"h\":\"empty\"},\"offered\":[\"h\"]," ++
    "\"grant\":{\"W\":1000,\"C\":100},\"selection\":[\"check\",\"entry\",1],"
  let '{' :: members := text.toList.dropWhile Char.isWhitespace | throwError "the shelf's program 09 is no object"
  let d ← match Decode.document (start ++ String.ofList members) with
    | .ok d => pure d
    | .error e => throwError "the shelf's program 09 can't be read: {e}"
  let .ok s := d.start | throwError "the shelf's program 09 has no start"
  for (i, wanted) in Edges.defs Edges.shelf do
    unless (s.program.defs[i]?.map fun x => (repr x).pretty) == some (repr wanted).pretty do
      throwError "the shelf's program 09 has another definition {wanted.name}, or not at {i}"
  logInfo m!"shelf: {(Edges.defs Edges.shelf).length} of the {s.program.defs.length} definitions of program 09 are those of Edges"
