open M1_data

type t = {
  subject : string;
  profile : string;
  graph : M1_graph.graph;
  labels : M1_data.t;
  constants : M1_data.t;
  mean : M1_data.t;
  mm : M1_data.t;
  ma : M1_data.t;
  representation : M1_data.t;
  interface : M1_data.t;
  receipt : M1_data.t;
  index_binding : M1_data.t;
  interface_binding : M1_data.t;
  receipt_binding : M1_data.t;
}

(* The piece 1 export index is the authority for all submitted bytes. *)
let index_sha256 = "95a92eb57488b57f3b430c17e2753d6d19c1a85365e4f306745741275a4b3a24"
let index_size = 11560

let read_verified path ~size ~sha256 =
  let bytes =
    try
      In_channel.with_open_bin path (fun ch ->
        if In_channel.length ch <> Int64.of_int size then
          invalid ("byte count differs for " ^ path);
        let bytes = really_input_string ch size in
        (match In_channel.input_char ch with
         | None -> ()
         | Some _ -> invalid ("byte count differs for " ^ path));
        bytes)
    with
    | End_of_file -> invalid ("truncated input " ^ path)
    | Sys_error message -> invalid ("cannot read " ^ path ^ ": " ^ message)
  in
  if digest bytes <> sha256 then invalid ("digest differs for " ^ path);
  bytes

let identity binding =
  exact ["path"; "bytes"; "sha256"] binding;
  index (field "bytes" binding), str (field "sha256" binding)

let require_field document key expected value =
  if field key value <> expected then
    invalid (Printf.sprintf "%s has an unexpected %s" document key)

let check_claim ~name ~expected claim =
  require_field name "path" (Str name) claim;
  if identity claim <> identity expected then
    invalid ("local binding differs from the selected index for " ^ name)

let artifact_names = [
  "Ma.json"; "Mean.json"; "Mm.json"; "bound.json"; "constants.json";
  "labels.json"; "read.json"; "rendering.txt"; "representation.json";
  "subject.json";
]

let completed_checks = strings [
  "Read"; "Mean"; "Manifest.bound"; "Represent.closure"; "Represent.bound";
]

let load ~index_path ~case ~directory =
  let index_bytes = read_verified index_path ~size:index_size ~sha256:index_sha256 in
  let registry = parse index_bytes in
  exact ["format"; "cases"] registry;
  require_field "export index" "format" (Str "M1-piece-2-interface-index-1") registry;
  let selected =
    match List.assoc_opt case (fields (field "cases" registry)) with
    | Some selected -> selected
    | None -> invalid ("case absent from the export index: " ^ case)
  in
  exact ["subject"; "receipt"; "interface"; "artifacts"] selected;
  let subject = str (field "subject" selected) in
  let read_member name expected =
    let expected_path = "interfaces/" ^ case ^ "/" ^ name in
    require_field ("export index binding for " ^ name) "path" (Str expected_path) expected;
    let size, sha256 = identity expected in
    read_verified (Filename.concat directory name) ~size ~sha256
  in
  let receipt_binding = field "receipt" selected in
  let receipt = parse (read_member "receipt.json" receipt_binding) in
  let interface_binding = field "interface" selected in
  let interface = parse (read_member "interface.json" interface_binding) in
  let check_common name format value =
    require_field name "format" (Str format) value;
    require_field name "edition" (Str "M1-R1") value;
    require_field name "case" (Str case) value;
    require_field name "subject" (Str subject) value;
    require_field name "expectation_sha256" (Str M1_packet.expectation_pin) value
  in
  check_common "receipt.json" "M1-piece-1-receipt-1" receipt;
  require_field "receipt.json" "mode" (Str "production") receipt;
  require_field "receipt.json" "status" (Str "READY-FOR-PIECE-2") receipt;
  require_field "receipt.json" "previous_success" (Str "Represent.bound") receipt;
  require_field "receipt.json" "checks" completed_checks receipt;
  require_field "receipt.json" "c_emitted" (Bool false) receipt;
  check_claim ~name:"interface.json" ~expected:interface_binding (field "interface" receipt);
  check_common "interface.json" "M1-piece-2-input-1" interface;
  require_field "interface.json" "completed_checks" completed_checks interface;
  let profile = str (field "profile" interface) in
  let artifacts = field "artifacts" interface in
  exact artifact_names artifacts;
  let expected_artifacts =
    let member binding =
      match String.split_on_char '/' (str (field "path" binding)) with
      | ["interfaces"; selected_case; name] when selected_case = case -> name, binding
      | _ -> invalid "export index has an unexpected artifact path"
    in
    Obj (List.map member (arr (field "artifacts" selected)))
  in
  exact artifact_names expected_artifacts;
  let _, subject_sha256 = identity (field "subject.json" expected_artifacts) in
  if subject_sha256 <> subject then invalid "export index subject identity differs";
  let contents =
    List.map (fun name ->
      let expected = field name expected_artifacts in
      check_claim ~name ~expected (field name artifacts);
      name, read_member name expected) artifact_names
  in
  let json name =
    try parse (List.assoc name contents) with
    | Invalid message -> invalid (name ^ ": " ^ message)
  in
  let graph = M1_graph.decode_resolved subject (json "read.json") in
  let index_binding = Obj ["bytes", nat index_size; "sha256", Str index_sha256] in
  { subject; profile; graph; labels = json "labels.json"; constants = json "constants.json";
    mean = json "Mean.json"; mm = json "Mm.json"; ma = json "Ma.json";
    representation = json "representation.json"; interface; receipt;
    index_binding; interface_binding; receipt_binding }
