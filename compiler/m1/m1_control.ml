(* Development entry. The production command has no way to supply a mutated interstage value. *)
open M1_data
let twins_pin = "19fec7c7c40b3e485616b8860939852454fdfd20f81c3f51cda3d52537062aa7"

let main () =
  let args=M1_packet.cli ["--expect";"--twins";"--control";"--variant";"--out"] in
  let get k=M1_packet.argument k args in
  let name=get "--control" and variant=get "--variant" in
  let fault=match variant with "good" -> false | "fault" -> true | _ -> invalid "variant must be good or fault" in
  let case=match name with
    | "read-expected-subject" -> "P2" | "read-binder" | "mean-slot" -> "P01"
    | "bound-host" | "artefact-closure" | "bound-stack" | "bound-time" -> "P1"
    | _ -> invalid "control outside piece 1" in
  let select e =
    let tests=parse (M1_packet.verified (get "--twins") twins_pin) in
    if str (field "format" tests) <> "M1-control-twins-1" then invalid "wrong control registry";
    let selected=match List.filter (fun x -> str (field "id" x)=name) (arr (field "tests" tests)) with
      | [x] -> x | _ -> invalid "control must be uniquely selected from CONTROL-TWINS" in
    let verify_all key=List.map (fun v -> v,M1_packet.contents e.M1_packet.root v) (arr (field key selected)) in
    let good=verify_all "good" and faults=verify_all "fault_input" in
    let bad_ref,bad=match faults with [x] -> x | _ -> invalid "piece 1 requires one bound fault" in
    let good_ref,good_src=match good with x::_ -> x | [] -> invalid "missing positive twin" in
    let meta=M1_packet.named_case e case and fetch=M1_packet.contents e.root in
    let prompt key=match key with
      | "--bound" -> fetch (field "standard_bound" e.expect)
      | "--subject" -> fetch (field "subject" meta)
      | "--render" -> fetch (field "rendering" meta)
      | "--labels" -> fetch (field "labels" meta)
      | _ -> invalid "unknown input selector" in
    let input=M1_entry.ordinary_inputs e case prompt and hooks=M1_entry.production in
    let positive candidate =
      let bytes=canonical candidate in
      if not (List.exists (fun (_,src) -> src=bytes) good) then invalid ("computed positive twin differs at " ^ name);
      if fault then parse bad else candidate in
    match name with
    | "read-binder" ->
        (* Neither branch looks up this development case in EXPECTED.json. Both
           subject byte streams have already been verified against their control bindings. *)
        let authority,subject=if fault then bad_ref,bad else good_ref,good_src in
        {input with source=subject;expected_source=subject;subject_authority=authority},hooks
    | "read-expected-subject" -> {input with source=(if fault then bad else good_src)},hooks
    | "mean-slot" -> input,{hooks with after_read=positive}
    | "bound-host" -> input,{hooks with at_manifest=positive}
    | "bound-time" ->
        if not (List.exists (fun (_,src) -> src=input.bound) good) then invalid "changed positive bound";
        input,{hooks with at_representation=positive}
    | "artefact-closure" ->
        let check_mm mm =
          if not (List.exists (fun (_,src) -> src=canonical mm) good) then invalid "changed good Mm";
          mm in
        input,{hooks with at_manifest=check_mm;at_representation=positive}
    | "bound-stack" ->
        let retained v = if not (List.exists (fun (_,src) -> src=canonical v) good) then invalid "changed positive manifest"; v in
        let b=if fault then bad else input.bound in
        if fault && b <> fetch (field "test_bound_only" e.expect) then invalid "denied-stack is not the test bound";
        {input with bound=b;expected_bound=b},{hooks with at_manifest=retained;at_representation=retained}
    | _ -> invalid "unknown control" in
  M1_entry.run ~out:(get "--out") ~case ~expect_path:(get "--expect")
    ~mode:("development/" ^ name ^ "/" ^ variant) select

let () = exit (M1_packet.report_exception main)
