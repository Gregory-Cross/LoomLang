(* Private piece-2a driver. Only the independent checker can clear a form. *)
open M1_data

let runtime_entries form =
  let operations = List.map (fun row ->
    match arr row with
    | [_; _; Str tag; _] -> tag
    | _ -> invalid "malformed lowered origin") (arr (field "origins" form)) in
  let has tag = List.mem tag operations in
  let when_used tag names = if has tag then names else [] in
  ["m1_open"; "m1_admit"; "m1_enter"] @ when_used "call" ["m1_arguments"] @
  when_used "local" ["m1_local"] @ when_used "literal" ["m1_literal"] @
  when_used "call" ["m1_call"] @
  ["m1_return_value"; "m1_leave"; "m1_release"; "m1_project"; "m1_diagnostic"; "m1_close"]

let declarations (input : M1_lower_input.t) form form_ref =
  let image_inputs = field "artifacts" input.interface in
  let admitted = ["root_requests"; "use_once_made"; "use_once_consumed"] in
  let inventories = Obj (List.map (fun name -> name, field name input.mean) admitted) in
  Obj [
    "format", Str "M1-lowering-declarations-1"; "subject", Str input.subject;
    "profile", Str input.profile; "form", form_ref;
    "meaning_guards_and_entries", field "entries" input.mm;
    "artefact_guards_and_entries", field "entries" input.ma;
    "inventories", inventories;
    "permitted_runtime_entries", field "permitted_runtime_entries" input.representation;
    "runtime_entries", strings (runtime_entries form);
    "runtime_interface", M1_lower_runtime_id.interface_binding;
    "runtime_header", M1_lower_runtime_id.header_binding;
    "occurrence_labels", input.labels;
    "piece_1_artifacts", image_inputs;
    "expected_case", field "expected_case" input.interface
  ]

let pending = Obj ["W", Str "NOT_RUN"; "G1", Str "NOT_RUN"; "G2", Str "NOT_RUN"]

let main () =
  let options = M1_packet.cli ["--index"; "--case"; "--input"; "--out"] in
  let argument key = M1_packet.argument key options in
  let index_path = argument "--index" and case = argument "--case" and out = argument "--out" in
  let directory = match List.assoc_opt "--input" options with
    | Some path -> path
    | None -> Filename.concat (Filename.dirname index_path) case in
  Sys.mkdir out 0o700;
  let upstream = ref [] in
  let publish code status extra =
    let receipt = Obj ([
      "format", Str "M1-lowering-receipt-1"; "edition", Str "M1-R1";
      "status", Str status; "case", Str case; "checker", pending; "c_emitted", Bool false
    ] @ !upstream @ extra) in
    write_new (Filename.concat out "receipt.json") (canonical receipt);
    print_endline (canonical (Obj ["status", Str status; "receipt", Str (Filename.concat out "receipt.json")]));
    code in
  try
    let input = guard "Lower.input" (fun () ->
      try M1_lower_input.load ~index_path ~case ~directory
      with Sys_error reason -> invalid reason) in
    upstream := [
      "subject", Str input.subject; "piece_1_index", input.index_binding;
      "piece_1_interface", input.interface_binding; "piece_1_receipt", input.receipt_binding;
      "previous_checks", field "checks" input.receipt;
      "piece_1_artifacts", field "artifacts" input.interface;
      "expected_case", field "expected_case" input.interface
    ];
    let form_bytes, form_ref, scope_bytes = guard "Lower.form" (fun () ->
      let form = M1_lower_graph.lower ~graph:input.graph ~labels:input.labels ~constants:input.constants in
      let bytes = canonical form in
      let form_ref = M1_packet.artifact "form.json" bytes in
      bytes, form_ref, canonical (declarations input form form_ref)) in
    write_new (Filename.concat out "form.json") form_bytes;
    write_new (Filename.concat out "declarations.json") scope_bytes;
    publish 0 "READY-FOR-W-G" [
      "form", form_ref; "declarations", M1_packet.artifact "declarations.json" scope_bytes]
  with Refusal (stage, reason, detail) ->
    publish 1 "REFUSED" ["stage", Str stage; "reason", Str reason; "detail", detail]

let () = exit (M1_packet.report_exception main)
