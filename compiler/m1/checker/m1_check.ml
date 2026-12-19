open M1_data
open M1_form

let stages = strings ["Read";"Mean";"Manifest.bound";"Represent.closure";"Represent.bound"]
let runtime_pin = "e342bdded6715e2592cad51d189e4946fdd7979e9e78ff6bb4ef0fadbd1f8f28"

let main () =
  let args=M1_packet.cli ["--expect";"--case";"--piece1";"--runtime";"--runtime-header";"--lowering";"--form";"--receipt"] in
  let arg k=M1_packet.argument k args in
  let dir=arg "--piece1" and case=arg "--case" and dest=arg "--receipt" in
  let file name=read_bytes (Filename.concat dir name) in
  let edition=M1_packet.load_expect (arg "--expect") in
  let selection=M1_packet.named_case edition case in
  let receipt_bytes=file "receipt.json" and interface_bytes=file "interface.json" in
  let prior=parse receipt_bytes and interface=parse interface_bytes in
  let demand reason expected actual=if not (equal expected actual) then invalid reason in
  List.iter (fun (key,v) -> demand ("preceding receipt: "^key) v (field key prior))
    ["format",Str "M1-piece-1-receipt-1";"case",Str case;"edition",Str "M1-R1";"mode",Str "production";
     "status",Str "READY-FOR-PIECE-2";"c_emitted",Bool false;"checks",stages;"previous_success",Str "Represent.bound";
     "expectation_sha256",Str M1_packet.expectation_pin;"interface",M1_packet.artifact "interface.json" interface_bytes];
  let expect=edition.expect in
  let selected_subject=field "sha256" (field "subject" selection) in
  let manifest_refs=field case (field "positive_manifests" expect) in
  List.iter (fun (key,v) -> demand ("preceding interface: "^key) v (field key interface))
    ["format",Str "M1-piece-2-input-1";"case",Str case;"subject",selected_subject;"edition",Str "M1-R1";
     "expected_case",selection;"expected_representation",field "representation" expect;
     "expected_bound",field "standard_bound" expect;"expected_manifests",manifest_refs;
     "expected_index",binding edition.index_bytes;"expectation_sha256",Str M1_packet.expectation_pin;
     "completed_checks",stages];
  demand "preceding subject" selected_subject (field "subject" prior);
  let raw=read_bytes (arg "--form") in
  let bindings=ref ["form",binding raw;"subject",field "subject" selection;"receipt",binding receipt_bytes;
    "interface",binding interface_bytes;"expectation",Str M1_packet.expectation_pin;"case_index",binding edition.index_bytes;"required_runtime_patch",Str M1_runtime_binding.patch] in
  let artifact name =
    let bytes=file name in
    demand ("piece 1 artifact: "^name) (M1_packet.artifact name bytes) (field name (field "artifacts" interface));
    bindings:=(name,binding bytes):: !bindings; bytes in
  let anchored name ref_ =
    let bytes=artifact name in
    if bytes <> M1_packet.contents edition.root ref_ then invalid ("independent binding mismatch: "^name);
    bytes in
  let publish status w g fields =
    write_new dest (canonical (Obj (["format",Str "M1-form-check-receipt-1";"case",Str case;"status",Str status;
      "W",Str w;"G",Str g;"C",Str (if g="PASS" then "CLEARED FOR PRINTING" else "WITHHELD");"c_emitted",Bool false;"inputs",Obj !bindings;"piece1_checks",stages] @ fields))) in
  try
    let f=check_w raw in
    let graph,labels,constants=at "G1" (place ()) (fun () ->
      let graph=parse (anchored "read.json" (field "post_read" selection)) in
      let subject=parse (anchored "subject.json" (field "subject" selection)) in
      let observed=field "observed" prior in
      demand "resolved graph recorded by Read" (List.assoc "read.json" !bindings) (field "post_read" observed);
      demand "submitted subject recorded by Read" (List.assoc "subject.json" !bindings) (field "submitted_subject" observed);
      demand "independent subject recorded by Read" (field "subject" selection) (field "subject_authority" observed);
      demand "subject profile" (field "profile" subject) (field "profile" interface);
      let labels=parse (anchored "labels.json" (field "labels" selection)) in
      ignore (anchored "rendering.txt" (field "rendering" selection));
      let literals=fields (field "literals" subject) |> List.map (fun (k,v) -> Arr [Str k;v]) in
      let constants=parse (artifact "constants.json") in
      same "G1" (place ()) "resolved constant declaration" (Obj ["format",Str "M1-constants-1";
        "subject",selected_subject;"constants",Arr literals]) constants;
      same "G1" (place ()) "selected subject identity" selected_subject f.subject;
      graph,labels,Arr literals) in
    let visited=at "G1" (place ()) (fun () -> M1_correspondence.g1 f graph labels constants) in
    let structural=at "G2" (place ()) (fun () ->
      let manifest layer=parse (anchored (layer^".json") (field layer manifest_refs)) in
      let mm=manifest "Mm" and ma=manifest "Ma" in
      let mean=parse (artifact "Mean.json") in
      let bound=parse (anchored "bound.json" (field "standard_bound" expect)) in
      let representation=parse (anchored "representation.json" (field "representation" expect)) in
      let observed=field "observed" prior in
      let bound_binding=List.assoc "bound.json" !bindings in
      List.iter (fun k -> demand ("recorded bound at "^k) bound_binding (field k observed))
        ["bound";"meaning_bound";"artefact_bound"];
      demand "interface bound" bound_binding (field "bound" interface);
      List.iter (fun (key,value) -> let m=field key observed in
        demand ("receipt manifest "^key) value (field "value" m);
        demand ("receipt manifest bytes "^key) (List.assoc (key^".json") !bindings) (field "binding" m))
        ["Mm",mm;"Ma",ma];
      let abi=read_bytes (arg "--runtime") in bindings:=("runtime",binding abi):: !bindings;
      same "G2" (place ()) "runtime interface edition" (Str runtime_pin) (Str (digest abi));
      let scope=M1_correspondence.g2 f graph labels mean mm ma bound representation visited abi in
      let optional key default=Option.value ~default (List.assoc_opt key args) in
      let lowering=optional "--lowering" (Filename.dirname (arg "--form")) in
      let read role path =
        let bytes=try read_bytes path with Sys_error _ ->
          fail "G2" (M1_lowering_declarations.loc role (place ())) ("required input unavailable: " ^ role)
            (Str (Filename.basename path)) Null in
        bindings:=(role,binding bytes):: !bindings; bytes in
      let lowering_bytes=read "lowering_receipt" (Filename.concat lowering "receipt.json") in
      let decl_bytes=read "lowering_declarations" (Filename.concat lowering "declarations.json") in
      let header=read "runtime_header" (optional "--runtime-header"
        (Filename.concat (Filename.dirname (arg "--runtime")) "m1_runtime.h")) in
      let index_bytes=read "piece_1_index" (Filename.concat (Filename.concat dir Filename.parent_dir_name) "INDEX.json") in
      let artifacts=Obj (List.map (fun name ->
        name,Obj (("path",Str name)::fields (List.assoc name !bindings)))
        ["Ma.json";"Mean.json";"Mm.json";"bound.json";"constants.json";"labels.json";
         "read.json";"rendering.txt";"representation.json";"subject.json"]) in
      same "G2" (M1_lowering_declarations.loc "piece_1_artifacts" (place ())) "piece 1 artifact inventory"
        artifacts (field "artifacts" interface);
      M1_lowering_declarations.validate ~f ~scope ~case ~selection ~profile:(field "profile" interface)
        ~labels ~artifacts ~stages ~form_bytes:raw ~prior_bytes:receipt_bytes ~interface_bytes
        ~index_bytes ~abi ~header ~lowering_bytes ~decl_bytes) in
    publish "STRUCTURAL-CLEARANCE" "PASS" "PASS" ["G1",Str "PASS";"G2",Str "PASS";"scope",structural]; 0
  with Fault e ->
    let w=String.starts_with ~prefix:"W" e.gate in
    publish "REFUSED" (if w then "FAIL" else "PASS") (if w then "NOT REACHED" else "FAIL")
      (fault_fields e); 1

let () = exit (M1_packet.report_exception main)
