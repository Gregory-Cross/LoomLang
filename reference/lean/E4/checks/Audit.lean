import Lean.Elab.Command
import LoomE4
/-
Every theorem of the library rests on Lean's own three axioms at most. checks/build.py runs this file; it fails
on `sorry`, on `native_decide` and on any added axiom, and if one of the theorems that README.md names is missing. Then it
reads the documents of `../E3/checks/programs.jsonl` and the first one of `checks/later.jsonl`, which has later operations, and compares them with
the programs of the theorems, sites included. Each program must have its document. A document without a program here is told by name:
edition 3 may get more of them.
-/
open Lean Elab Command LoomE4

def named : List Name := [`LoomE4.run_exactly_one, `LoomE4.price_independent, `LoomE4.larger_allowance,
  `LoomE4.run_before, `LoomE4.returns_after, `LoomE4.run_before_choice, `LoomE4.returned_before, `LoomE4.returned_after, `LoomE4.Renaming.runs_named,
  `LoomE4.refused_agrees, `LoomE4.finishes_iff_covers, `LoomE4.finishes_iff, `LoomE4.account, `LoomE4.events_comparable,
  `LoomE4.get_route_hidden, `LoomE4.add_range, `LoomE4.sub_range, `LoomE4.admitted_never_malformed,
  `LoomE4.cut_iff_short, `LoomE4.cut_axis, `LoomE4.behaves_iff, `LoomE4.behaves_of_finished, `LoomE4.Parity.solves,
  `LoomE4.TupleSum.solves, `LoomE4.Sum.solves, `LoomE4.Gcd.solves, `LoomE4.Search.solves, `LoomE4.Search.fails_whole,
  `LoomE4.ParityWrong.dear_fails, `LoomE4.TupleSumWrong.noStep_fails,
  `LoomE4.Solves.any_run, `LoomE4.exists_solves_iff, `LoomE4.Decode.documentOfBytes_ok, `LoomE4.Decode.documentOfBytes_size, `LoomE4.Decode.read_text, `LoomE4.Decode.read_unique, `LoomE4.Decode.build_text, `LoomE4.Decode.build_unique,
  `LoomE4.Decode.rootGrounds_text, `LoomE4.Decode.rootGrounds_unique, `LoomE4.Decode.reservedGrounds_text, `LoomE4.Decode.reservedGrounds_unique,
  `LoomE4.Decode.expr_text, `LoomE4.Decode.expr_unique, `LoomE4.Decode.pattern_text, `LoomE4.Decode.pattern_unique, `LoomE4.Decode.closure_text, `LoomE4.Decode.closure_unique,
  `LoomE4.Written.read_iff, `LoomE4.Written.file_iff, `LoomE4.Written.File.one, `LoomE4.Written.right, `LoomE4.Written.one, `LoomE4.Written.exactly, `LoomE4.Written.run_of_file,
  `LoomE4.Written.Coded.file_said, `LoomE4.Written.Coded.run_of_carrier, `LoomE4.Written.Coded.admits, `LoomE4.Written.Coded.runs_as, `LoomE4.Reorder.same_runs, `LoomE4.Reorder.runs_back,
  `LoomE4.runs_iff_body,
  `LoomE4.finished_enters_body,
  `LoomE4.and_range, `LoomE4.or_width, `LoomE4.xor_range, `LoomE4.shl_width, `LoomE4.shr_width, `LoomE4.shl_range, `LoomE4.shr_range,
  `LoomE4.shl_attained, `LoomE4.shr_attained, `LoomE4.mul_range, `LoomE4.mul_attained, `LoomE4.divmod_right,
  `LoomE4.divmod_range, `LoomE4.div_exact, `LoomE4.divmod_attained, `LoomE4.short_steps_enough, `LoomE4.bitwise_steps_enough, `LoomE4.LongDivision.division_steps, `LoomE4.LongDivision.buffer_enough,
  `LoomE4.LongDivision.schedule_spots, `LoomE4.LongDivision.size_pass_keeps, `LoomE4.LongDivision.emission_copies,
  `LoomE4.LongProduct.product_steps, `LoomE4.LongProduct.size_pass_keeps, `LoomE4.LongProduct.emission_copies, `LoomE4.LongProduct.sum_small,
  `LoomE4.LongProduct.schedule_pairs, `LoomE4.LongDivision.schedule_reads, `LoomE4.LongDivision.step_one_place, `LoomE4.divmod_cons, `LoomE4.div_width, `LoomE4.Euclid.solves, `LoomE4.Edition3.kth_forming_event, `LoomE4.shl_certified, `LoomE4.shl_zero, `LoomE4.certified_stop, `LoomE4.Halves.solves, `LoomE4.Edition3.same_runs,
  `LoomE4.Edition3.up_onto, `LoomE4.Edition3.same_entry, `LoomE4.Edition3.same_record, `LoomE4.Edition3.same_run,
  `LoomE4.Edition3.same_record_any_rule, `LoomE4.Edition3.same_names_in_order, `LoomE4.Edition3.Program.up_inj,
  `LoomE4.program_returns, `LoomE4.program_fails, `LoomE4.Sum.correct, `LoomE4.Gcd.correct, `LoomE4.Search.correct,
  `LoomE4.loop, `LoomE4.loop_cut, `LoomE4.loop_cut_last, `LoomE4.which_turn,
  `LoomE4.program_loop_cut, `LoomE4.first_unpaid, `LoomE4.program_endless, `LoomE4.Passes.one_price,
  `LoomE4.TupleSumLoop.price_is_sum, `LoomE4.TupleSumLoop.refused_in_round, `LoomE4.TupleSumLoop.noStep_endless,
  `LoomE4.Edges.edgesValid_computes, `LoomE4.Edges.refused_at_edge, `LoomE4.Edges.refused_at_last, `LoomE4.Edges.solves,
  `LoomE4.Names.run_erase, `LoomE4.Names.kth_value_formed, `LoomE4.Names.event_numbers, `LoomE4.Names.division_event, `LoomE4.digits_inside, `LoomE4.digits_enough, `LoomE4.Names.construction_is_cost, `LoomE4.Names.event_forms_its_row,
  `LoomE4.Names.kth_forming_event, `LoomE4.Names.counter_counts,
  `LoomE4.Names.one_name_one_value, `LoomE4.Names.made_number_paid, `LoomE4.Names.held_cost_paid,
  `LoomE4.Names.core_decides, `LoomE4.Names.dead_stays_dead, `LoomE4.Names.dead_at_end,
  `LoomE4.Names.two_ways_one_run, `LoomE4.Names.translation_gives_old_record]

run_cmd do
  let env ← getEnv
  let allowed := [``propext, ``Classical.choice, ``Quot.sound]
  for name in named do
    unless (env.find? name matches some (.thmInfo _)) do throwError "no theorem {name}"
  -- File by file: if one file has an axiom and another a theorem of its name, Lean keeps the theorem, and two such files can prove each other's.
  for m in env.header.moduleNames, d in env.header.moduleData do
    unless [`Init, `Std, `Lean].contains m.getRoot do
      unless [`LoomE3, `LoomE4, `Borrow].contains m.getRoot do throwError "the file {m} belongs to no folder that is checked"
      for i in d.constants do
        if i matches .axiomInfo _ then throwError "the file {m} has the axiom {i.name}"
  let mut count := 0
  for (name, info) in env.constants.toList do
    if (`LoomE4).isPrefixOf name then
      if info matches .axiomInfo _ then throwError "added axiom {name}"
      let bad := (← collectAxioms name).filter (!allowed.contains ·)
      if !bad.isEmpty then throwError "{name} rests on {bad}"
      if (info matches .thmInfo _) && !name.isInternal then count := count + 1
  logInfo m!"axioms: {count} theorems, with those that Lean generates; none rests on more than {allowed}"

run_cmd do
  let programs : List (String × LoomE4.Program) := [("Parity", Parity.program), ("TupleSum", TupleSum.program),
    ("Sum", Sum.program), ("Gcd", Gcd.program), ("Search", Search.program), ("Edges", Edges.program), ("Halves", Halves.program)]
  -- the last program has a later operation; its document is the first of checks/later.jsonl
  let lines := (← IO.FS.lines "../E3/checks/programs.jsonl") ++ (← IO.FS.lines "checks/later.jsonl").take 1
  let mut met : List String := []
  let mut more : List String := []
  for line in lines do
    let .ok d := Decode.document line | throwError "a document can't be read: {line.take 60}"
    let some program := programs.lookup d.name | more := more ++ [d.name]; continue
    if met.contains d.name then throwError "two documents of {d.name}"
    met := met ++ [d.name]
    let .ok s := d.start | throwError "the document of {d.name} has no start"
    unless d.grounds.isEmpty && (repr s.program).pretty == (repr program).pretty do
      throwError "the document of {d.name} is another program:\n{repr s.program}"
  for (name, _) in programs do unless met.contains name do throwError "no document of {name}"
  logInfo m!"programs: {met.length} are those of their documents. Documents of edition 3 without a program here: {more}"
